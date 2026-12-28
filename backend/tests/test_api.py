import io
import os
import sys
import tempfile
import cv2
import fitz
import numpy as np
import pytest

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app import create_app  # noqa: E402
from engine.expert_system import evaluate_expert_rules  # noqa: E402


@pytest.fixture()
def client():
    tmp_dir = tempfile.mkdtemp(prefix="prop_crop_test_")
    db_name = f"prop_crop_test_{os.path.basename(tmp_dir)}"
    app = create_app(
        {
            "TESTING": True,
            "USE_MONGOMOCK": True,
            "MONGO_DB_NAME": db_name,
            "IMAGE_UPLOAD_DIR": os.path.join(tmp_dir, "images"),
            "VIDEO_UPLOAD_DIR": os.path.join(tmp_dir, "videos"),
            "AUDIO_UPLOAD_DIR": os.path.join(tmp_dir, "audio"),
            "PDF_UPLOAD_DIR": os.path.join(tmp_dir, "pdfs"),
            "REPORT_EXPORT_DIR": os.path.join(tmp_dir, "exports"),
        }
    )
    with app.test_client() as test_client:
        yield test_client


def _register_and_get_headers(client, email="ramesh@farm.in"):
    resp = client.post(
        "/api/auth/register",
        json={
            "full_name": "Ramesh Gowda",
            "email": email,
            "phone": "+91 9876543210",
            "password": "securepassword1",
            "preferred_language": "kn",
            "location": "Bengaluru, Karnataka",
            "farm_size_acres": 3.5,
            "primary_crops": "Tomato, Maize",
        },
    )
    assert resp.status_code == 201, resp.get_json()
    token = resp.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


def _make_sample_leaf_bytes(mode="early_blight") -> bytes:
    """Use a real cached PlantVillage image if available, else synthesize a textured leaf test sample."""
    cache_cls = "Tomato___Early_blight" if mode == "early_blight" else "Tomato___healthy"
    cache_dir = os.path.join(os.path.expanduser("~"), ".cache", "prop_crop", "plantvillage_color", cache_cls)
    if os.path.isdir(cache_dir):
        files = [f for f in os.listdir(cache_dir) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
        if files:
            with open(os.path.join(cache_dir, files[0]), "rb") as f:
                return f.read()

    img = np.full((224, 224, 3), (60, 70, 55), dtype=np.uint8)
    cv2.ellipse(img, (112, 112), (80, 52), 15, 0, 360, (42, 145, 52), -1)
    if mode == "early_blight":
        for cx, cy in [(90, 100), (130, 115), (105, 130), (145, 95)]:
            cv2.circle(img, (cx, cy), 14, (40, 175, 195), -1)
            cv2.circle(img, (cx, cy), 10, (25, 45, 80), -1)
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    return buf.tobytes()


def _make_sample_soil_pdf_bytes() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text(
        (72, 72),
        "SOIL HEALTH CARD LAB REPORT\n"
        "Farmer: Ramesh Gowda\n"
        "Soil pH: 5.2\n"
        "Available Nitrogen (N): 165 kg/ha\n"
        "Available Phosphorus (P): 9.5 kg/ha\n"
        "Available Potassium (K): 95 kg/ha\n"
        "Organic Carbon (OC): 0.38 %\n",
    )
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def _make_sample_video_bytes() -> bytes:
    tmp = tempfile.NamedTemporaryFile(suffix=".avi", delete=False)
    tmp_path = tmp.name
    tmp.close()
    fourcc = cv2.VideoWriter_fourcc(*"MJPG")
    writer = cv2.VideoWriter(tmp_path, fourcc, 5.0, (224, 224))
    for _ in range(6):
        img = np.full((224, 224, 3), (55, 70, 50), dtype=np.uint8)
        cv2.ellipse(img, (112, 112), (76, 48), 0, 0, 360, (45, 138, 50), -1)
        cv2.circle(img, (110, 110), 16, (230, 235, 232), -1)
        writer.write(img)
    writer.release()
    with open(tmp_path, "rb") as f:
        data = f.read()
    os.remove(tmp_path)
    return data


def test_health_and_auth_flow(client):
    h = client.get("/api/health")
    assert h.status_code == 200
    assert h.get_json()["app"] == "PROP CROP"
    assert "mongo" in h.get_json()["database_backend"]

    bad = client.post("/api/auth/register", json={"full_name": "A", "email": "bad", "phone": "12", "password": "123"})
    assert bad.status_code == 400

    headers = _register_and_get_headers(client)

    dup = client.post(
        "/api/auth/register",
        json={"full_name": "Ramesh", "email": "ramesh@farm.in", "phone": "9876543210", "password": "password123"},
    )
    assert dup.status_code == 409

    login_resp = client.post("/api/auth/login", json={"email": "ramesh@farm.in", "password": "securepassword1"})
    assert login_resp.status_code == 200
    assert "token" in login_resp.get_json()

    prof = client.get("/api/auth/profile", headers=headers)
    assert prof.status_code == 200
    assert prof.get_json()["farmer"]["location"] == "Bengaluru, Karnataka"

    upd = client.put(
        "/api/auth/profile",
        headers=headers,
        json={"location": "Mysuru, Karnataka", "preferred_language": "hi", "farm_size_acres": 5.0},
    )
    assert upd.status_code == 200
    assert upd.get_json()["farmer"]["location"] == "Mysuru, Karnataka"
    assert upd.get_json()["farmer"]["preferred_language"] == "hi"


def test_file_validation_blocks_spoofed_pdf(client):
    headers = _register_and_get_headers(client, "val@farm.in")
    resp = client.post(
        "/api/diagnose/soil",
        headers=headers,
        data={"soil_pdf": (io.BytesIO(b"NOT_A_REAL_PDF"), "fake.pdf")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 400
    assert "signature" in resp.get_json()["error"].lower()


def test_pesticide_csv_safety_rules():
    viral_rec = evaluate_expert_rules("Tomato___Tomato_Yellow_Leaf_Curl_Virus", crop_type="Tomato")
    assert "RULE_R0_VIRAL_NO_CURATIVE_SPRAY" in viral_rec["triggered_rules"]
    assert "no pesticide" in viral_rec["preferred_pesticide"].lower()

    healthy_rec = evaluate_expert_rules("Tomato___healthy", crop_type="Tomato")
    assert "RULE_R0_HEALTHY_NO_PESTICIDE" in healthy_rec["triggered_rules"]

    blight_rec = evaluate_expert_rules("Tomato___Early_blight", crop_type="Tomato")
    assert "azoxystrobin" in blight_rec["preferred_pesticide"].lower()


def test_multimodal_late_fusion_and_pdf_export(client):
    headers = _register_and_get_headers(client, "multi@farm.in")
    leaf_bytes = _make_sample_leaf_bytes("early_blight")
    pdf_bytes = _make_sample_soil_pdf_bytes()

    resp = client.post(
        "/api/diagnose/multimodal",
        headers=headers,
        data={
            "crop_type": "Tomato",
            "language": "en",
            "transcript": "My tomato lower leaves have brown target spots and early blight",
            "image": (io.BytesIO(leaf_bytes), "leaf.jpg"),
            "soil_pdf": (io.BytesIO(pdf_bytes), "soil.pdf"),
        },
        content_type="multipart/form-data",
    )
    assert resp.status_code == 201, resp.get_json()
    payload = resp.get_json()
    diag = payload["diagnosis"]
    assert "image" in diag["modality_summary"]
    assert "voice" in diag["modality_summary"]
    assert "soil_pdf" in diag["modality_summary"]
    assert len(diag["possible_diagnoses"]) == 3
    assert payload["modality_outputs"]["soil_pdf"]["ph"] == 5.2
    assert payload["modality_outputs"]["soil_pdf"]["nitrogen_kg_ha"] == 165.0
    assert "RULE_R4A_ACIDIC_SOIL_CORRECTION" in diag["expert_recommendations"]["triggered_rules"]

    hist = client.get("/api/diagnose/history", headers=headers)
    assert hist.status_code == 200
    assert len(hist.get_json()["diagnoses"]) == 1

    pdf_resp = client.get(f"/api/diagnose/report/{diag['id']}/pdf", headers=headers)
    assert pdf_resp.status_code == 200
    assert pdf_resp.data.startswith(b"%PDF")


def test_video_and_multilingual_voice_conflict_handling(client):
    headers = _register_and_get_headers(client, "conflict@farm.in")
    vid_bytes = _make_sample_video_bytes()

    vid_resp = client.post(
        "/api/diagnose/video",
        headers=headers,
        data={"crop_type": "Tomato", "video": (io.BytesIO(vid_bytes), "field.avi")},
        content_type="multipart/form-data",
    )
    assert vid_resp.status_code == 201, vid_resp.get_json()
    assert len(vid_resp.get_json()["modality_outputs"]["video"]["frame_summaries"]) >= 1

    healthy_leaf = _make_sample_leaf_bytes("healthy")
    conflict_resp = client.post(
        "/api/diagnose/multimodal",
        headers=headers,
        data={
            "crop_type": "Tomato",
            "language": "kn",
            "transcript": "ಎಲೆ ತೂತು ಮತ್ತು ಕಂಬಳಿ ಹುಳು ಕಾಣುತ್ತಿದೆ",
            "image": (io.BytesIO(healthy_leaf), "healthy.jpg"),
        },
        content_type="multipart/form-data",
    )
    assert conflict_resp.status_code == 201
    c_diag = conflict_resp.get_json()["diagnosis"]
    assert c_diag["conflict_flag"] is True
    assert c_diag["conflict_reason"] is not None


def test_smart_assistance_and_farmer_hub(client):
    headers = _register_and_get_headers(client, "assist@farm.in")

    w = client.get("/api/assistant/weather?location=Mangaluru", headers=headers)
    assert w.status_code == 200
    assert w.get_json()["humidity_pct"] >= 75

    irr = client.post(
        "/api/assistant/irrigation",
        headers=headers,
        json={"crop": "Tomato", "soil_type": "Sandy", "growth_stage": "Flowering"},
    )
    assert irr.status_code == 200
    assert irr.get_json()["interval_days"] == 2

    rec = client.post(
        "/api/assistant/recommend-crop",
        headers=headers,
        json={"ph": 6.4, "nitrogen": 210, "phosphorus": 22, "potassium": 150, "season": "Kharif"},
    )
    assert rec.status_code == 200
    assert len(rec.get_json()["recommendations"]) >= 1

    chat = client.post(
        "/api/assistant/chat",
        headers=headers,
        json={"message": "पत्ते पर सफेद पाउडर दिख रहा है", "language": "hi"},
    )
    assert chat.status_code == 201
    assert "Powdery Mildew" in chat.get_json()["assistant_message"]["message"]

    for msg, lang, expected in [
        ("How to use organic neem oil and trichoderma?", "en", "Azadirachtin"),
        ("Tell me about PM-KISAN and PMFBY schemes", "en", "PM-KISAN"),
        ("What are the current APMC market prices?", "en", "APMC"),
        ("ಹವಾಮಾನ ಮತ್ತು ನೀರಾವರಿ ಸಲಹೆ", "kn", "ಹವಾಮಾನ"),
    ]:
        r = client.post("/api/assistant/chat", headers=headers, json={"message": msg, "language": lang})
        assert r.status_code == 201
        assert expected in r.get_json()["assistant_message"]["message"]

    clear_chat = client.delete("/api/assistant/chat", headers=headers)
    assert clear_chat.status_code == 200
    assert clear_chat.get_json()["deleted_count"] == 10
    assert client.get("/api/assistant/chat", headers=headers).get_json()["messages"] == []

    prices = client.get("/api/assistant/market-prices?crop=Tomato", headers=headers)
    assert prices.status_code == 200
    assert len(prices.get_json()["prices"]) >= 1

    schemes = client.get("/api/assistant/schemes", headers=headers)
    assert schemes.status_code == 200
    assert len(schemes.get_json()["schemes"]) >= 4

    pesticides = client.get("/api/assistant/pesticides?q=Tomato", headers=headers)
    assert pesticides.status_code == 200
    assert len(pesticides.get_json()["pesticides"]) >= 5
