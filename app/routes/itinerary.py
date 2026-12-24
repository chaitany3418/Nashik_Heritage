from flask import Blueprint, render_template, request
from flask_login import current_user
from app.models import Destination, Attraction, Itinerary

itinerary_bp = Blueprint("itinerary", __name__)


@itinerary_bp.route("/itinerary")
def planner():
    destinations = Destination.query.order_by(Destination.name).all()
    attractions = Attraction.query.order_by(Attraction.category, Attraction.name).all()
    saved_itineraries = []
    edit_id = request.args.get("edit", type=int)
    if current_user.is_authenticated:
        saved_itineraries = (
            Itinerary.query.filter_by(user_id=current_user.id)
            .order_by(Itinerary.updated_at.desc())
            .all()
        )
    return render_template(
        "itinerary.html",
        destinations=destinations,
        attractions=attractions,
        saved_itineraries=saved_itineraries,
        edit_id=edit_id,
        attractions_json=[a.to_dict() for a in attractions],
    )
