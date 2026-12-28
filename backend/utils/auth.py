from datetime import datetime, timezone
from functools import wraps
import jwt
from flask import current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from models import get_db
from models.db_models import parse_object_id


def hash_password(password: str) -> str:
    return generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)


def verify_password(password_hash: str, password: str) -> bool:
    return check_password_hash(password_hash, password)


def create_access_token(farmer_doc: dict) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(farmer_doc["_id"]),
        "email": farmer_doc["email"],
        "name": farmer_doc["full_name"],
        "iat": now,
        "exp": now + current_app.config["JWT_EXPIRES_DELTA"],
    }
    return jwt.encode(payload, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, current_app.config["JWT_SECRET_KEY"], algorithms=["HS256"])


def token_required(fn):
    """Protect API endpoints with Bearer JWT authentication backed by MongoDB."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        token = None
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1].strip()
        elif request.args.get("token"):
            token = request.args.get("token", "").strip()

        if not token:
            return jsonify({"error": "Authentication token is required."}), 401

        try:
            payload = decode_access_token(token)
            farmer_oid = parse_object_id(payload.get("sub"))
            if not farmer_oid:
                return jsonify({"error": "Invalid farmer identifier."}), 401

            farmer = get_db().farmers.find_one({"_id": farmer_oid})
            if not farmer:
                return jsonify({"error": "Farmer account not found."}), 401
            g.current_farmer = farmer
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Session expired. Please log in again."}), 401
        except (jwt.InvalidTokenError, ValueError):
            return jsonify({"error": "Invalid authentication token."}), 401

        return fn(*args, **kwargs)

    return wrapper
