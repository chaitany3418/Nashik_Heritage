from datetime import datetime, timezone
from app import db


def utcnow():
    return datetime.now(timezone.utc)


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    attraction_id = db.Column(db.Integer, db.ForeignKey("attractions.id", ondelete="CASCADE"), nullable=False, index=True)
    rating = db.Column(db.Integer, nullable=False)  # 1 to 5
    title = db.Column(db.String(140), default="")
    comment = db.Column(db.Text, nullable=False)
    is_approved = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    user = db.relationship("User", back_populates="reviews")
    attraction = db.relationship("Attraction", back_populates="reviews")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_name": self.user.full_name if self.user else "Guest",
            "attraction_id": self.attraction_id,
            "attraction_name": self.attraction.name if self.attraction else "",
            "rating": self.rating,
            "title": self.title,
            "comment": self.comment,
            "is_approved": self.is_approved,
            "created_at": self.created_at.strftime("%b %d, %Y") if self.created_at else "",
        }


class Favourite(db.Model):
    __tablename__ = "favourites"
    __table_args__ = (
        db.UniqueConstraint("user_id", "attraction_id", name="uq_user_attraction_fav"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    attraction_id = db.Column(db.Integer, db.ForeignKey("attractions.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    user = db.relationship("User", back_populates="favourites")
    attraction = db.relationship("Attraction", back_populates="favourites")


class VisitorInformation(db.Model):
    __tablename__ = "visitor_information"

    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(80), nullable=False, index=True)
    # 'Emergency', 'Help Centre', 'Hospital', 'Police', 'Transport', 'Parking',
    # 'Accommodation', 'Restaurant', 'Accessibility', 'Guidelines', 'Rules'
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False)
    contact_number = db.Column(db.String(80), default="")
    address = db.Column(db.String(260), default="")
    hours = db.Column(db.String(100), default="")
    verification_status = db.Column(db.String(40), default="Verified")  # 'Verified' or 'Needs Verification'
    last_verified = db.Column(db.String(40), default="Dec 2026")
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "category": self.category,
            "title": self.title,
            "description": self.description,
            "contact_number": self.contact_number,
            "address": self.address,
            "hours": self.hours,
            "verification_status": self.verification_status,
            "last_verified": self.last_verified,
        }


class ContactEnquiry(db.Model):
    __tablename__ = "contact_enquiries"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(30), default="")
    subject = db.Column(db.String(180), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), default="new")  # 'new', 'in_progress', 'resolved'
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class NewsletterSubscriber(db.Model):
    __tablename__ = "newsletter_subscribers"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
