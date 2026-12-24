import secrets
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, Favourite, Itinerary
from app.forms import LoginForm, RegisterForm, ForgotPasswordForm, ProfileForm

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    form = LoginForm()
    if form.validate_on_submit():
        ident = form.email.data.strip().lower()
        user = User.query.filter(
            db.or_(User.email == ident, User.username == ident)
        ).first()
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash("Your account is currently disabled. Please contact support.", "danger")
                return redirect(url_for("auth.login"))
            login_user(user, remember=form.remember.data)
            flash(f"Welcome back, {user.full_name}!", "success")
            next_page = request.args.get("next")
            if user.is_admin and not next_page:
                return redirect(url_for("admin.dashboard"))
            return redirect(next_page or url_for("main.index"))
        flash("Invalid email or password. Please try again.", "danger")
    return render_template("login.html", form=form)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        username = form.username.data.strip().lower()
        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "warning")
            return render_template("register.html", form=form)
        if User.query.filter_by(username=username).first():
            flash("This username is already taken. Please choose another.", "warning")
            return render_template("register.html", form=form)
        user = User(
            full_name=form.full_name.data.strip(),
            username=username,
            email=email,
            role="user",
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash("Account created successfully! Welcome to Nashik Heritage Explorer.", "success")
        return redirect(url_for("auth.profile"))
    return render_template("register.html", form=form)


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()
        if user:
            user.reset_token = secrets.token_urlsafe(24)
            db.session.commit()
        # Generic response prevents email enumeration
        flash(
            "If an account exists for that email, a password reset link has been generated (demo mode: contact admin to reset).",
            "info",
        )
        return redirect(url_for("auth.login"))
    return render_template("forgot_password.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been signed out safely.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.full_name = form.full_name.data.strip()
        current_user.phone = (form.phone.data or "").strip()
        current_user.bio = (form.bio.data or "").strip()
        current_user.preferred_language = form.preferred_language.data
        db.session.commit()
        flash("Your profile has been updated.", "success")
        return redirect(url_for("auth.profile"))

    favourites = (
        Favourite.query.filter_by(user_id=current_user.id)
        .order_by(Favourite.created_at.desc())
        .all()
    )
    itineraries = (
        Itinerary.query.filter_by(user_id=current_user.id)
        .order_by(Itinerary.created_at.desc())
        .all()
    )
    return render_template(
        "profile.html",
        form=form,
        favourites=favourites,
        itineraries=itineraries,
    )
