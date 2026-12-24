from datetime import datetime, timezone
from app import db


def utcnow():
    return datetime.now(timezone.utc)


class Itinerary(db.Model):
    __tablename__ = "itineraries"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    destination_id = db.Column(db.Integer, db.ForeignKey("destinations.id", ondelete="SET NULL"), nullable=True)
    title = db.Column(db.String(160), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    travelers_count = db.Column(db.Integer, default=2)
    notes = db.Column(db.Text, default="")
    estimated_budget = db.Column(db.Float, default=0.0)
    estimated_distance_km = db.Column(db.Float, default=0.0)
    is_public = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    user = db.relationship("User", back_populates="itineraries")
    destination = db.relationship("Destination", back_populates="itineraries")
    days = db.relationship(
        "ItineraryDay",
        back_populates="itinerary",
        cascade="all, delete-orphan",
        order_by="ItineraryDay.day_number",
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "destination_id": self.destination_id,
            "destination_name": self.destination.name if self.destination else "Nashik",
            "title": self.title,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "travelers_count": self.travelers_count,
            "notes": self.notes,
            "estimated_budget": self.estimated_budget,
            "estimated_distance_km": self.estimated_distance_km,
            "is_public": self.is_public,
            "days": [d.to_dict() for d in self.days],
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ItineraryDay(db.Model):
    __tablename__ = "itinerary_days"

    id = db.Column(db.Integer, primary_key=True)
    itinerary_id = db.Column(db.Integer, db.ForeignKey("itineraries.id", ondelete="CASCADE"), nullable=False, index=True)
    day_number = db.Column(db.Integer, nullable=False)
    day_date = db.Column(db.Date, nullable=True)
    theme = db.Column(db.String(140), default="Explore & Discover")

    itinerary = db.relationship("Itinerary", back_populates="days")
    stops = db.relationship(
        "ItineraryStop",
        back_populates="day",
        cascade="all, delete-orphan",
        order_by="ItineraryStop.stop_order",
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "day_number": self.day_number,
            "day_date": self.day_date.isoformat() if self.day_date else None,
            "theme": self.theme,
            "stops": [s.to_dict() for s in self.stops],
        }


class ItineraryStop(db.Model):
    __tablename__ = "itinerary_stops"

    id = db.Column(db.Integer, primary_key=True)
    day_id = db.Column(db.Integer, db.ForeignKey("itinerary_days.id", ondelete="CASCADE"), nullable=False, index=True)
    attraction_id = db.Column(db.Integer, db.ForeignKey("attractions.id", ondelete="SET NULL"), nullable=True)
    custom_title = db.Column(db.String(160), default="")
    stop_order = db.Column(db.Integer, nullable=False, default=1)
    start_time = db.Column(db.String(20), default="09:00")
    duration_hrs = db.Column(db.Float, default=2.0)
    estimated_cost = db.Column(db.Float, default=0.0)
    distance_from_prev_km = db.Column(db.Float, default=0.0)
    notes = db.Column(db.String(300), default="")

    day = db.relationship("ItineraryDay", back_populates="stops")
    attraction = db.relationship("Attraction", back_populates="itinerary_stops")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "attraction_id": self.attraction_id,
            "title": self.attraction.name if self.attraction else self.custom_title,
            "category": self.attraction.category if self.attraction else "Custom",
            "image_url": self.attraction.image_url if self.attraction else "",
            "latitude": self.attraction.latitude if self.attraction else None,
            "longitude": self.attraction.longitude if self.attraction else None,
            "stop_order": self.stop_order,
            "start_time": self.start_time,
            "duration_hrs": self.duration_hrs,
            "estimated_cost": self.estimated_cost,
            "distance_from_prev_km": self.distance_from_prev_km,
            "notes": self.notes,
        }
