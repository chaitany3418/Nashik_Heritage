from flask import Blueprint, render_template, request
from app import db
from app.models import Heritage, CulturalEvent, TravelGuide, Gallery, Attraction

heritage_bp = Blueprint("heritage", __name__)


@heritage_bp.route("/heritage")
def heritage_page():
    timeline = Heritage.query.filter_by(section_type="timeline").order_by(Heritage.sort_order).all()
    traditions = Heritage.query.filter_by(section_type="tradition").order_by(Heritage.sort_order).all()
    arts = Heritage.query.filter_by(section_type="art_craft").order_by(Heritage.sort_order).all()
    food = Heritage.query.filter_by(section_type="food").order_by(Heritage.sort_order).all()
    personalities = Heritage.query.filter_by(section_type="personality").order_by(Heritage.sort_order).all()
    architecture = Heritage.query.filter_by(section_type="architecture").order_by(Heritage.sort_order).all()
    stories = Heritage.query.filter_by(section_type="story").order_by(Heritage.sort_order).all()
    events = CulturalEvent.query.order_by(CulturalEvent.is_major.desc(), CulturalEvent.id.asc()).all()

    return render_template(
        "heritage.html",
        timeline=timeline,
        traditions=traditions,
        arts=arts,
        food=food,
        personalities=personalities,
        architecture=architecture,
        stories=stories,
        events=events,
    )


@heritage_bp.route("/3d-explorer")
def explorer_3d():
    selected_key = request.args.get("model", "trimbakeshwar").strip().lower()
    monuments = Attraction.query.filter(Attraction.model_3d_key != "").order_by(Attraction.id).all()
    return render_template(
        "explorer_3d.html",
        monuments=monuments,
        selected_key=selected_key,
    )


@heritage_bp.route("/travel-guides")
def travel_guides():
    selected_category = request.args.get("category", "").strip()
    query = TravelGuide.query
    if selected_category:
        query = query.filter_by(category=selected_category)
    guides = query.order_by(TravelGuide.is_featured.desc(), TravelGuide.id.asc()).all()
    categories = [
        r[0] for r in db.session.query(TravelGuide.category).distinct().order_by(TravelGuide.category).all()
    ]
    return render_template(
        "travel_guides.html",
        guides=guides,
        categories=categories,
        selected_category=selected_category,
    )


@heritage_bp.route("/gallery")
def gallery():
    selected_category = request.args.get("category", "").strip()
    media_type = request.args.get("type", "").strip()
    query = Gallery.query
    if selected_category:
        query = query.filter_by(category=selected_category)
    if media_type in ("image", "video"):
        query = query.filter_by(media_type=media_type)
    items = query.order_by(Gallery.id.asc()).all()
    categories = [
        r[0] for r in db.session.query(Gallery.category).distinct().order_by(Gallery.category).all()
    ]
    return render_template(
        "gallery.html",
        items=items,
        categories=categories,
        selected_category=selected_category,
        selected_type=media_type,
    )
