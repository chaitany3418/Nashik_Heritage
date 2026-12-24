from flask_wtf import FlaskForm
from wtforms import (
    StringField, PasswordField, TextAreaField, BooleanField,
    SelectField, IntegerField, FloatField, SubmitField, DateField,
)
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional, NumberRange


ATTRACTION_CATEGORIES = [
    ("Historical Monuments", "Historical Monuments"),
    ("Forts & Palaces", "Forts & Palaces"),
    ("Temples", "Temples"),
    ("Museums", "Museums"),
    ("Waterfalls", "Waterfalls"),
    ("Lakes", "Lakes"),
    ("Mountains", "Mountains"),
    ("Nature Parks", "Nature Parks"),
    ("Religious Places", "Religious Places"),
    ("Cultural Destinations", "Cultural Destinations"),
]

HERITAGE_SECTIONS = [
    ("timeline", "Historical Timeline"),
    ("tradition", "Cultural Traditions"),
    ("art_craft", "Art & Handicrafts"),
    ("food", "Traditional Cuisine"),
    ("personality", "Historical Personalities"),
    ("architecture", "Architecture & Monuments"),
    ("story", "Local Historical Stories"),
]

GUIDE_CATEGORIES = [
    ("Transport", "Transport & How to Reach"),
    ("Stay", "Accommodation"),
    ("Food", "Local Restaurants & Dining"),
    ("Budget", "Travel Costs & Budget"),
    ("Safety", "Safety Tips"),
    ("Language", "Local Language"),
    ("Season", "Best Visiting Time"),
    ("Recommendations", "Travel Recommendations"),
]

VISITOR_CATEGORIES = [
    ("Emergency", "Emergency Contacts"),
    ("Help Centre", "Tourist Help Centres"),
    ("Hospital", "Nearby Hospitals"),
    ("Police", "Police Stations"),
    ("Transport", "Public Transportation"),
    ("Parking", "Parking Facilities"),
    ("Accommodation", "Accommodation"),
    ("Restaurant", "Restaurants"),
    ("Accessibility", "Accessibility"),
    ("Guidelines", "Travel Guidelines"),
    ("Rules", "Local Rules & Regulations"),
]


class LoginForm(FlaskForm):
    email = StringField("Email or Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember me")
    submit = SubmitField("Sign In")


class RegisterForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=100)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Create Account")


class ForgotPasswordForm(FlaskForm):
    email = StringField("Registered Email", validators=[DataRequired(), Email()])
    submit = SubmitField("Send Reset Link")


class ProfileForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    phone = StringField("Phone", validators=[Optional(), Length(max=25)])
    bio = TextAreaField("Bio", validators=[Optional(), Length(max=400)])
    preferred_language = SelectField(
        "Preferred Language",
        choices=[("en", "English"), ("hi", "हिन्दी"), ("mr", "मराठी")],
    )
    submit = SubmitField("Save Profile")


class ReviewForm(FlaskForm):
    rating = SelectField(
        "Rating",
        choices=[("5", "5 - Extraordinary"), ("4", "4 - Very Good"), ("3", "3 - Good"), ("2", "2 - Fair"), ("1", "1 - Poor")],
        coerce=int,
        validators=[DataRequired()],
    )
    title = StringField("Headline", validators=[Optional(), Length(max=140)])
    comment = TextAreaField("Your Experience", validators=[DataRequired(), Length(min=10, max=1200)])
    submit = SubmitField("Submit Review")


class ContactForm(FlaskForm):
    name = StringField("Your Name", validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField("Email Address", validators=[DataRequired(), Email()])
    phone = StringField("Phone (Optional)", validators=[Optional(), Length(max=30)])
    subject = StringField("Subject", validators=[DataRequired(), Length(min=3, max=180)])
    message = TextAreaField("Message", validators=[DataRequired(), Length(min=10, max=2000)])
    submit = SubmitField("Send Enquiry")


class DestinationForm(FlaskForm):
    name = StringField("Destination Name", validators=[DataRequired(), Length(max=120)])
    region = StringField("Region", validators=[DataRequired(), Length(max=120)])
    tagline = StringField("Tagline", validators=[Optional(), Length(max=220)])
    description = TextAreaField("Description", validators=[DataRequired()])
    image_url = StringField("Image URL", validators=[Optional(), Length(max=400)])
    best_season = StringField("Best Season", validators=[Optional(), Length(max=100)])
    latitude = FloatField("Latitude", validators=[Optional()])
    longitude = FloatField("Longitude", validators=[Optional()])
    is_featured = BooleanField("Featured on Homepage")
    submit = SubmitField("Save Destination")


class AttractionForm(FlaskForm):
    name = StringField("Attraction Name", validators=[DataRequired(), Length(max=150)])
    destination_id = SelectField("Destination", coerce=int, validators=[DataRequired()])
    category = SelectField("Category", choices=ATTRACTION_CATEGORIES, validators=[DataRequired()])
    short_description = StringField("Short Summary", validators=[DataRequired(), Length(max=300)])
    description = TextAreaField("Full Description", validators=[DataRequired()])
    historical_info = TextAreaField("Historical Information", validators=[Optional()])
    address = StringField("Address / Location", validators=[DataRequired(), Length(max=300)])
    latitude = FloatField("Latitude", validators=[Optional()])
    longitude = FloatField("Longitude", validators=[Optional()])
    opening_hours = StringField("Opening Hours", validators=[Optional(), Length(max=150)])
    entry_fee = StringField("Entry Fee Text", validators=[Optional(), Length(max=120)])
    estimated_cost = FloatField("Estimated Cost (INR)", validators=[Optional(), NumberRange(min=0)])
    recommended_duration_hrs = FloatField("Duration (Hours)", validators=[Optional(), NumberRange(min=0.5, max=24)])
    best_season = StringField("Best Season", validators=[Optional(), Length(max=100)])
    image_url = StringField("Image URL", validators=[Optional(), Length(max=400)])
    model_3d_key = StringField("3D Model Key (trimbakeshwar/pandavleni/anjaneri)", validators=[Optional(), Length(max=80)])
    model_3d_url = StringField("Custom GLB/GLTF URL", validators=[Optional(), Length(max=400)])
    is_featured = BooleanField("Featured")
    is_popular = BooleanField("Popular Heritage Site")
    submit = SubmitField("Save Attraction")


class HeritageForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=160)])
    section_type = SelectField("Section", choices=HERITAGE_SECTIONS, validators=[DataRequired()])
    era = StringField("Era / Period", validators=[Optional(), Length(max=80)])
    year_label = StringField("Year Label", validators=[Optional(), Length(max=60)])
    summary = StringField("Summary", validators=[DataRequired(), Length(max=320)])
    content = TextAreaField("Content", validators=[DataRequired()])
    image_url = StringField("Image URL", validators=[Optional(), Length(max=400)])
    sort_order = IntegerField("Sort Order", validators=[Optional()], default=0)
    submit = SubmitField("Save Entry")


class CulturalEventForm(FlaskForm):
    name = StringField("Festival / Event Name", validators=[DataRequired(), Length(max=150)])
    month_season = StringField("Month / Season", validators=[DataRequired(), Length(max=100)])
    location = StringField("Location", validators=[Optional(), Length(max=150)])
    description = TextAreaField("Description", validators=[DataRequired()])
    highlights = StringField("Highlights", validators=[Optional(), Length(max=300)])
    image_url = StringField("Image URL", validators=[Optional(), Length(max=400)])
    is_major = BooleanField("Major Festival")
    submit = SubmitField("Save Festival")


class TravelGuideForm(FlaskForm):
    title = StringField("Guide Title", validators=[DataRequired(), Length(max=160)])
    category = SelectField("Category", choices=GUIDE_CATEGORIES, validators=[DataRequired()])
    destination_id = SelectField("Destination", coerce=int, validators=[Optional()])
    summary = StringField("Summary", validators=[DataRequired(), Length(max=300)])
    content = TextAreaField("Guide Content", validators=[DataRequired()])
    how_to_reach = TextAreaField("How to Reach", validators=[Optional()])
    estimated_budget = StringField("Estimated Budget", validators=[Optional(), Length(max=120)])
    best_time = StringField("Best Time to Visit", validators=[Optional(), Length(max=120)])
    language_tips = StringField("Language Tips", validators=[Optional(), Length(max=200)])
    safety_tips = TextAreaField("Safety Tips", validators=[Optional()])
    image_url = StringField("Image URL", validators=[Optional(), Length(max=400)])
    is_featured = BooleanField("Featured Guide")
    submit = SubmitField("Save Guide")


class GalleryForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=150)])
    caption = StringField("Caption", validators=[Optional(), Length(max=300)])
    category = StringField("Category", validators=[DataRequired(), Length(max=80)])
    media_type = SelectField("Media Type", choices=[("image", "Photograph"), ("video", "Video")])
    media_url = StringField("Media URL", validators=[DataRequired(), Length(max=450)])
    thumbnail_url = StringField("Thumbnail URL (for video)", validators=[Optional(), Length(max=450)])
    location = StringField("Location", validators=[Optional(), Length(max=120)])
    photographer = StringField("Photographer / Credit", validators=[Optional(), Length(max=100)])
    aspect_hint = SelectField("Aspect Hint", choices=[("landscape", "Landscape"), ("portrait", "Portrait"), ("tall", "Tall")])
    submit = SubmitField("Save Media")


class VisitorInfoForm(FlaskForm):
    category = SelectField("Category", choices=VISITOR_CATEGORIES, validators=[DataRequired()])
    title = StringField("Title", validators=[DataRequired(), Length(max=160)])
    description = TextAreaField("Details", validators=[DataRequired()])
    contact_number = StringField("Contact Number", validators=[Optional(), Length(max=80)])
    address = StringField("Address", validators=[Optional(), Length(max=260)])
    hours = StringField("Hours", validators=[Optional(), Length(max=100)])
    verification_status = SelectField("Verification Status", choices=[("Verified", "Verified"), ("Needs Verification", "Needs Verification")])
    last_verified = StringField("Last Verified (e.g. Dec 2026)", validators=[Optional(), Length(max=40)])
    submit = SubmitField("Save Information")
