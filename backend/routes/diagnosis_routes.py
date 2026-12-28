import os
from bson import ObjectId
from flask import Blueprint, current_app, g, jsonify, request, send_file
from pymongo import DESCENDING

from engine.late_fusion import fuse_modalities
from engine.smart_assistant import get_weather_advisory
from ml.soil_pdf_analyzer import analyze_soil_pdf
from ml.video_analyzer import analyze_crop_video
from ml.vision_analyzer import analyze_crop_image
from ml.voice_analyzer import analyze_voice_symptoms
from models import get_db
from models.db_models import (
    parse_object_id,
    serialize_diagnosis,
    serialize_farmer,
    serialize_soil_report,
    utcnow_iso,
)
from utils.auth import token_required
from utils.pdf_exporter import generate_diagnosis_pdf
from utils.validators import validate_and_save_upload

diagnosis_bp = Blueprint("diagnosis", __name__, url_prefix="/api/diagnose")


def _persist_soil_report(farmer_id: ObjectId, file_name: str, soil_res: dict) -> dict:
    doc = {
        "farmer_id": farmer_id,
        "file_name": file_name,
        "extraction_method": soil_res["extraction_method"],
        "ph": soil_res["ph"],
        "nitrogen_kg_ha": soil_res["nitrogen_kg_ha"],
        "phosphorus_kg_ha": soil_res["phosphorus_kg_ha"],
        "potassium_kg_ha": soil_res["potassium_kg_ha"],
        "organic_carbon_pct": soil_res["organic_carbon_pct"],
        "soil_health_status": soil_res["soil_health_status"],
        "raw_text_excerpt": soil_res["raw_text_excerpt"],
        "parsed": soil_res,
        "created_at": utcnow_iso(),
    }
    res = get_db().soil_reports.insert_one(doc)
    doc["_id"] = res.inserted_id
    return doc


def _persist_diagnosis(
    farmer_id: ObjectId,
    fused: dict,
    soil_report_id: ObjectId | None,
    voice_res: dict | None,
    image_path: str | None,
    video_path: str | None,
) -> dict:
    doc = {
        "farmer_id": farmer_id,
        "soil_report_id": soil_report_id,
        "crop_type": fused.get("crop_type", "General"),
        "modality_summary": fused["modality_summary"],
        "primary_diagnosis": fused["primary_diagnosis"],
        "confidence": float(fused["confidence"]),
        "uncertainty_flag": bool(fused["uncertainty_flag"]),
        "conflict_flag": bool(fused["conflict_flag"]),
        "conflict_reason": fused.get("conflict_reason"),
        "possible_diagnoses": fused["possible_diagnoses"],
        "evidence": fused["evidence"],
        "expert_recommendations": fused["expert_recommendations"],
        "voice_language": voice_res.get("language") if voice_res else None,
        "voice_transcript": voice_res.get("transcript") if voice_res else None,
        "image_path": image_path,
        "video_path": video_path,
        "created_at": utcnow_iso(),
    }
    res = get_db().diagnoses.insert_one(doc)
    doc["_id"] = res.inserted_id
    return doc


@diagnosis_bp.route("/image", methods=["POST"])
@token_required
def diagnose_image():
    farmer = g.current_farmer
    crop_type = (request.form.get("crop_type") or "General").strip()
    file = request.files.get("image")

    saved_path, err = validate_and_save_upload(file, "image", current_app.config["IMAGE_UPLOAD_DIR"])
    if err:
        return jsonify({"error": err}), 400

    try:
        img_res = analyze_crop_image(
            saved_path,
            model_path=current_app.config["MOBILENET_MODEL_PATH"],
            indices_path=current_app.config["CLASS_INDICES_PATH"],
            crop_hint=crop_type,
        )
        weather = get_weather_advisory(farmer.get("location", "Bengaluru, Karnataka"), current_app.config.get("OPENWEATHER_API_KEY", ""))
        fused = fuse_modalities({"image": img_res}, crop_type=crop_type, weather_data=weather)
        diag_doc = _persist_diagnosis(farmer["_id"], fused, None, None, saved_path, None)
        return jsonify({"diagnosis": serialize_diagnosis(diag_doc), "modality_outputs": {"image": img_res}, "fused": fused}), 201
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@diagnosis_bp.route("/video", methods=["POST"])
@token_required
def diagnose_video():
    farmer = g.current_farmer
    crop_type = (request.form.get("crop_type") or "General").strip()
    file = request.files.get("video")

    saved_path, err = validate_and_save_upload(file, "video", current_app.config["VIDEO_UPLOAD_DIR"])
    if err:
        return jsonify({"error": err}), 400

    try:
        vid_res = analyze_crop_video(
            saved_path,
            model_path=current_app.config["MOBILENET_MODEL_PATH"],
            indices_path=current_app.config["CLASS_INDICES_PATH"],
        )
        weather = get_weather_advisory(farmer.get("location", "Bengaluru, Karnataka"), current_app.config.get("OPENWEATHER_API_KEY", ""))
        fused = fuse_modalities({"video": vid_res}, crop_type=crop_type, weather_data=weather)
        diag_doc = _persist_diagnosis(farmer["_id"], fused, None, None, None, saved_path)
        return jsonify({"diagnosis": serialize_diagnosis(diag_doc), "modality_outputs": {"video": vid_res}, "fused": fused}), 201
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@diagnosis_bp.route("/voice", methods=["POST"])
@token_required
def diagnose_voice():
    farmer = g.current_farmer
    language = (
        request.form.get("language")
        if not request.is_json
        else (request.json or {}).get("language")
    ) or farmer.get("preferred_language", "en")
    crop_type = (
        request.form.get("crop_type") if not request.is_json else (request.json or {}).get("crop_type")
    ) or "General"
    transcript_text = (
        request.form.get("transcript") if not request.is_json else (request.json or {}).get("transcript")
    ) or ""

    audio_path = None
    if "audio" in request.files and request.files["audio"].filename:
        audio_path, err = validate_and_save_upload(request.files["audio"], "audio", current_app.config["AUDIO_UPLOAD_DIR"])
        if err:
            return jsonify({"error": err}), 400
    elif not transcript_text.strip():
        return jsonify({"error": "Provide either an audio file or a spoken/typed symptom transcript."}), 400

    try:
        voice_res = analyze_voice_symptoms(
            transcript_text=transcript_text,
            audio_path=audio_path,
            language=language,
            whisper_model_size=current_app.config["WHISPER_MODEL_SIZE"],
            crop_hint=crop_type,
        )
        weather = get_weather_advisory(farmer.get("location", "Bengaluru, Karnataka"), current_app.config.get("OPENWEATHER_API_KEY", ""))
        fused = fuse_modalities({"voice": voice_res}, crop_type=crop_type, weather_data=weather)
        diag_doc = _persist_diagnosis(farmer["_id"], fused, None, voice_res, None, None)
        return jsonify({"diagnosis": serialize_diagnosis(diag_doc), "modality_outputs": {"voice": voice_res}, "fused": fused}), 201
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@diagnosis_bp.route("/soil", methods=["POST"])
@token_required
def diagnose_soil():
    farmer = g.current_farmer
    file = request.files.get("soil_pdf")
    saved_path, err = validate_and_save_upload(file, "pdf", current_app.config["PDF_UPLOAD_DIR"])
    if err:
        return jsonify({"error": err}), 400

    try:
        soil_res = analyze_soil_pdf(saved_path, tesseract_cmd=current_app.config.get("TESSERACT_CMD", ""))
        soil_doc = _persist_soil_report(farmer["_id"], os.path.basename(saved_path), soil_res)
        return jsonify({"soil_report": serialize_soil_report(soil_doc), "analysis": soil_res}), 201
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@diagnosis_bp.route("/multimodal", methods=["POST"])
@token_required
def diagnose_multimodal():
    """Late-fusion endpoint combining any subset of image, video, voice/transcript, and soil PDF."""
    farmer = g.current_farmer
    crop_type = (request.form.get("crop_type") or "General").strip()
    language = (request.form.get("language") or farmer.get("preferred_language", "en")).strip()
    transcript_text = (request.form.get("transcript") or "").strip()

    modality_outputs = {}
    image_path = None
    video_path = None
    soil_report_id = None

    try:
        if "image" in request.files and request.files["image"].filename:
            image_path, err = validate_and_save_upload(request.files["image"], "image", current_app.config["IMAGE_UPLOAD_DIR"])
            if err:
                return jsonify({"error": err}), 400
            modality_outputs["image"] = analyze_crop_image(
                image_path,
                model_path=current_app.config["MOBILENET_MODEL_PATH"],
                indices_path=current_app.config["CLASS_INDICES_PATH"],
                crop_hint=crop_type,
            )

        if "video" in request.files and request.files["video"].filename:
            video_path, err = validate_and_save_upload(request.files["video"], "video", current_app.config["VIDEO_UPLOAD_DIR"])
            if err:
                return jsonify({"error": err}), 400
            modality_outputs["video"] = analyze_crop_video(
                video_path,
                model_path=current_app.config["MOBILENET_MODEL_PATH"],
                indices_path=current_app.config["CLASS_INDICES_PATH"],
            )

        audio_path = None
        if "audio" in request.files and request.files["audio"].filename:
            audio_path, err = validate_and_save_upload(request.files["audio"], "audio", current_app.config["AUDIO_UPLOAD_DIR"])
            if err:
                return jsonify({"error": err}), 400

        if audio_path or transcript_text:
            modality_outputs["voice"] = analyze_voice_symptoms(
                transcript_text=transcript_text,
                audio_path=audio_path,
                language=language,
                whisper_model_size=current_app.config["WHISPER_MODEL_SIZE"],
                crop_hint=crop_type,
            )

        if "soil_pdf" in request.files and request.files["soil_pdf"].filename:
            pdf_path, err = validate_and_save_upload(request.files["soil_pdf"], "pdf", current_app.config["PDF_UPLOAD_DIR"])
            if err:
                return jsonify({"error": err}), 400
            soil_res = analyze_soil_pdf(pdf_path, tesseract_cmd=current_app.config.get("TESSERACT_CMD", ""))
            soil_doc = _persist_soil_report(farmer["_id"], os.path.basename(pdf_path), soil_res)
            soil_report_id = soil_doc["_id"]
            modality_outputs["soil_pdf"] = soil_res

        if not modality_outputs:
            return jsonify({"error": "Please provide at least one input (crop image, video, voice/symptoms, or soil PDF)."}), 400

        weather = get_weather_advisory(farmer.get("location", "Bengaluru, Karnataka"), current_app.config.get("OPENWEATHER_API_KEY", ""))
        fused = fuse_modalities(modality_outputs, crop_type=crop_type, weather_data=weather)
        diag_doc = _persist_diagnosis(
            farmer["_id"],
            fused,
            soil_report_id,
            modality_outputs.get("voice"),
            image_path,
            video_path,
        )

        return jsonify(
            {
                "diagnosis": serialize_diagnosis(diag_doc),
                "modality_outputs": modality_outputs,
                "fused": fused,
                "weather_context": weather,
            }
        ), 201
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@diagnosis_bp.route("/history", methods=["GET"])
@token_required
def get_history():
    farmer_id = g.current_farmer["_id"]
    mongo_db = get_db()
    diags = mongo_db.diagnoses.find({"farmer_id": farmer_id}).sort("created_at", DESCENDING)
    soils = mongo_db.soil_reports.find({"farmer_id": farmer_id}).sort("created_at", DESCENDING)
    return jsonify(
        {
            "diagnoses": [serialize_diagnosis(d) for d in diags],
            "soil_reports": [serialize_soil_report(s) for s in soils],
        }
    ), 200


@diagnosis_bp.route("/report/<diag_id>/pdf", methods=["GET"])
@token_required
def download_report_pdf(diag_id: str):
    farmer = g.current_farmer
    diag_oid = parse_object_id(diag_id)
    if not diag_oid:
        return jsonify({"error": "Invalid diagnosis ID."}), 400

    mongo_db = get_db()
    diag = mongo_db.diagnoses.find_one({"_id": diag_oid, "farmer_id": farmer["_id"]})
    if not diag:
        return jsonify({"error": "Diagnosis record not found."}), 404

    soil_dict = None
    if diag.get("soil_report_id"):
        sr = mongo_db.soil_reports.find_one({"_id": diag["soil_report_id"]})
        if sr:
            soil_dict = serialize_soil_report(sr)

    diag_dict = serialize_diagnosis(diag)
    out_path = os.path.join(current_app.config["REPORT_EXPORT_DIR"], f"prop_crop_report_{diag_dict['id']}.pdf")
    generate_diagnosis_pdf(diag_dict, serialize_farmer(farmer), soil_dict, out_path)
    return send_file(
        out_path,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"PROP_CROP_Diagnosis_{diag_dict['id']}.pdf",
    )
