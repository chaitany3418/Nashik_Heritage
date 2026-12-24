from datetime import datetime, timezone
from app import db


def utcnow():
    return datetime.now(timezone.utc)


class Destination(db.Model):
    __tablename__ = "destinations"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False, index=True)
    slug = db.Column(db.String(140), unique=True, nullable=False, index=True)
    region = db.Column(db.String(120), default="Nashik, Maharashtra")
    tagline = db.Column(db.String(220), default="")
    description = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(400), default="")
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    best_season = db.Column(db.String(100), default="October – March")
    is_featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    attractions = db.relationship("Attraction", back_populates="destination", cascade="all, delete-orphan", lazy="dynamic")
    travel_guides = db.relationship("TravelGuide", back_populates="destination", cascade="all, delete-orphan", lazy="dynamic")
    itineraries = db.relationship("Itinerary", back_populates="destination", lazy="dynamic")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "region": self.region,
            "tagline": self.tagline,
            "description": self.description,
            "image_url": self.image_url,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "best_season": self.best_season,
            "is_featured": self.is_featured,
            "attraction_count": self.attractions.count(),
        }


class Attraction(db.Model):
    __tablename__ = "attractions"

    id = db.Column(db.Integer, primary_key=True)
    destination_id = db.Column(db.Integer, db.ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False, index=True)
    name = db.Column(db.String(150), unique=True, nullable=False, index=True)
    slug = db.Column(db.String(170), unique=True, nullable=False, index=True)
    category = db.Column(db.String(80), nullable=False, index=True)
    short_description = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text, nullable=False)
    historical_info = db.Column(db.Text, default="")
    address = db.Column(db.String(300), nullable=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    opening_hours = db.Column(db.String(150), default="06:00 AM – 06:00 PM")
    entry_fee = db.Column(db.String(120), default="Free")
    estimated_cost = db.Column(db.Float, default=0.0)
    recommended_duration_hrs = db.Column(db.Float, default=2.0)
    best_season = db.Column(db.String(100), default="October – March")
    image_url = db.Column(db.String(400), default="")
    gallery_json = db.Column(db.Text, default="[]")
    model_3d_key = db.Column(db.String(80), default="")  # e.g. 'trimbakeshwar', 'pandavleni', 'anjaneri'
    model_3d_url = db.Column(db.String(400), default="")  # optional custom .glb/.gltf path
    rating_avg = db.Column(db.Float, default=4.6)
    review_count = db.Column(db.Integer, default=0)
    is_featured = db.Column(db.Boolean, default=False)
    is_popular = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    destination = db.relationship("Destination", back_populates="attractions")
    reviews = db.relationship("Review", back_populates="attraction", cascade="all, delete-orphan", lazy="dynamic")
    favourites = db.relationship("Favourite", back_populates="attraction", cascade="all, delete-orphan", lazy="dynamic")
    itinerary_stops = db.relationship("ItineraryStop", back_populates="attraction", lazy="dynamic")

    def recalculate_rating(self):
        reviews = self.reviews.filter_by(is_approved=True).all()
        if reviews:
            self.rating_avg = round(sum(r.rating for r in reviews) / len(reviews), 1)
            self.review_count = len(reviews)
        else:
            self.rating_avg = 4.6
            self.review_count = 0

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "destination_id": self.destination_id,
            "destination_name": self.destination.name if self.destination else "",
            "name": self.name,
            "slug": self.slug,
            "category": self.category,
            "short_description": self.short_description,
            "description": self.description,
            "historical_info": self.historical_info,
            "address": self.address,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "opening_hours": self.opening_hours,
            "entry_fee": self.entry_fee,
            "estimated_cost": self.estimated_cost,
            "recommended_duration_hrs": self.recommended_duration_hrs,
            "best_season": self.best_season,
            "image_url": self.image_url,
            "model_3d_key": self.model_3d_key,
            "model_3d_url": self.model_3d_url,
            "rating_avg": self.rating_avg,
            "review_count": self.review_count,
            "is_featured": self.is_featured,
            "is_popular": self.is_popular,
        }


class Heritage(db.Model):
    __tablename__ = "heritage_entries"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    section_type = db.Column(db.String(60), nullable=False, index=True)
    # section_type: 'timeline', 'tradition', 'art_craft', 'food', 'personality', 'architecture', 'story'
    era = db.Column(db.String(80), default="")
    year_label = db.Column(db.String(60), default="")
    summary = db.Column(db.String(320), nullable=False)
    content = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(400), default="")
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "section_type": self.section_type,
            "era": self.era,
            "year_label": self.year_label,
            "summary": self.summary,
            "content": self.content,
            "image_url": self.image_url,
            "sort_order": self.sort_order,
        }


class CulturalEvent(db.Model):
    __tablename__ = "cultural_events"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    month_season = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(150), default="Nashik")
    description = db.Column(db.Text, nullable=False)
    highlights = db.Column(db.String(300), default="")
    image_url = db.Column(db.String(400), default="")
    is_major = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "month_season": self.month_season,
            "location": self.location,
            "description": self.description,
            "highlights": self.highlights,
            "image_url": self.image_url,
            "is_major": self.is_major,
        }


class TravelGuide(db.Model):
    __tablename__ = "travel_guides"

    id = db.Column(db.Integer, primary_key=True)
    destination_id = db.Column(db.Integer, db.ForeignKey("destinations.id", ondelete="SET NULL"), nullable=True)
    title = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(80), nullable=False, index=True)
    # 'Transport', 'Stay', 'Food', 'Budget', 'Safety', 'Language', 'Season', 'Recommendations'
    summary = db.Column(db.String(300), nullable=False)
    content = db.Column(db.Text, nullable=False)
    how_to_reach = db.Column(db.Text, default="")
    estimated_budget = db.Column(db.String(120), default="")
    best_time = db.Column(db.String(120), default="October – March")
    language_tips = db.Column(db.String(200), default="Marathi, Hindi, English")
    safety_tips = db.Column(db.Text, default="")
    image_url = db.Column(db.String(400), default="")
    is_featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    destination = db.relationship("Destination", back_populates="travel_guides")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "destination_id": self.destination_id,
            "title": self.title,
            "category": self.category,
            "summary": self.summary,
            "content": self.content,
            "how_to_reach": self.how_to_reach,
            "estimated_budget": self.estimated_budget,
            "best_time": self.best_time,
            "language_tips": self.language_tips,
            "safety_tips": self.safety_tips,
            "image_url": self.image_url,
            "is_featured": self.is_featured,
        }


class Gallery(db.Model):
    __tablename__ = "gallery_items"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    caption = db.Column(db.String(300), default="")
    category = db.Column(db.String(80), nullable=False, index=True)
    media_type = db.Column(db.String(20), nullable=False, default="image")  # 'image' or 'video'
    media_url = db.Column(db.String(450), nullable=False)
    thumbnail_url = db.Column(db.String(450), default="")
    location = db.Column(db.String(120), default="Nashik")
    photographer = db.Column(db.String(100), default="Nashik Heritage Archive")
    aspect_hint = db.Column(db.String(20), default="landscape")  # 'portrait', 'landscape', 'tall'
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "caption": self.caption,
            "category": self.category,
            "media_type": self.media_type,
            "media_url": self.media_url,
            "thumbnail_url": self.thumbnail_url or self.media_url,
            "location": self.location,
            "photographer": self.photographer,
            "aspect_hint": self.aspect_hint,
        }
