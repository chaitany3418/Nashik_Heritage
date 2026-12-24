import os
from flask import Flask, render_template, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate
from config import config_by_name

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
migrate = Migrate()

login_manager.login_view = "auth.login"
login_manager.login_message = "Please sign in to access this feature."
login_manager.login_message_category = "info"


def create_app(config_name: str = "default") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name["default"]))

    try:
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    except OSError:
        pass

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)

    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.attractions import attractions_bp
    from app.routes.heritage import heritage_bp
    from app.routes.itinerary import itinerary_bp
    from app.routes.api import api_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(attractions_bp)
    app.register_blueprint(heritage_bp)
    app.register_blueprint(itinerary_bp)
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    # Simple multi-language UI dictionary (EN / HI / MR)
    TRANSLATIONS = {
        "en": {
            "nav_home": "Home",
            "nav_destinations": "Destinations",
            "nav_heritage": "Heritage",
            "nav_3d": "3D Explorer",
            "nav_guides": "Travel Guides",
            "nav_gallery": "Gallery",
            "nav_itinerary": "Itinerary",
            "nav_visitor": "Visitor Info",
            "hero_title": "Discover the Beauty of Our Heritage",
            "hero_sub": "Journey through Nashik's sacred riverbanks, ancient rock-cut caves, Sahyadri forts, and storied vineyards.",
            "explore_btn": "Explore Destinations",
            "plan_btn": "Plan Your Journey",
        },
        "hi": {
            "nav_home": "होम",
            "nav_destinations": "आकर्षण",
            "nav_heritage": "विरासत",
            "nav_3d": "3D दर्शक",
            "nav_guides": "यात्रा गाइड",
            "nav_gallery": "गैलरी",
            "nav_itinerary": "यात्रा योजना",
            "nav_visitor": "पर्यटक जानकारी",
            "hero_title": "हमारी विरासत की सुंदरता की खोज करें",
            "hero_sub": "नासिक के पवित्र गोदावरी तट, प्राचीन गुफाओं, सह्याद्रि किलों और ऐतिहासिक धरोहरों की यात्रा करें।",
            "explore_btn": "स्थल देखें",
            "plan_btn": "यात्रा की योजना बनाएं",
        },
        "mr": {
            "nav_home": "मुख्यपृष्ठ",
            "nav_destinations": "पर्यटन स्थळे",
            "nav_heritage": "वारसा",
            "nav_3d": "3D दर्शन",
            "nav_guides": "प्रवास मार्गदर्शक",
            "nav_gallery": "छायाचित्रे",
            "nav_itinerary": "प्रवास नियोजन",
            "nav_visitor": "प्रवासी माहिती",
            "hero_title": "आपल्या वारशाचे सौंदर्य अनुभवा",
            "hero_sub": "नाशिकचे पवित्र गोदावरी घाट, प्राचीन लेणी, सह्याद्रीतील किल्ले आणि सांस्कृतिक वैभवाचा प्रवास करा.",
            "explore_btn": "स्थळे पहा",
            "plan_btn": "प्रवासाचे नियोजन करा",
        },
    }

    @app.context_processor
    def inject_globals():
        lang = session.get("lang", "en")
        if lang not in TRANSLATIONS:
            lang = "en"
        return {
            "current_lang": lang,
            "t": TRANSLATIONS[lang],
            "languages": app.config["LANGUAGES"],
        }

    # Security headers
    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # Lazy DB initialization so module import never fails on serverless platforms
    import threading
    _init_lock = threading.Lock()
    app._db_ready = False
    app._db_error = None

    @app.before_request
    def ensure_db_ready():
        from flask import request
        if request.path == "/api/health" or app._db_ready:
            return
        with _init_lock:
            if app._db_ready:
                return
            try:
                from app.models import Attraction
                from app.seed_data import seed_database
                db.create_all()
                if Attraction.query.count() == 0:
                    seed_database()
                app._db_ready = True
                app._db_error = None
            except Exception:
                db.session.rollback()
                from app.models import Attraction
                if Attraction.query.count() > 0:
                    app._db_ready = True
                    app._db_error = None
                else:
                    import traceback
                    app._db_error = traceback.format_exc()
                    print("DB_INIT_ERROR:", app._db_error, flush=True)

    return app
