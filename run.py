import os
import traceback
from flask import Flask, jsonify

try:
    from app import create_app, db

    env = os.environ.get("FLASK_ENV", "development")
    app = create_app(env)
except Exception:
    _startup_error = traceback.format_exc()
    print("STARTUP_ERROR:", _startup_error, flush=True)
    app = Flask(__name__)

    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def _startup_err_view(path):
        return jsonify({"status": "startup_error", "error": _startup_error}), 500


if __name__ == "__main__":
    with app.app_context():
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
        db.create_all()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=app.config.get("DEBUG", True))
