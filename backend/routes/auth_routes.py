from flask import Blueprint, g, jsonify, request
from pymongo import DESCENDING
from pymongo.errors import DuplicateKeyError

from models import get_db
from models.db_models import serialize_diagnosis, serialize_farmer, utcnow_iso
from utils.auth import create_access_token, hash_password, token_required, verify_password
from utils.validators import validate_registration_payload

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    errors = validate_registration_payload(data)
    if errors:
        return jsonify({"error": " ".join(errors), "errors": errors}), 400

    email = data["email"].strip().lower()
    mongo_db = get_db()
    if mongo_db.farmers.find_one({"email": email}):
        return jsonify({"error": "An account with this email already exists."}), 409

    try:
        farm_size = float(data.get("farm_size_acres", 2.5))
    except (TypeError, ValueError):
        return jsonify({"error": "Farm size must be a valid number."}), 400

    now = utcnow_iso()
    farmer_doc = {
        "full_name": data["full_name"].strip(),
        "email": email,
        "phone": data["phone"].strip(),
        "password_hash": hash_password(data["password"]),
        "preferred_language": data.get("preferred_language", "en"),
        "location": (data.get("location") or "Bengaluru, Karnataka").strip(),
        "farm_size_acres": max(0.1, farm_size),
        "primary_crops": (data.get("primary_crops") or "Tomato, Rice, Maize").strip(),
        "created_at": now,
        "updated_at": now,
    }
    try:
        res = mongo_db.farmers.insert_one(farmer_doc)
        farmer_doc["_id"] = res.inserted_id
    except DuplicateKeyError:
        return jsonify({"error": "An account with this email already exists."}), 409

    token = create_access_token(farmer_doc)
    return jsonify({"token": token, "farmer": serialize_farmer(farmer_doc)}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    farmer = get_db().farmers.find_one({"email": email})
    if not farmer or not verify_password(farmer["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    token = create_access_token(farmer)
    return jsonify({"token": token, "farmer": serialize_farmer(farmer)}), 200


@auth_bp.route("/profile", methods=["GET"])
@token_required
def get_profile():
    farmer = g.current_farmer
    farmer_id = farmer["_id"]
    mongo_db = get_db()

    diag_count = mongo_db.diagnoses.count_documents({"farmer_id": farmer_id})
    soil_count = mongo_db.soil_reports.count_documents({"farmer_id": farmer_id})
    uncertain_count = mongo_db.diagnoses.count_documents({"farmer_id": farmer_id, "uncertainty_flag": True})
    recent_cursor = mongo_db.diagnoses.find({"farmer_id": farmer_id}).sort("created_at", DESCENDING).limit(5)

    return jsonify(
        {
            "farmer": serialize_farmer(farmer),
            "stats": {
                "total_diagnoses": diag_count,
                "total_soil_reports": soil_count,
                "uncertain_count": uncertain_count,
            },
            "recent_diagnoses": [serialize_diagnosis(d) for d in recent_cursor],
        }
    ), 200


@auth_bp.route("/profile", methods=["PUT"])
@token_required
def update_profile():
    farmer = g.current_farmer
    data = request.get_json(silent=True) or {}
    updates = {}

    if "full_name" in data and len(str(data["full_name"]).strip()) >= 2:
        updates["full_name"] = str(data["full_name"]).strip()
    if "phone" in data and str(data["phone"]).strip():
        updates["phone"] = str(data["phone"]).strip()
    if data.get("preferred_language") in {"en", "kn", "hi"}:
        updates["preferred_language"] = data["preferred_language"]
    if "location" in data and str(data["location"]).strip():
        updates["location"] = str(data["location"]).strip()
    if "primary_crops" in data and str(data["primary_crops"]).strip():
        updates["primary_crops"] = str(data["primary_crops"]).strip()
    if "farm_size_acres" in data:
        try:
            updates["farm_size_acres"] = max(0.1, float(data["farm_size_acres"]))
        except (TypeError, ValueError):
            return jsonify({"error": "Farm size must be numeric."}), 400

    if updates:
        updates["updated_at"] = utcnow_iso()
        get_db().farmers.update_one({"_id": farmer["_id"]}, {"$set": updates})
        farmer = get_db().farmers.find_one({"_id": farmer["_id"]})

    return jsonify({"farmer": serialize_farmer(farmer)}), 200
