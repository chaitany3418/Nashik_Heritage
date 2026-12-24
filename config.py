import os
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


IS_VERCEL = bool(os.environ.get("VERCEL") or os.environ.get("VERCEL_ENV"))


def _resolve_db_uri() -> str:
    env_uri = os.environ.get("DATABASE_URL", "").strip()
    if IS_VERCEL:
        if not env_uri or (env_uri.startswith("sqlite:") and not env_uri.startswith("sqlite:////tmp/")):
            return "sqlite:////tmp/nashik_heritage.db"
        return env_uri
    return env_uri or f"sqlite:///{os.path.join(BASE_DIR, 'nashik_heritage.db')}"


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "nashik-heritage-luxury-secret-key-2026-change-in-prod")
    SQLALCHEMY_DATABASE_URI = _resolve_db_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # Uploads
    UPLOAD_FOLDER = "/tmp/uploads" if IS_VERCEL else os.path.join(BASE_DIR, "app", "static", "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
    ALLOWED_MODEL_EXTENSIONS = {"glb", "gltf"}

    # Sessions & Security
    REMEMBER_COOKIE_DURATION = timedelta(days=14)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    WTF_CSRF_TIME_LIMIT = 3600

    # Pagination
    ITEMS_PER_PAGE = 9
    ADMIN_PER_PAGE = 15

    # Supported UI languages
    LANGUAGES = {
        "en": "English",
        "hi": "हिन्दी",
        "mr": "मराठी",
    }

    # Optional external API keys
    OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY", "")
    GOOGLE_MAPS_API_KEY = os.environ.get("GOOGLE_MAPS_API_KEY", "")


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    # Example MySQL URI via DATABASE_URL env var:
    # mysql+pymysql://user:password@localhost:3306/nashik_heritage


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
