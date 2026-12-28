# PROP CROP — AI-Powered Crop Health, Pest Detection & Multimodal Smart Farmer Assistance System

**PROP CROP** is a full-stack, responsive agricultural intelligence web application built with **React.js + Tailwind CSS**, **Python Flask**, **MongoDB**, **TensorFlow (MobileNetV2 CNN) + OpenCV**, **OpenAI Whisper** (Kannada, Hindi, English), **PyMuPDF + Tesseract OCR**, a **Rule-Based Agricultural Expert System**, and a **Late-Fusion Multimodal Engine**.

---

## Folder Structure

```text
CROP/
├── database/
│   └── mongo_init.js                    # MongoDB collections & index initialization script
├── backend/
│   ├── app.py                           # Flask entry point & API registration
│   ├── config.py                        # MongoDB URI + mongomock fallback config
│   ├── requirements.txt
│   ├── .env.example
│   ├── models/
│   │   ├── __init__.py                  # PyMongo client, index setup & mongomock fallback
│   │   └── db_models.py                 # Document serializers for farmers, soil_reports, diagnoses, chat_messages, market_prices, govt_schemes
│   ├── ml/
│   │   ├── disease_catalog.py           # 9-class agricultural knowledge base
│   │   ├── train_mobilenetv2.py         # Real TensorFlow MobileNetV2 transfer-learning pipeline
│   │   ├── vision_analyzer.py           # MobileNetV2 CNN + OpenCV lesion/pest analyzer
│   │   ├── video_analyzer.py            # OpenCV keyframe extraction + temporal aggregation
│   │   ├── voice_analyzer.py            # Whisper STT (kn, hi, en) + symptom NLP
│   │   └── soil_pdf_analyzer.py         # PyMuPDF text + OCR fallback for pH, NPK, OC
│   ├── engine/
│   │   ├── expert_system.py             # Deterministic IF-THEN agronomic rules
│   │   ├── late_fusion.py               # Late-fusion engine with conflict & uncertainty flags
│   │   └── smart_assistant.py           # Weather, irrigation, crop recommender, chatbot, prices, schemes
│   ├── routes/
│   │   ├── auth_routes.py
│   │   ├── diagnosis_routes.py
│   │   └── assistant_routes.py
│   ├── utils/
│   │   ├── auth.py                      # PBKDF2 hashing & JWT auth middleware
│   │   ├── validators.py                # Input, file size, extension & magic-byte validation
│   │   └── pdf_exporter.py              # Downloadable ReportLab diagnostic PDF reports
│   └── tests/
│       └── test_api.py                  # Automated pytest API & ML pipeline test suite
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    └── src/
        ├── App.jsx
        ├── context/AuthContext.jsx
        ├── services/api.js
        ├── components/
        │   ├── Navbar.jsx
        │   ├── ConfidenceBadge.jsx
        │   ├── DiagnosisResultView.jsx
        │   └── ProtectedRoute.jsx
        └── pages/
            ├── LoginPage.jsx
            ├── RegisterPage.jsx
            ├── DashboardPage.jsx
            ├── MultimodalStudioPage.jsx
            ├── HistoryPage.jsx
            ├── SmartAssistPage.jsx
            └── FarmerHubPage.jsx
```

---

## Setup & Installation

### 1. MongoDB Database Setup
Start your local MongoDB Server (`mongod`) on `mongodb://127.0.0.1:27017/` and optionally initialize collections/indexes:
```bash
mongosh < database/mongo_init.js
```
Copy `backend/.env.example` to `backend/.env` and set your `MONGO_URI`, `MONGO_DB_NAME`, and `JWT_SECRET_KEY`.
*(Note: The Flask app also ensures all indexes automatically at startup, and if local `mongod` is not running during development, `ALLOW_MONGOMOCK_FALLBACK=true` automatically uses an in-memory `mongomock` instance so you can test immediately.)*

### 2. Backend Setup (Python 3.11)
```bash
cd backend
uv venv --python 3.11.15 .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

*(Optional for scanned soil PDFs & non-WAV audio)*: Install **Tesseract OCR** and **FFmpeg** on your system PATH.

### 3. Train the MobileNetV2 Crop Disease & Pest Model (PlantVillage + Pesticide CSV)
The pesticide & safety guidance table is loaded from `backend/data/PROP_CROP_Pest_Disease_Dataset_Updated.csv`.
Train MobileNetV2 across all 38 PlantVillage color classes directly from `archive.zip` (or a folder via `--data-dir`):
```bash
cd backend
.\.venv\Scripts\python.exe ml/train_mobilenetv2.py --zip-path "C:\Users\priya\Downloads\archive.zip" --max-per-class 180 --epochs 6
```
Pass `--max-per-class 0` to train on all 54,305 images. This saves the trained model to `backend/ml/models/crop_mobilenetv2.keras` and `backend/ml/models/class_indices.json`.

### 4. Run Backend Server
```bash
cd backend
.\.venv\Scripts\python.exe app.py
```
Backend runs at `http://127.0.0.1:5000`.

### 5. Frontend Setup & Run (React + Tailwind CSS)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

---

## Running Tests
```bash
cd backend
.\.venv\Scripts\pytest.exe -v tests/test_api.py
```
