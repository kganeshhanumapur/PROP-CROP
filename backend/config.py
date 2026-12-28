import os
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "prop-crop-dev-secret-change-me")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "prop-crop-jwt-secret-change-me")
    JWT_EXPIRES_DELTA = timedelta(hours=24)

    MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "prop_crop")
    ALLOW_MONGOMOCK_FALLBACK = os.getenv("ALLOW_MONGOMOCK_FALLBACK", "true").lower() == "true"
    USE_MONGOMOCK = False

    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH_MB", "50")) * 1024 * 1024

    UPLOAD_ROOT = os.path.join(BASE_DIR, "uploads")
    IMAGE_UPLOAD_DIR = os.path.join(UPLOAD_ROOT, "images")
    VIDEO_UPLOAD_DIR = os.path.join(UPLOAD_ROOT, "videos")
    AUDIO_UPLOAD_DIR = os.path.join(UPLOAD_ROOT, "audio")
    PDF_UPLOAD_DIR = os.path.join(UPLOAD_ROOT, "pdfs")
    REPORT_EXPORT_DIR = os.path.join(BASE_DIR, "exports")

    MODEL_DIR = os.path.join(BASE_DIR, "ml", "models")
    MOBILENET_MODEL_PATH = os.path.join(MODEL_DIR, "crop_mobilenetv2.keras")
    CLASS_INDICES_PATH = os.path.join(MODEL_DIR, "class_indices.json")

    WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "base")
    TESSERACT_CMD = os.getenv("TESSERACT_CMD", "")
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
