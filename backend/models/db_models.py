from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def parse_object_id(raw_id: str | ObjectId | None) -> ObjectId | None:
    if isinstance(raw_id, ObjectId):
        return raw_id
    if not raw_id:
        return None
    try:
        return ObjectId(str(raw_id))
    except (InvalidId, TypeError):
        return None


def serialize_farmer(doc: dict | None) -> dict | None:
    if not doc:
        return None
    return {
        "id": str(doc["_id"]),
        "full_name": doc.get("full_name", ""),
        "email": doc.get("email", ""),
        "phone": doc.get("phone", ""),
        "preferred_language": doc.get("preferred_language", "en"),
        "location": doc.get("location", "Bengaluru, Karnataka"),
        "farm_size_acres": float(doc.get("farm_size_acres", 2.5)),
        "primary_crops": doc.get("primary_crops", "Tomato, Rice, Maize"),
        "created_at": doc.get("created_at"),
    }


def serialize_soil_report(doc: dict | None) -> dict | None:
    if not doc:
        return None
    return {
        "id": str(doc["_id"]),
        "farmer_id": str(doc["farmer_id"]),
        "file_name": doc.get("file_name", ""),
        "extraction_method": doc.get("extraction_method", ""),
        "ph": doc.get("ph"),
        "nitrogen_kg_ha": doc.get("nitrogen_kg_ha"),
        "phosphorus_kg_ha": doc.get("phosphorus_kg_ha"),
        "potassium_kg_ha": doc.get("potassium_kg_ha"),
        "organic_carbon_pct": doc.get("organic_carbon_pct"),
        "soil_health_status": doc.get("soil_health_status", ""),
        "raw_text_excerpt": doc.get("raw_text_excerpt"),
        "parsed": doc.get("parsed", {}),
        "created_at": doc.get("created_at"),
    }


def serialize_diagnosis(doc: dict | None) -> dict | None:
    if not doc:
        return None
    return {
        "id": str(doc["_id"]),
        "farmer_id": str(doc["farmer_id"]),
        "soil_report_id": str(doc["soil_report_id"]) if doc.get("soil_report_id") else None,
        "crop_type": doc.get("crop_type", "General"),
        "modality_summary": doc.get("modality_summary", ""),
        "primary_diagnosis": doc.get("primary_diagnosis", ""),
        "confidence": round(float(doc.get("confidence", 0.0)), 4),
        "uncertainty_flag": bool(doc.get("uncertainty_flag", False)),
        "conflict_flag": bool(doc.get("conflict_flag", False)),
        "conflict_reason": doc.get("conflict_reason"),
        "possible_diagnoses": doc.get("possible_diagnoses", []),
        "evidence": doc.get("evidence", {}),
        "expert_recommendations": doc.get("expert_recommendations", {}),
        "voice_language": doc.get("voice_language"),
        "voice_transcript": doc.get("voice_transcript"),
        "created_at": doc.get("created_at"),
    }


def serialize_chat_message(doc: dict | None) -> dict | None:
    if not doc:
        return None
    return {
        "id": str(doc["_id"]),
        "role": doc.get("role", "user"),
        "language": doc.get("language", "en"),
        "message": doc.get("message", ""),
        "created_at": doc.get("created_at"),
    }


def serialize_generic_doc(doc: dict | None) -> dict | None:
    if not doc:
        return None
    out = {k: v for k, v in doc.items() if k != "_id"}
    out["id"] = str(doc["_id"])
    return out
