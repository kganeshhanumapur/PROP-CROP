import os
import sys

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from flask import Flask, jsonify  # noqa: E402
from flask_cors import CORS  # noqa: E402

from config import Config  # noqa: E402
from engine.smart_assistant import get_seed_govt_schemes, get_seed_market_prices  # noqa: E402
from models import get_db, init_mongo  # noqa: E402
from routes.assistant_routes import assistant_bp  # noqa: E402
from routes.auth_routes import auth_bp  # noqa: E402
from routes.diagnosis_routes import diagnosis_bp  # noqa: E402


def _seed_reference_tables():
    mongo_db = get_db()
    if mongo_db.market_prices.count_documents({}) == 0:
        mongo_db.market_prices.insert_many(get_seed_market_prices())
    if mongo_db.govt_schemes.count_documents({}) == 0:
        mongo_db.govt_schemes.insert_many(get_seed_govt_schemes())


def create_app(config_overrides: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_overrides:
        app.config.update(config_overrides)

    for folder in (
        app.config["IMAGE_UPLOAD_DIR"],
        app.config["VIDEO_UPLOAD_DIR"],
        app.config["AUDIO_UPLOAD_DIR"],
        app.config["PDF_UPLOAD_DIR"],
        app.config["REPORT_EXPORT_DIR"],
        app.config["MODEL_DIR"],
    ):
        os.makedirs(folder, exist_ok=True)

    CORS(app, resources={r"/api/*": {"origins": "*"}})
    init_mongo(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(diagnosis_bp)
    app.register_blueprint(assistant_bp)

    @app.route("/api/health", methods=["GET"])
    def health():
        model_exists = os.path.exists(app.config["MOBILENET_MODEL_PATH"])
        return jsonify(
            {
                "status": "ok",
                "app": "PROP CROP",
                "database_backend": app.config.get("ACTIVE_DB_BACKEND", "mongodb"),
                "database_name": app.config.get("MONGO_DB_NAME", "prop_crop"),
                "mobilenet_model_ready": model_exists,
            }
        ), 200

    @app.errorhandler(413)
    def file_too_large(_err):
        return jsonify({"error": "Uploaded file exceeds maximum allowed server size."}), 413

    with app.app_context():
        _seed_reference_tables()

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="0.0.0.0", port=5000, debug=True)
