from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import current_user, login_required
from app import db
from app.models import Attraction, Destination, Review, Favourite
from app.forms import ReviewForm

attractions_bp = Blueprint("attractions", __name__)


@attractions_bp.route("/attractions")
def list_attractions():
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    destination_id = request.args.get("destination", type=int)
    sort_by = request.args.get("sort", "rating")
    page = request.args.get("page", 1, type=int)

    query = Attraction.query
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            db.or_(
                Attraction.name.ilike(pattern),
                Attraction.short_description.ilike(pattern),
                Attraction.category.ilike(pattern),
                Attraction.address.ilike(pattern),
            )
        )
    if category:
        query = query.filter(Attraction.category == category)
    if destination_id:
        query = query.filter(Attraction.destination_id == destination_id)

    if sort_by == "name":
        query = query.order_by(Attraction.name.asc())
    elif sort_by == "cost":
        query = query.order_by(Attraction.estimated_cost.asc())
    else:
        query = query.order_by(Attraction.rating_avg.desc(), Attraction.is_featured.desc())

    per_page = current_app.config.get("ITEMS_PER_PAGE", 9)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    categories = [
        row[0] for row in db.session.query(Attraction.category).distinct().order_by(Attraction.category).all()
    ]
    destinations = Destination.query.order_by(Destination.name).all()

    fav_ids = set()
    if current_user.is_authenticated:
        fav_ids = {f.attraction_id for f in Favourite.query.filter_by(user_id=current_user.id).all()}

    return render_template(
        "attractions.html",
        attractions=pagination.items,
        pagination=pagination,
        categories=categories,
        destinations=destinations,
        search=search,
        selected_category=category,
        selected_destination=destination_id,
        sort_by=sort_by,
        fav_ids=fav_ids,
    )


@attractions_bp.route("/attractions/<slug>", methods=["GET", "POST"])
def attraction_detail(slug):
    attraction = Attraction.query.filter_by(slug=slug).first_or_404()
    form = ReviewForm()

    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash("Please sign in to submit a review.", "info")
            return redirect(url_for("auth.login", next=request.url))
        review = Review(
            user_id=current_user.id,
            attraction_id=attraction.id,
            rating=int(form.rating.data),
            title=(form.title.data or "").strip(),
            comment=form.comment.data.strip(),
            is_approved=True,
        )
        db.session.add(review)
        db.session.commit()
        attraction.recalculate_rating()
        db.session.commit()
        flash("Thank you for sharing your review!", "success")
        return redirect(url_for("attractions.attraction_detail", slug=attraction.slug))

    reviews = (
        Review.query.filter_by(attraction_id=attraction.id, is_approved=True)
        .order_by(Review.created_at.desc())
        .all()
    )
    nearby = (
        Attraction.query.filter(
            Attraction.id != attraction.id,
            Attraction.destination_id == attraction.destination_id,
        )
        .limit(3)
        .all()
    )
    is_fav = False
    if current_user.is_authenticated:
        is_fav = (
            Favourite.query.filter_by(user_id=current_user.id, attraction_id=attraction.id).first()
            is not None
        )

    return render_template(
        "attraction_detail.html",
        attraction=attraction,
        reviews=reviews,
        nearby=nearby,
        is_fav=is_fav,
        form=form,
    )


@attractions_bp.route("/attractions/<int:attraction_id>/favourite", methods=["POST"])
@login_required
def toggle_favourite_form(attraction_id):
    attraction = db.session.get(Attraction, attraction_id)
    if not attraction:
        flash("Attraction not found.", "danger")
        return redirect(url_for("attractions.list_attractions"))

    fav = Favourite.query.filter_by(user_id=current_user.id, attraction_id=attraction_id).first()
    if fav:
        db.session.delete(fav)
        db.session.commit()
        flash(f"Removed {attraction.name} from favourites.", "info")
    else:
        db.session.add(Favourite(user_id=current_user.id, attraction_id=attraction_id))
        db.session.commit()
        flash(f"Saved {attraction.name} to your favourites!", "success")
    return redirect(request.referrer or url_for("attractions.attraction_detail", slug=attraction.slug))
