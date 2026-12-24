from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.models import (
    User,
    Destination,
    Attraction,
    Heritage,
    CulturalEvent,
    TravelGuide,
    Gallery,
    Itinerary,
    Review,
    VisitorInformation,
    ContactEnquiry,
    NewsletterSubscriber,
)
from app.forms import (
    DestinationForm,
    AttractionForm,
    HeritageForm,
    CulturalEventForm,
    TravelGuideForm,
    GalleryForm,
    VisitorInfoForm,
)

admin_bp = Blueprint("admin", __name__)


def slugify(text: str) -> str:
    return (
        text.lower()
        .replace("&", "and")
        .replace("(", "")
        .replace(")", "")
        .replace(",", "")
        .replace("'", "")
        .replace(" ", "-")
        .replace("--", "-")
    )


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash("Administrator privileges are required to access this area.", "danger")
            return redirect(url_for("main.index"))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route("/")
@admin_required
def dashboard():
    stats = {
        "users": User.query.count(),
        "destinations": Destination.query.count(),
        "attractions": Attraction.query.count(),
        "heritage": Heritage.query.count(),
        "events": CulturalEvent.query.count(),
        "guides": TravelGuide.query.count(),
        "gallery": Gallery.query.count(),
        "itineraries": Itinerary.query.count(),
        "reviews": Review.query.count(),
        "enquiries_new": ContactEnquiry.query.filter_by(status="new").count(),
        "subscribers": NewsletterSubscriber.query.count(),
    }
    recent_enquiries = ContactEnquiry.query.order_by(ContactEnquiry.created_at.desc()).limit(5).all()
    recent_reviews = Review.query.order_by(Review.created_at.desc()).limit(5).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_enquiries=recent_enquiries,
        recent_reviews=recent_reviews,
        recent_users=recent_users,
    )


# ── ATTRACTIONS CRUD ─────────────────────────────────────────────
@admin_bp.route("/attractions")
@admin_required
def attractions_list():
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    query = Attraction.query
    if q:
        query = query.filter(Attraction.name.ilike(f"%{q}%"))
    pagination = query.order_by(Attraction.id.desc()).paginate(page=page, per_page=current_app.config["ADMIN_PER_PAGE"], error_out=False)
    rows = [
        {
            "id": a.id,
            "primary": a.name,
            "meta": a.category,
            "sub": a.destination.name if a.destination else "—",
            "badge": f"★ {a.rating_avg}",
            "edit_url": url_for("admin.attraction_edit", item_id=a.id),
            "delete_url": url_for("admin.attraction_delete", item_id=a.id),
        }
        for a in pagination.items
    ]
    return render_template(
        "admin/manage_list.html",
        title="Manage Attractions",
        add_url=url_for("admin.attraction_create"),
        add_label="Add Attraction",
        columns=["Attraction", "Category", "Destination", "Rating"],
        rows=rows,
        pagination=pagination,
        search=q,
    )


@admin_bp.route("/attractions/new", methods=["GET", "POST"])
@admin_required
def attraction_create():
    form = AttractionForm()
    form.destination_id.choices = [(d.id, d.name) for d in Destination.query.order_by(Destination.name).all()]
    if form.validate_on_submit():
        attr = Attraction(
            name=form.name.data.strip(),
            slug=slugify(form.name.data.strip()),
            destination_id=form.destination_id.data,
            category=form.category.data,
            short_description=form.short_description.data.strip(),
            description=form.description.data.strip(),
            historical_info=(form.historical_info.data or "").strip(),
            address=form.address.data.strip(),
            latitude=form.latitude.data,
            longitude=form.longitude.data,
            opening_hours=(form.opening_hours.data or "06:00 AM – 06:00 PM").strip(),
            entry_fee=(form.entry_fee.data or "Free").strip(),
            estimated_cost=form.estimated_cost.data or 0.0,
            recommended_duration_hrs=form.recommended_duration_hrs.data or 2.0,
            best_season=(form.best_season.data or "October – March").strip(),
            image_url=(form.image_url.data or "").strip(),
            model_3d_key=(form.model_3d_key.data or "").strip().lower(),
            model_3d_url=(form.model_3d_url.data or "").strip(),
            is_featured=form.is_featured.data,
            is_popular=form.is_popular.data,
        )
        db.session.add(attr)
        db.session.commit()
        flash(f"Attraction '{attr.name}' created.", "success")
        return redirect(url_for("admin.attractions_list"))
    return render_template("admin/manage_form.html", title="Add New Attraction", form=form, back_url=url_for("admin.attractions_list"))


@admin_bp.route("/attractions/<int:item_id>/edit", methods=["GET", "POST"])
@admin_required
def attraction_edit(item_id):
    attr = db.session.get(Attraction, item_id)
    if not attr:
        flash("Attraction not found.", "danger")
        return redirect(url_for("admin.attractions_list"))
    form = AttractionForm(obj=attr)
    form.destination_id.choices = [(d.id, d.name) for d in Destination.query.order_by(Destination.name).all()]
    if form.validate_on_submit():
        form.populate_obj(attr)
        attr.slug = slugify(attr.name)
        db.session.commit()
        flash(f"Attraction '{attr.name}' updated.", "success")
        return redirect(url_for("admin.attractions_list"))
    return render_template("admin/manage_form.html", title=f"Edit: {attr.name}", form=form, back_url=url_for("admin.attractions_list"))


@admin_bp.route("/attractions/<int:item_id>/delete", methods=["POST"])
@admin_required
def attraction_delete(item_id):
    attr = db.session.get(Attraction, item_id)
    if attr:
        db.session.delete(attr)
        db.session.commit()
        flash("Attraction deleted.", "info")
    return redirect(url_for("admin.attractions_list"))


# ── DESTINATIONS CRUD ────────────────────────────────────────────
@admin_bp.route("/destinations")
@admin_required
def destinations_list():
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    query = Destination.query
    if q:
        query = query.filter(Destination.name.ilike(f"%{q}%"))
    pagination = query.order_by(Destination.id.desc()).paginate(page=page, per_page=current_app.config["ADMIN_PER_PAGE"], error_out=False)
    rows = [
        {
            "id": d.id,
            "primary": d.name,
            "meta": d.region,
            "sub": d.best_season,
            "badge": f"{d.attractions.count()} sites",
            "edit_url": url_for("admin.destination_edit", item_id=d.id),
            "delete_url": url_for("admin.destination_delete", item_id=d.id),
        }
        for d in pagination.items
    ]
    return render_template(
        "admin/manage_list.html",
        title="Manage Destinations",
        add_url=url_for("admin.destination_create"),
        add_label="Add Destination",
        columns=["Destination", "Region", "Best Season", "Attractions"],
        rows=rows,
        pagination=pagination,
        search=q,
    )


@admin_bp.route("/destinations/new", methods=["GET", "POST"])
@admin_required
def destination_create():
    form = DestinationForm()
    if form.validate_on_submit():
        dest = Destination(slug=slugify(form.name.data.strip()))
        form.populate_obj(dest)
        db.session.add(dest)
        db.session.commit()
        flash("Destination added.", "success")
        return redirect(url_for("admin.destinations_list"))
    return render_template("admin/manage_form.html", title="Add Destination", form=form, back_url=url_for("admin.destinations_list"))


@admin_bp.route("/destinations/<int:item_id>/edit", methods=["GET", "POST"])
@admin_required
def destination_edit(item_id):
    dest = db.session.get(Destination, item_id)
    if not dest:
        return redirect(url_for("admin.destinations_list"))
    form = DestinationForm(obj=dest)
    if form.validate_on_submit():
        form.populate_obj(dest)
        dest.slug = slugify(dest.name)
        db.session.commit()
        flash("Destination updated.", "success")
        return redirect(url_for("admin.destinations_list"))
    return render_template("admin/manage_form.html", title=f"Edit: {dest.name}", form=form, back_url=url_for("admin.destinations_list"))


@admin_bp.route("/destinations/<int:item_id>/delete", methods=["POST"])
@admin_required
def destination_delete(item_id):
    dest = db.session.get(Destination, item_id)
    if dest:
        db.session.delete(dest)
        db.session.commit()
        flash("Destination deleted.", "info")
    return redirect(url_for("admin.destinations_list"))


# ── HERITAGE CRUD ────────────────────────────────────────────────
@admin_bp.route("/heritage")
@admin_required
def heritage_list():
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    query = Heritage.query
    if q:
        query = query.filter(Heritage.title.ilike(f"%{q}%"))
    pagination = query.order_by(Heritage.section_type, Heritage.sort_order).paginate(page=page, per_page=current_app.config["ADMIN_PER_PAGE"], error_out=False)
    rows = [
        {
            "id": h.id,
            "primary": h.title,
            "meta": h.section_type.replace("_", " ").title(),
            "sub": h.era or "—",
            "badge": h.year_label or "—",
            "edit_url": url_for("admin.heritage_edit", item_id=h.id),
            "delete_url": url_for("admin.heritage_delete", item_id=h.id),
        }
        for h in pagination.items
    ]
    return render_template(
        "admin/manage_list.html",
        title="Manage Heritage Entries",
        add_url=url_for("admin.heritage_create"),
        add_label="Add Heritage Entry",
        columns=["Title", "Section", "Era", "Year"],
        rows=rows,
        pagination=pagination,
        search=q,
    )


@admin_bp.route("/heritage/new", methods=["GET", "POST"])
@admin_required
def heritage_create():
    form = HeritageForm()
    if form.validate_on_submit():
        item = Heritage()
        form.populate_obj(item)
        db.session.add(item)
        db.session.commit()
        flash("Heritage entry saved.", "success")
        return redirect(url_for("admin.heritage_list"))
    return render_template("admin/manage_form.html", title="Add Heritage Entry", form=form, back_url=url_for("admin.heritage_list"))


@admin_bp.route("/heritage/<int:item_id>/edit", methods=["GET", "POST"])
@admin_required
def heritage_edit(item_id):
    item = db.session.get(Heritage, item_id)
    if not item:
        return redirect(url_for("admin.heritage_list"))
    form = HeritageForm(obj=item)
    if form.validate_on_submit():
        form.populate_obj(item)
        db.session.commit()
        flash("Heritage entry updated.", "success")
        return redirect(url_for("admin.heritage_list"))
    return render_template("admin/manage_form.html", title=f"Edit: {item.title}", form=form, back_url=url_for("admin.heritage_list"))


@admin_bp.route("/heritage/<int:item_id>/delete", methods=["POST"])
@admin_required
def heritage_delete(item_id):
    item = db.session.get(Heritage, item_id)
    if item:
        db.session.delete(item)
        db.session.commit()
        flash("Heritage entry deleted.", "info")
    return redirect(url_for("admin.heritage_list"))


# ── TRAVEL GUIDES CRUD ───────────────────────────────────────────
@admin_bp.route("/guides")
@admin_required
def guides_list():
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    query = TravelGuide.query
    if q:
        query = query.filter(TravelGuide.title.ilike(f"%{q}%"))
    pagination = query.order_by(TravelGuide.id.desc()).paginate(page=page, per_page=current_app.config["ADMIN_PER_PAGE"], error_out=False)
    rows = [
        {
            "id": g.id,
            "primary": g.title,
            "meta": g.category,
            "sub": g.best_time or "—",
            "badge": "Featured" if g.is_featured else "Standard",
            "edit_url": url_for("admin.guide_edit", item_id=g.id),
            "delete_url": url_for("admin.guide_delete", item_id=g.id),
        }
        for g in pagination.items
    ]
    return render_template(
        "admin/manage_list.html",
        title="Manage Travel Guides",
        add_url=url_for("admin.guide_create"),
        add_label="Add Guide",
        columns=["Guide", "Category", "Best Time", "Status"],
        rows=rows,
        pagination=pagination,
        search=q,
    )


@admin_bp.route("/guides/new", methods=["GET", "POST"])
@admin_required
def guide_create():
    form = TravelGuideForm()
    form.destination_id.choices = [(d.id, d.name) for d in Destination.query.order_by(Destination.name).all()]
    if form.validate_on_submit():
        item = TravelGuide()
        form.populate_obj(item)
        db.session.add(item)
        db.session.commit()
        flash("Travel guide added.", "success")
        return redirect(url_for("admin.guides_list"))
    return render_template("admin/manage_form.html", title="Add Travel Guide", form=form, back_url=url_for("admin.guides_list"))


@admin_bp.route("/guides/<int:item_id>/edit", methods=["GET", "POST"])
@admin_required
def guide_edit(item_id):
    item = db.session.get(TravelGuide, item_id)
    if not item:
        return redirect(url_for("admin.guides_list"))
    form = TravelGuideForm(obj=item)
    form.destination_id.choices = [(d.id, d.name) for d in Destination.query.order_by(Destination.name).all()]
    if form.validate_on_submit():
        form.populate_obj(item)
        db.session.commit()
        flash("Travel guide updated.", "success")
        return redirect(url_for("admin.guides_list"))
    return render_template("admin/manage_form.html", title=f"Edit: {item.title}", form=form, back_url=url_for("admin.guides_list"))


@admin_bp.route("/guides/<int:item_id>/delete", methods=["POST"])
@admin_required
def guide_delete(item_id):
    item = db.session.get(TravelGuide, item_id)
    if item:
        db.session.delete(item)
        db.session.commit()
        flash("Travel guide deleted.", "info")
    return redirect(url_for("admin.guides_list"))


# ── GALLERY CRUD ─────────────────────────────────────────────────
@admin_bp.route("/gallery")
@admin_required
def gallery_list():
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    query = Gallery.query
    if q:
        query = query.filter(Gallery.title.ilike(f"%{q}%"))
    pagination = query.order_by(Gallery.id.desc()).paginate(page=page, per_page=current_app.config["ADMIN_PER_PAGE"], error_out=False)
    rows = [
        {
            "id": g.id,
            "primary": g.title,
            "meta": g.category,
            "sub": g.location,
            "badge": g.media_type.title(),
            "edit_url": url_for("admin.gallery_edit", item_id=g.id),
            "delete_url": url_for("admin.gallery_delete", item_id=g.id),
        }
        for g in pagination.items
    ]
    return render_template(
        "admin/manage_list.html",
        title="Manage Gallery",
        add_url=url_for("admin.gallery_create"),
        add_label="Add Media",
        columns=["Title", "Category", "Location", "Type"],
        rows=rows,
        pagination=pagination,
        search=q,
    )


@admin_bp.route("/gallery/new", methods=["GET", "POST"])
@admin_required
def gallery_create():
    form = GalleryForm()
    if form.validate_on_submit():
        item = Gallery()
        form.populate_obj(item)
        db.session.add(item)
        db.session.commit()
        flash("Media item added to gallery.", "success")
        return redirect(url_for("admin.gallery_list"))
    return render_template("admin/manage_form.html", title="Add Gallery Media", form=form, back_url=url_for("admin.gallery_list"))


@admin_bp.route("/gallery/<int:item_id>/edit", methods=["GET", "POST"])
@admin_required
def gallery_edit(item_id):
    item = db.session.get(Gallery, item_id)
    if not item:
        return redirect(url_for("admin.gallery_list"))
    form = GalleryForm(obj=item)
    if form.validate_on_submit():
        form.populate_obj(item)
        db.session.commit()
        flash("Gallery item updated.", "success")
        return redirect(url_for("admin.gallery_list"))
    return render_template("admin/manage_form.html", title=f"Edit: {item.title}", form=form, back_url=url_for("admin.gallery_list"))


@admin_bp.route("/gallery/<int:item_id>/delete", methods=["POST"])
@admin_required
def gallery_delete(item_id):
    item = db.session.get(Gallery, item_id)
    if item:
        db.session.delete(item)
        db.session.commit()
        flash("Gallery item removed.", "info")
    return redirect(url_for("admin.gallery_list"))


# ── VISITOR INFO CRUD ────────────────────────────────────────────
@admin_bp.route("/visitor-info")
@admin_required
def visitor_info_list():
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    query = VisitorInformation.query
    if q:
        query = query.filter(VisitorInformation.title.ilike(f"%{q}%"))
    pagination = query.order_by(VisitorInformation.category, VisitorInformation.id).paginate(page=page, per_page=current_app.config["ADMIN_PER_PAGE"], error_out=False)
    rows = [
        {
            "id": v.id,
            "primary": v.title,
            "meta": v.category,
            "sub": v.contact_number or "—",
            "badge": v.verification_status,
            "edit_url": url_for("admin.visitor_info_edit", item_id=v.id),
            "delete_url": url_for("admin.visitor_info_delete", item_id=v.id),
        }
        for v in pagination.items
    ]
    return render_template(
        "admin/manage_list.html",
        title="Manage Visitor Information",
        add_url=url_for("admin.visitor_info_create"),
        add_label="Add Info Record",
        columns=["Title", "Category", "Contact", "Verification"],
        rows=rows,
        pagination=pagination,
        search=q,
    )


@admin_bp.route("/visitor-info/new", methods=["GET", "POST"])
@admin_required
def visitor_info_create():
    form = VisitorInfoForm()
    if form.validate_on_submit():
        item = VisitorInformation()
        form.populate_obj(item)
        db.session.add(item)
        db.session.commit()
        flash("Visitor info record created.", "success")
        return redirect(url_for("admin.visitor_info_list"))
    return render_template("admin/manage_form.html", title="Add Visitor Info", form=form, back_url=url_for("admin.visitor_info_list"))


@admin_bp.route("/visitor-info/<int:item_id>/edit", methods=["GET", "POST"])
@admin_required
def visitor_info_edit(item_id):
    item = db.session.get(VisitorInformation, item_id)
    if not item:
        return redirect(url_for("admin.visitor_info_list"))
    form = VisitorInfoForm(obj=item)
    if form.validate_on_submit():
        form.populate_obj(item)
        db.session.commit()
        flash("Visitor info updated.", "success")
        return redirect(url_for("admin.visitor_info_list"))
    return render_template("admin/manage_form.html", title=f"Edit: {item.title}", form=form, back_url=url_for("admin.visitor_info_list"))


@admin_bp.route("/visitor-info/<int:item_id>/delete", methods=["POST"])
@admin_required
def visitor_info_delete(item_id):
    item = db.session.get(VisitorInformation, item_id)
    if item:
        db.session.delete(item)
        db.session.commit()
        flash("Record deleted.", "info")
    return redirect(url_for("admin.visitor_info_list"))


# ── REVIEWS, USERS & ENQUIRIES ───────────────────────────────────
@admin_bp.route("/reviews")
@admin_required
def reviews_list():
    reviews = Review.query.order_by(Review.created_at.desc()).all()
    return render_template("admin/reviews.html", reviews=reviews)


@admin_bp.route("/reviews/<int:review_id>/toggle", methods=["POST"])
@admin_required
def review_toggle(review_id):
    rev = db.session.get(Review, review_id)
    if rev:
        rev.is_approved = not rev.is_approved
        db.session.commit()
        rev.attraction.recalculate_rating()
        db.session.commit()
        flash("Review visibility updated.", "success")
    return redirect(url_for("admin.reviews_list"))


@admin_bp.route("/reviews/<int:review_id>/delete", methods=["POST"])
@admin_required
def review_delete(review_id):
    rev = db.session.get(Review, review_id)
    if rev:
        attr = rev.attraction
        db.session.delete(rev)
        db.session.commit()
        if attr:
            attr.recalculate_rating()
            db.session.commit()
        flash("Review deleted.", "info")
    return redirect(url_for("admin.reviews_list"))


@admin_bp.route("/users")
@admin_required
def users_list():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=users)


@admin_bp.route("/users/<int:user_id>/toggle-role", methods=["POST"])
@admin_required
def user_toggle_role(user_id):
    u = db.session.get(User, user_id)
    if u and u.id != current_user.id:
        u.role = "user" if u.role == "admin" else "admin"
        db.session.commit()
        flash(f"Updated role for {u.full_name} to {u.role}.", "success")
    return redirect(url_for("admin.users_list"))


@admin_bp.route("/enquiries")
@admin_required
def enquiries_list():
    enquiries = ContactEnquiry.query.order_by(ContactEnquiry.created_at.desc()).all()
    return render_template("admin/enquiries.html", enquiries=enquiries)


@admin_bp.route("/enquiries/<int:enq_id>/status", methods=["POST"])
@admin_required
def enquiry_status(enq_id):
    enq = db.session.get(ContactEnquiry, enq_id)
    new_status = request.form.get("status", "resolved")
    if enq and new_status in ("new", "in_progress", "resolved"):
        enq.status = new_status
        db.session.commit()
        flash("Enquiry status updated.", "success")
    return redirect(url_for("admin.enquiries_list"))
