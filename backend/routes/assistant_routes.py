from flask import Blueprint, current_app, g, jsonify, request
from pymongo import ASCENDING

from engine.smart_assistant import (
    answer_farmer_chat,
    compute_irrigation_plan,
    get_weather_advisory,
    recommend_crops,
)
from ml.disease_catalog import PESTICIDE_DATASET_ROWS
from models import get_db
from models.db_models import serialize_chat_message, serialize_generic_doc, utcnow_iso
from utils.auth import token_required

assistant_bp = Blueprint("assistant", __name__, url_prefix="/api/assistant")


@assistant_bp.route("/weather", methods=["GET"])
@token_required
def weather():
    location = request.args.get("location") or g.current_farmer.get("location", "Bengaluru, Karnataka")
    data = get_weather_advisory(location, current_app.config.get("OPENWEATHER_API_KEY", ""))
    return jsonify(data), 200


@assistant_bp.route("/irrigation", methods=["POST"])
@token_required
def irrigation():
    data = request.get_json(silent=True) or {}
    crop = (data.get("crop") or "Tomato").strip()
    soil_type = (data.get("soil_type") or "Loamy").strip()
    growth_stage = (data.get("growth_stage") or "Vegetative").strip()
    weather_data = get_weather_advisory(
        g.current_farmer.get("location", "Bengaluru, Karnataka"),
        current_app.config.get("OPENWEATHER_API_KEY", ""),
    )
    temp_c = float(data.get("temp_c", weather_data["temp_c"]))
    rain_prob = float(data.get("rain_probability_pct", weather_data["rain_probability_pct"]))
    plan = compute_irrigation_plan(crop, soil_type, growth_stage, temp_c, rain_prob)
    return jsonify(plan), 200


@assistant_bp.route("/recommend-crop", methods=["POST"])
@token_required
def crop_recommend():
    data = request.get_json(silent=True) or {}
    try:
        ph = float(data.get("ph", 6.5))
        n = float(data.get("nitrogen", 240))
        p = float(data.get("phosphorus", 25))
        k = float(data.get("potassium", 180))
    except (TypeError, ValueError):
        return jsonify({"error": "pH and NPK values must be numeric."}), 400
    season = (data.get("season") or "Kharif").strip()
    return jsonify(recommend_crops(ph, n, p, k, season)), 200


@assistant_bp.route("/chat", methods=["GET"])
@token_required
def get_chat_history():
    msgs = (
        get_db()
        .chat_messages.find({"farmer_id": g.current_farmer["_id"]})
        .sort("created_at", ASCENDING)
        .limit(50)
    )
    return jsonify({"messages": [serialize_chat_message(m) for m in msgs]}), 200


@assistant_bp.route("/chat", methods=["POST"])
@token_required
def post_chat():
    farmer = g.current_farmer
    data = request.get_json(silent=True) or {}
    text = (data.get("message") or "").strip()
    lang = data.get("language") if data.get("language") in {"en", "kn", "hi"} else farmer.get("preferred_language", "en")
    if not text:
        return jsonify({"error": "Message cannot be empty."}), 400

    now = utcnow_iso()
    user_doc = {"farmer_id": farmer["_id"], "role": "user", "language": lang, "message": text, "created_at": now}
    reply_text = answer_farmer_chat(text, language=lang, farmer_location=farmer.get("location", "Karnataka"))
    bot_doc = {"farmer_id": farmer["_id"], "role": "assistant", "language": lang, "message": reply_text, "created_at": utcnow_iso()}

    col = get_db().chat_messages
    u_res = col.insert_one(user_doc)
    user_doc["_id"] = u_res.inserted_id
    b_res = col.insert_one(bot_doc)
    bot_doc["_id"] = b_res.inserted_id

    return jsonify({"user_message": serialize_chat_message(user_doc), "assistant_message": serialize_chat_message(bot_doc)}), 201


@assistant_bp.route("/chat", methods=["DELETE"])
@token_required
def clear_chat_history():
    res = get_db().chat_messages.delete_many({"farmer_id": g.current_farmer["_id"]})
    return jsonify({"deleted_count": res.deleted_count}), 200


@assistant_bp.route("/market-prices", methods=["GET"])
@token_required
def market_prices():
    crop_filter = (request.args.get("crop") or "").strip()
    query = {"crop_name": {"$regex": crop_filter, "$options": "i"}} if crop_filter else {}
    rows = get_db().market_prices.find(query)
    return jsonify({"prices": [serialize_generic_doc(r) for r in rows]}), 200


@assistant_bp.route("/schemes", methods=["GET"])
@token_required
def govt_schemes():
    category_filter = (request.args.get("category") or "").strip()
    query = {"category": {"$regex": category_filter, "$options": "i"}} if category_filter else {}
    rows = get_db().govt_schemes.find(query)
    return jsonify({"schemes": [serialize_generic_doc(r) for r in rows]}), 200


@assistant_bp.route("/pesticides", methods=["GET"])
@token_required
def pesticide_guide():
    query = (request.args.get("q") or "").strip().lower()
    items = [
        r
        for r in PESTICIDE_DATASET_ROWS
        if not query
        or query in r.get("Crop_Species", "").lower()
        or query in r.get("Disease_Name", "").lower()
        or query in r.get("Preferred_Pesticide_or_Treatment", "").lower()
    ]
    return jsonify({"pesticides": items}), 200
