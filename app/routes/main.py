from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from app import db
from app.models import (
    Destination,
    Attraction,
    Heritage,
    CulturalEvent,
    TravelGuide,
    Review,
    VisitorInformation,
    ContactEnquiry,
    NewsletterSubscriber,
)
from app.forms import ContactForm

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    featured_attractions = (
        Attraction.query.filter_by(is_featured=True)
        .order_by(Attraction.rating_avg.desc())
        .limit(6)
        .all()
    )
    popular_heritage = (
        Attraction.query.filter_by(is_popular=True)
        .order_by(Attraction.rating_avg.desc())
        .limit(4)
        .all()
    )
    destinations = Destination.query.filter_by(is_featured=True).limit(4).all()
    cultural_experiences = (
        Heritage.query.filter(Heritage.section_type.in_(["tradition", "art_craft", "food", "story"]))
        .order_by(Heritage.sort_order)
        .limit(4)
        .all()
    )
    featured_guides = TravelGuide.query.filter_by(is_featured=True).limit(3).all()
    testimonials = (
        Review.query.filter_by(is_approved=True)
        .order_by(Review.rating.desc(), Review.created_at.desc())
        .limit(4)
        .all()
    )
    stats = {
        "attractions": Attraction.query.count(),
        "destinations": Destination.query.count(),
        "heritage_records": Heritage.query.count() + CulturalEvent.query.count(),
        "guides": TravelGuide.query.count(),
    }
    return render_template(
        "index.html",
        featured_attractions=featured_attractions,
        popular_heritage=popular_heritage,
        destinations=destinations,
        cultural_experiences=cultural_experiences,
        featured_guides=featured_guides,
        testimonials=testimonials,
        stats=stats,
    )


@main_bp.route("/set-language/<lang>")
def set_language(lang):
    if lang in ("en", "hi", "mr"):
        session["lang"] = lang
    next_url = request.referrer or url_for("main.index")
    return redirect(next_url)


@main_bp.route("/visitor-info", methods=["GET", "POST"])
def visitor_info():
    form = ContactForm()
    if form.validate_on_submit():
        enquiry = ContactEnquiry(
            name=form.name.data.strip(),
            email=form.email.data.strip(),
            phone=(form.phone.data or "").strip(),
            subject=form.subject.data.strip(),
            message=form.message.data.strip(),
        )
        db.session.add(enquiry)
        db.session.commit()
        flash("Thank you! Your enquiry has been sent to our Nashik Heritage desk.", "success")
        return redirect(url_for("main.visitor_info"))

    selected_category = request.args.get("category", "").strip()
    query = VisitorInformation.query
    if selected_category:
        query = query.filter_by(category=selected_category)
    items = query.order_by(VisitorInformation.category, VisitorInformation.title).all()

    categories = [
        c[0] for c in db.session.query(VisitorInformation.category).distinct().order_by(VisitorInformation.category).all()
    ]
    return render_template(
        "visitor_info.html",
        items=items,
        categories=categories,
        selected_category=selected_category,
        form=form,
    )


@main_bp.route("/newsletter", methods=["POST"])
def subscribe_newsletter():
    email = (request.form.get("email") or (request.get_json(silent=True) or {}).get("email") or "").strip().lower()
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json
    if not email or "@" not in email or "." not in email:
        if is_ajax:
            return jsonify({"ok": False, "message": "Please enter a valid email address."}), 400
        flash("Please enter a valid email address.", "danger")
        return redirect(request.referrer or url_for("main.index"))

    existing = NewsletterSubscriber.query.filter_by(email=email).first()
    if existing:
        msg = "You are already subscribed to Nashik Heritage stories."
        if is_ajax:
            return jsonify({"ok": True, "message": msg})
        flash(msg, "info")
        return redirect(request.referrer or url_for("main.index"))

    db.session.add(NewsletterSubscriber(email=email))
    db.session.commit()
    msg = "Welcome! You'll receive curated Nashik heritage dispatches."
    if is_ajax:
        return jsonify({"ok": True, "message": msg})
    flash(msg, "success")
    return redirect(request.referrer or url_for("main.index"))
