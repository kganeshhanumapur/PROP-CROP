from flask import current_app
from pymongo import ASCENDING, DESCENDING, MongoClient


def init_mongo(app) -> str:
    """Connect to MongoDB (or mongomock fallback if enabled), ensure indexes, and attach to app."""
    use_mock = bool(app.config.get("USE_MONGOMOCK", False))
    mongo_uri = app.config.get("MONGO_URI", "mongodb://127.0.0.1:27017/")
    db_name = app.config.get("MONGO_DB_NAME", "prop_crop")
    allow_fallback = bool(app.config.get("ALLOW_MONGOMOCK_FALLBACK", True))

    client = None
    backend_name = "mongodb"

    if not use_mock:
        try:
            candidate = MongoClient(mongo_uri, serverSelectionTimeoutMS=1200)
            candidate.admin.command("ping")
            client = candidate
        except Exception as exc:
            if not allow_fallback:
                raise RuntimeError(f"MongoDB at {mongo_uri} is unreachable: {exc}") from exc
            use_mock = True

    if use_mock:
        import mongomock

        client = mongomock.MongoClient()
        backend_name = "mongomock_fallback"

    mongo_db = client[db_name]
    _ensure_indexes(mongo_db)
    app.extensions["mongo_client"] = client
    app.extensions["mongo_db"] = mongo_db
    app.config["ACTIVE_DB_BACKEND"] = backend_name
    return backend_name


def _ensure_indexes(mongo_db) -> None:
    mongo_db.farmers.create_index([("email", ASCENDING)], unique=True)
    mongo_db.soil_reports.create_index([("farmer_id", ASCENDING), ("created_at", DESCENDING)])
    mongo_db.diagnoses.create_index([("farmer_id", ASCENDING), ("created_at", DESCENDING)])
    mongo_db.chat_messages.create_index([("farmer_id", ASCENDING), ("created_at", ASCENDING)])
    mongo_db.market_prices.create_index([("crop_name", ASCENDING)])
    mongo_db.govt_schemes.create_index([("category", ASCENDING)])


def get_db():
    return current_app.extensions["mongo_db"]
