import math
from datetime import datetime, date, timedelta
from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required
from app import db, csrf
from app.models import (
    Destination,
    Attraction,
    Heritage,
    CulturalEvent,
    TravelGuide,
    Gallery,
    Itinerary,
    ItineraryDay,
    ItineraryStop,
    Review,
    Favourite,
)

api_bp = Blueprint("api", __name__)


def haversine_km(lat1, lon1, lat2, lon2):
    if None in (lat1, lon1, lat2, lon2):
        return 8.0
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)) * 1.25, 1)  # road factor


@api_bp.route("/health", methods=["GET"])
def health_check():
    from flask import current_app
    if getattr(current_app, "_db_error", None):
        return jsonify({"status": "db_error", "error": current_app._db_error}), 500
    try:
        if not getattr(current_app, "_db_ready", False):
            from app.seed_data import seed_database
            db.create_all()
            if Attraction.query.count() == 0:
                seed_database()
            current_app._db_ready = True
        return jsonify({
            "status": "ok",
            "attractions": Attraction.query.count(),
            "destinations": Destination.query.count(),
        })
    except Exception:
        import traceback
        return jsonify({"status": "error", "error": traceback.format_exc()}), 500


@api_bp.route("/destinations", methods=["GET"])
def get_destinations():
    items = Destination.query.order_by(Destination.is_featured.desc(), Destination.name).all()
    return jsonify({"count": len(items), "destinations": [d.to_dict() for d in items]})


@api_bp.route("/attractions", methods=["GET"])
def get_attractions():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    destination_id = request.args.get("destination_id", type=int)

    query = Attraction.query
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            db.or_(
                Attraction.name.ilike(pattern),
                Attraction.short_description.ilike(pattern),
                Attraction.category.ilike(pattern),
                Attraction.address.ilike(pattern),
            )
        )
    if category:
        query = query.filter_by(category=category)
    if destination_id:
        query = query.filter_by(destination_id=destination_id)

    items = query.order_by(Attraction.rating_avg.desc()).all()
    return jsonify({"count": len(items), "attractions": [a.to_dict() for a in items]})


@api_bp.route("/attractions/<int:attraction_id>", methods=["GET"])
def get_attraction_detail(attraction_id):
    attr = db.session.get(Attraction, attraction_id)
    if not attr:
        return jsonify({"error": "Attraction not found"}), 404
    data = attr.to_dict()
    data["reviews"] = [r.to_dict() for r in attr.reviews.filter_by(is_approved=True).order_by(Review.created_at.desc()).all()]
    return jsonify(data)


@api_bp.route("/heritage", methods=["GET"])
def get_heritage():
    section = request.args.get("section", "").strip()
    query = Heritage.query
    if section:
        query = query.filter_by(section_type=section)
    items = query.order_by(Heritage.section_type, Heritage.sort_order).all()
    events = CulturalEvent.query.order_by(CulturalEvent.is_major.desc()).all()
    return jsonify({
        "heritage": [h.to_dict() for h in items],
        "events": [e.to_dict() for e in events],
    })


@api_bp.route("/guides", methods=["GET"])
def get_guides():
    category = request.args.get("category", "").strip()
    query = TravelGuide.query
    if category:
        query = query.filter_by(category=category)
    items = query.order_by(TravelGuide.is_featured.desc(), TravelGuide.id.asc()).all()
    return jsonify({"count": len(items), "guides": [g.to_dict() for g in items]})


@api_bp.route("/gallery", methods=["GET"])
def get_gallery():
    category = request.args.get("category", "").strip()
    media_type = request.args.get("type", "").strip()
    query = Gallery.query
    if category:
        query = query.filter_by(category=category)
    if media_type in ("image", "video"):
        query = query.filter_by(media_type=media_type)
    items = query.order_by(Gallery.id.asc()).all()
    return jsonify({"count": len(items), "gallery": [g.to_dict() for g in items]})


@api_bp.route("/itineraries", methods=["GET"])
@login_required
def list_itineraries():
    items = (
        Itinerary.query.filter_by(user_id=current_user.id)
        .order_by(Itinerary.updated_at.desc())
        .all()
    )
    return jsonify({"count": len(items), "itineraries": [i.to_dict() for i in items]})


def _save_itinerary_days(itin: Itinerary, days_payload: list, start_dt: date):
    # Clear existing days when updating
    for old_day in list(itin.days):
        db.session.delete(old_day)
    db.session.flush()

    total_cost = 0.0
    total_dist = 0.0
    prev_lat, prev_lon = None, None

    for idx, day_data in enumerate(days_payload, start=1):
        day_num = int(day_data.get("day_number") or idx)
        day_obj = ItineraryDay(
            itinerary_id=itin.id,
            day_number=day_num,
            day_date=start_dt + timedelta(days=day_num - 1),
            theme=(day_data.get("theme") or f"Day {day_num} Exploration")[:140],
        )
        db.session.add(day_obj)
        db.session.flush()

        stops_payload = day_data.get("stops") or []
        for s_idx, stop_data in enumerate(stops_payload, start=1):
            attr_id = stop_data.get("attraction_id")
            attr = db.session.get(Attraction, int(attr_id)) if attr_id else None
            cost = float(stop_data.get("estimated_cost") if stop_data.get("estimated_cost") is not None else (attr.estimated_cost if attr else 0))
            dur = float(stop_data.get("duration_hrs") or (attr.recommended_duration_hrs if attr else 2.0))
            dist = 0.0
            if attr and attr.latitude is not None and attr.longitude is not None:
                if prev_lat is not None and prev_lon is not None:
                    dist = haversine_km(prev_lat, prev_lon, attr.latitude, attr.longitude)
                prev_lat, prev_lon = attr.latitude, attr.longitude

            stop_obj = ItineraryStop(
                day_id=day_obj.id,
                attraction_id=attr.id if attr else None,
                custom_title=(stop_data.get("title") or (attr.name if attr else "Custom Stop"))[:160],
                stop_order=s_idx,
                start_time=(stop_data.get("start_time") or "09:00")[:20],
                duration_hrs=dur,
                estimated_cost=cost,
                distance_from_prev_km=dist,
                notes=(stop_data.get("notes") or "")[:300],
            )
            db.session.add(stop_obj)
            total_cost += cost
            total_dist += dist

    itin.estimated_budget = round(total_cost * max(1, itin.travelers_count or 1), 2)
    itin.estimated_distance_km = round(total_dist, 1)


@api_bp.route("/itineraries", methods=["POST"])
@csrf.exempt
@login_required
def create_itinerary():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "Itinerary title is required."}), 400
    try:
        start_dt = datetime.strptime(data.get("start_date", ""), "%Y-%m-%d").date()
        end_dt = datetime.strptime(data.get("end_date", ""), "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"error": "Valid start_date and end_date (YYYY-MM-DD) are required."}), 400
    if end_dt < start_dt:
        return jsonify({"error": "End date cannot be earlier than start date."}), 400

    itin = Itinerary(
        user_id=current_user.id,
        destination_id=data.get("destination_id") or None,
        title=title[:160],
        start_date=start_dt,
        end_date=end_dt,
        travelers_count=max(1, int(data.get("travelers_count") or 2)),
        notes=(data.get("notes") or "").strip(),
    )
    db.session.add(itin)
    db.session.flush()
    _save_itinerary_days(itin, data.get("days") or [], start_dt)
    db.session.commit()
    return jsonify({"message": "Itinerary saved!", "itinerary": itin.to_dict()}), 201


@api_bp.route("/itineraries/<int:itinerary_id>", methods=["PUT"])
@csrf.exempt
@login_required
def update_itinerary(itinerary_id):
    itin = db.session.get(Itinerary, itinerary_id)
    if not itin or (itin.user_id != current_user.id and not current_user.is_admin):
        return jsonify({"error": "Itinerary not found or unauthorized."}), 404

    data = request.get_json(silent=True) or {}
    if data.get("title"):
        itin.title = data["title"].strip()[:160]
    if data.get("destination_id") is not None:
        itin.destination_id = data.get("destination_id") or None
    if data.get("start_date"):
        itin.start_date = datetime.strptime(data["start_date"], "%Y-%m-%d").date()
    if data.get("end_date"):
        itin.end_date = datetime.strptime(data["end_date"], "%Y-%m-%d").date()
    if data.get("travelers_count"):
        itin.travelers_count = max(1, int(data["travelers_count"]))
    if "notes" in data:
        itin.notes = (data.get("notes") or "").strip()

    if "days" in data:
        _save_itinerary_days(itin, data.get("days") or [], itin.start_date)

    db.session.commit()
    return jsonify({"message": "Itinerary updated!", "itinerary": itin.to_dict()})


@api_bp.route("/itineraries/<int:itinerary_id>", methods=["DELETE"])
@csrf.exempt
@login_required
def delete_itinerary(itinerary_id):
    itin = db.session.get(Itinerary, itinerary_id)
    if not itin or (itin.user_id != current_user.id and not current_user.is_admin):
        return jsonify({"error": "Itinerary not found or unauthorized."}), 404
    db.session.delete(itin)
    db.session.commit()
    return jsonify({"message": "Itinerary deleted."})


@api_bp.route("/reviews", methods=["POST"])
@csrf.exempt
@login_required
def post_review():
    data = request.get_json(silent=True) or {}
    attraction_id = data.get("attraction_id")
    rating = data.get("rating")
    comment = (data.get("comment") or "").strip()
    if not attraction_id or not rating or len(comment) < 5:
        return jsonify({"error": "attraction_id, rating (1-5), and comment (min 5 chars) are required."}), 400
    attr = db.session.get(Attraction, int(attraction_id))
    if not attr:
        return jsonify({"error": "Attraction not found."}), 404
    review = Review(
        user_id=current_user.id,
        attraction_id=attr.id,
        rating=min(5, max(1, int(rating))),
        title=(data.get("title") or "").strip()[:140],
        comment=comment[:1200],
        is_approved=True,
    )
    db.session.add(review)
    db.session.commit()
    attr.recalculate_rating()
    db.session.commit()
    return jsonify({"message": "Review submitted!", "review": review.to_dict()}), 201


@api_bp.route("/favourites/toggle", methods=["POST"])
@csrf.exempt
@login_required
def toggle_favourite():
    data = request.get_json(silent=True) or {}
    attraction_id = data.get("attraction_id")
    if not attraction_id:
        return jsonify({"error": "attraction_id required"}), 400
    attr = db.session.get(Attraction, int(attraction_id))
    if not attr:
        return jsonify({"error": "Attraction not found"}), 404

    fav = Favourite.query.filter_by(user_id=current_user.id, attraction_id=attr.id).first()
    if fav:
        db.session.delete(fav)
        db.session.commit()
        return jsonify({"saved": False, "message": f"Removed {attr.name} from favourites."})
    db.session.add(Favourite(user_id=current_user.id, attraction_id=attr.id))
    db.session.commit()
    return jsonify({"saved": True, "message": f"Saved {attr.name} to favourites!"})


@api_bp.route("/weather", methods=["GET"])
def get_weather():
    # Uses OpenWeatherMap if key is configured; otherwise returns seasonal Nashik estimate clearly labeled
    import os
    api_key = os.environ.get("OPENWEATHER_API_KEY", "")
    if api_key:
        try:
            import urllib.request
            import json
            url = f"https://api.openweathermap.org/data/2.5/weather?q=Nashik,IN&units=metric&appid={api_key}"
            with urllib.request.urlopen(url, timeout=4) as resp:
                payload = json.loads(resp.read().decode())
            return jsonify({
                "source": "live",
                "city": "Nashik",
                "temp_c": round(payload["main"]["temp"]),
                "feels_like_c": round(payload["main"]["feels_like"]),
                "humidity": payload["main"]["humidity"],
                "condition": payload["weather"][0]["description"].title(),
            })
        except Exception:
            pass
    return jsonify({
        "source": "seasonal_estimate",
        "city": "Nashik",
        "temp_c": 24,
        "feels_like_c": 23,
        "humidity": 48,
        "condition": "Pleasant Winter Breeze",
    })


@api_bp.route("/ai-assistant", methods=["POST"])
@csrf.exempt
def ai_assistant():
    data = request.get_json(silent=True) or {}
    msg = (data.get("message") or "").strip().lower()
    if not msg:
        return jsonify({"reply": "Ask me about Nashik temples, forts, 1-day or 2-day itineraries, food, or how to reach!"})

    if any(k in msg for k in ["itinerary", "plan", "2 day", "weekend", "trip"]):
        reply = (
            "Here is a classic 2-day Nashik Heritage itinerary:\n"
            "• Day 1: Kalaram Temple (8 AM) → Pandavleni Caves (10:30 AM) → Lunch with local Misal Pav → Evening Godavari Maha Aarti at Ramkund (6 PM).\n"
            "• Day 2: Trimbakeshwar Jyotirlinga (7 AM) → Anjaneri Fort viewpoint or Coin Museum → Sunset at Sula Vineyards.\n"
            "You can customise costs and download a PDF inside our Itinerary Planner!"
        )
    elif any(k in msg for k in ["3d", "model", "explorer", "monument"]):
        reply = (
            "Our interactive 3D Heritage Explorer features real-time WebGL architectural models for "
            "Trimbakeshwar Temple, Pandavleni Caves, and Anjaneri Fort with clickable historical hotspots. "
            "Visit the 3D Explorer tab to orbit, zoom, and switch lighting moods."
        )
    elif any(k in msg for k in ["food", "eat", "misal", "restaurant"]):
        reply = (
            "Must-try Nashik flavours include wood-fired Misal Pav (Sadhana or Shamsundar), "
            "Kondaji Chivda from Old Nashik, Sabudana Vada near Panchavati, and sunset dining overlooking Gangapur's vineyards."
        )
    elif any(k in msg for k in ["reach", "train", "bus", "flight", "mumbai", "pune"]):
        reply = (
            "Nashik is ~170 km from Mumbai (3.5 hrs via Kasara Ghat) and ~210 km from Pune. "
            "Nashik Road Railway Station (NK) connects directly with express trains, and Ozar Airport offers domestic flights."
        )
    elif any(k in msg for k in ["trek", "fort", "waterfall", "monsoon", "harihar", "anjaneri"]):
        reply = (
            "For trekking & nature, explore Anjaneri Fort (moderate, 4 hrs), Harihar Fort (steep rock-cut steps, start by 6:30 AM), "
            "and Dugarwadi Waterfall during July–October. Always carry 2L water and high-grip footwear."
        )
    elif any(k in msg for k in ["temple", "trimbak", "ramkund", "kalaram", "muktidham"]):
        reply = (
            "Top sacred sites in Nashik: Trimbakeshwar Jyotirlinga (open 5:30 AM–9 PM), Kalaram Temple (1790 black-stone architecture), "
            "Ramkund & Panchavati Ghats (evening aarti at 6:30 PM), and marble-clad Muktidham."
        )
    else:
        matched = Attraction.query.filter(Attraction.name.ilike(f"%{msg}%")).first()
        if matched:
            reply = (
                f"{matched.name} ({matched.category}) — {matched.short_description} "
                f"Hours: {matched.opening_hours}. Entry: {matched.entry_fee}. Best season: {matched.best_season}."
            )
        else:
            reply = (
                "I'm your Nashik Heritage guide! Try asking about:\n"
                "• 'Plan a 2-day itinerary'\n"
                "• 'Best temples to visit'\n"
                "• 'Monsoon forts and waterfalls'\n"
                "• 'Local food recommendations'\n"
                "• 'How to reach from Mumbai'"
            )
    return jsonify({"reply": reply})
