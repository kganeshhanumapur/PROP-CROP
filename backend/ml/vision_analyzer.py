"""
Vision Analyzer: TensorFlow MobileNetV2 CNN + OpenCV Quantitative Leaf Pathology Engine.
Runs inference over the 38-class PlantVillage model and combines it with OpenCV
color, lesion, contour, and quality verification.
"""

import json
import os
import threading
import cv2
import numpy as np

from ml.disease_catalog import CLASS_NAMES, DISEASE_CATALOG

_MODEL_LOCK = threading.Lock()
_CACHED_MODEL = None
_CACHED_CLASSES = None
_MODEL_META = {}


def _load_mobilenet_model(model_path: str, indices_path: str):
    global _CACHED_MODEL, _CACHED_CLASSES, _MODEL_META
    with _MODEL_LOCK:
        if _CACHED_MODEL is not None:
            return _CACHED_MODEL, _CACHED_CLASSES, _MODEL_META

        if not os.path.exists(model_path) or not os.path.exists(indices_path):
            return None, CLASS_NAMES, {"loaded": False, "reason": "Trained model file not found"}

        try:
            import tensorflow as tf

            model = tf.keras.models.load_model(model_path)
            with open(indices_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            _CACHED_MODEL = model
            _CACHED_CLASSES = meta.get("classes", CLASS_NAMES)
            _MODEL_META = {**meta, "loaded": True}
            return _CACHED_MODEL, _CACHED_CLASSES, _MODEL_META
        except Exception as exc:
            return None, CLASS_NAMES, {"loaded": False, "reason": str(exc)}


def _compute_cv_class_priors(
    green_ratio: float,
    yellow_ratio: float,
    necrotic_ratio: float,
    white_ratio: float,
    small_speck_count: int,
    medium_lesion_count: int,
    edge_density: float,
) -> dict[str, float]:
    """Derive soft OpenCV pathology priors across all catalog classes from pixel measurements."""
    healthy_score = max(0.05, green_ratio * 1.4 - (yellow_ratio * 1.1 + necrotic_ratio * 1.6 + white_ratio * 0.8))
    early_blight_score = necrotic_ratio * 2.0 + yellow_ratio * 0.9 + min(0.3, medium_lesion_count * 0.04)
    late_blight_score = necrotic_ratio * 2.3 + (0.15 if medium_lesion_count >= 2 and yellow_ratio < 0.08 else 0.0)
    mildew_score = white_ratio * 2.2 + (0.12 if green_ratio > 0.15 and white_ratio > 0.08 else 0.0)
    bacterial_score = min(0.65, small_speck_count * 0.025) + necrotic_ratio * 0.85
    chlorosis_score = yellow_ratio * 2.4 - necrotic_ratio * 0.7
    viral_score = yellow_ratio * 1.4 + edge_density * 1.1
    pest_score = min(0.6, small_speck_count * 0.02) + yellow_ratio * 0.6 + edge_density * 1.2

    scores = {}
    for cls in CLASS_NAMES:
        low = cls.lower()
        cat = DISEASE_CATALOG[cls]["category"]
        if cat == "healthy":
            s = healthy_score
        elif "late_blight" in low:
            s = late_blight_score
        elif "early_blight" in low or "target_spot" in low or "black_rot" in low or "scorch" in low:
            s = early_blight_score
        elif "powdery_mildew" in low or "leaf_mold" in low:
            s = mildew_score
        elif cat == "bacterial" or "septoria" in low or "scab" in low:
            s = bacterial_score
        elif cat == "viral":
            s = viral_score
        elif cat == "pest":
            s = pest_score
        elif cat == "nutrient":
            s = chlorosis_score
        else:
            s = early_blight_score * 0.8
        scores[cls] = max(0.005, float(s))

    total = sum(scores.values()) or 1.0
    return {k: v / total for k, v in scores.items()}


def extract_opencv_leaf_features(bgr_img: np.ndarray) -> dict:
    """Compute quantitative OpenCV color, texture, contour, and quality metrics."""
    resized = cv2.resize(bgr_img, (224, 224))
    hsv = cv2.cvtColor(resized, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

    laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    mean_brightness = float(np.mean(gray))

    green_mask = cv2.inRange(hsv, np.array([32, 35, 30]), np.array([92, 255, 255]))
    yellow_mask = cv2.inRange(hsv, np.array([15, 45, 70]), np.array([31, 255, 255]))
    brown_dark_mask = cv2.inRange(hsv, np.array([0, 30, 15]), np.array([22, 235, 115]))
    white_powdery_mask = cv2.inRange(hsv, np.array([0, 0, 180]), np.array([179, 48, 255]))

    total_px = float(resized.shape[0] * resized.shape[1])
    green_ratio = float(np.count_nonzero(green_mask)) / total_px
    yellow_ratio = float(np.count_nonzero(yellow_mask)) / total_px
    necrotic_ratio = float(np.count_nonzero(brown_dark_mask)) / total_px
    white_ratio = float(np.count_nonzero(white_powdery_mask)) / total_px
    plant_tissue_ratio = min(1.0, green_ratio + yellow_ratio + necrotic_ratio * 0.7)

    small_spots_mask = cv2.bitwise_or(brown_dark_mask, white_powdery_mask)
    contours, _ = cv2.findContours(small_spots_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    small_speck_count = sum(1 for c in contours if 4 <= cv2.contourArea(c) <= 120)
    medium_lesion_count = sum(1 for c in contours if 121 <= cv2.contourArea(c) <= 1800)

    edges = cv2.Canny(gray, 70, 160)
    edge_density = float(np.count_nonzero(edges)) / total_px

    cv_probs = _compute_cv_class_priors(
        green_ratio, yellow_ratio, necrotic_ratio, white_ratio,
        small_speck_count, medium_lesion_count, edge_density
    )

    return {
        "sharpness_laplacian": round(laplacian_var, 2),
        "mean_brightness": round(mean_brightness, 2),
        "green_ratio": round(green_ratio, 4),
        "yellow_ratio": round(yellow_ratio, 4),
        "necrotic_ratio": round(necrotic_ratio, 4),
        "white_ratio": round(white_ratio, 4),
        "plant_tissue_ratio": round(plant_tissue_ratio, 4),
        "small_speck_count": int(small_speck_count),
        "medium_lesion_count": int(medium_lesion_count),
        "edge_density": round(edge_density, 4),
        "cv_probabilities": cv_probs,
    }


def analyze_crop_image(
    image_path: str,
    model_path: str = "",
    indices_path: str = "",
    crop_hint: str = "",
) -> dict:
    """Run MobileNetV2 CNN + OpenCV pathology analysis on an uploaded image."""
    bgr = cv2.imread(image_path)
    if bgr is None:
        raise ValueError("Unable to decode image file. Please upload a valid JPG or PNG crop photo.")

    features = extract_opencv_leaf_features(bgr)
    cv_probs = features["cv_probabilities"]

    quality_warnings = []
    if features["sharpness_laplacian"] < 25.0:
        quality_warnings.append("Image appears blurry (low edge sharpness); capture a clearer close-up.")
    if features["mean_brightness"] < 30.0 or features["mean_brightness"] > 240.0:
        quality_warnings.append("Image lighting is too dark or overexposed.")
    if features["plant_tissue_ratio"] < 0.08:
        quality_warnings.append("Minimal plant/foliage tissue detected in frame; ensure leaf fills the frame.")

    model, classes, model_meta = _load_mobilenet_model(model_path, indices_path)
    cnn_probs = {}
    engine_used = "OpenCV Leaf Pathology Analyzer"

    if model is not None:
        rgb = cv2.cvtColor(cv2.resize(bgr, (224, 224)), cv2.COLOR_BGR2RGB).astype(np.float32)
        batch = np.expand_dims(rgb, axis=0)
        preds = model.predict(batch, verbose=0)[0]
        for idx, cls_name in enumerate(classes):
            if idx < len(preds):
                cnn_probs[cls_name] = float(preds[idx])
        engine_used = (
            f"TensorFlow MobileNetV2 ({model_meta.get('dataset', 'PlantVillage')}, "
            f"val_acc={model_meta.get('val_accuracy', '-')}) + OpenCV"
        )
        combined = {
            cls: 0.85 * cnn_probs.get(cls, 0.0) + 0.15 * cv_probs.get(cls, 0.0)
            for cls in CLASS_NAMES
        }
    else:
        crop_lower = (crop_hint or "").lower().strip()
        if crop_lower and crop_lower not in {"general", "unknown"}:
            combined = {}
            for cls, val in cv_probs.items():
                species = DISEASE_CATALOG[cls]["crop_species"].lower()
                boost = 6.0 if (crop_lower in species or species in crop_lower) else 1.0
                combined[cls] = val * boost
        else:
            combined = dict(cv_probs)

    total = sum(combined.values()) or 1.0
    probs = {k: round(v / total, 4) for k, v in combined.items()}

    ranked = sorted(probs.items(), key=lambda x: x[1], reverse=True)
    top_class, top_conf = ranked[0]

    if features["plant_tissue_ratio"] < 0.08:
        top_conf = min(top_conf, 0.32)
    elif quality_warnings:
        top_conf = round(top_conf * 0.85, 4)

    evidence = [
        f"Vision Engine: {engine_used}",
        f"Green chlorophyll area: {features['green_ratio'] * 100:.1f}%",
        f"Yellow chlorosis area: {features['yellow_ratio'] * 100:.1f}%",
        f"Necrotic/dark lesion area: {features['necrotic_ratio'] * 100:.1f}%",
        f"White/powdery patch area: {features['white_ratio'] * 100:.1f}%",
        f"Detected spots/contours: {features['small_speck_count']} small specks, {features['medium_lesion_count']} larger lesions",
    ] + quality_warnings

    top_3 = [
        {
            "disease_key": cls,
            "label": DISEASE_CATALOG[cls]["display_name"],
            "category": DISEASE_CATALOG[cls]["category"],
            "confidence": round(score, 4),
        }
        for cls, score in ranked[:3]
    ]

    return {
        "modality": "image",
        "engine": engine_used,
        "model_loaded": bool(model is not None),
        "primary_key": top_class,
        "primary_label": DISEASE_CATALOG[top_class]["display_name"],
        "confidence": round(float(top_conf), 4),
        "uncertain": bool(top_conf < 0.40 or features["plant_tissue_ratio"] < 0.08),
        "probabilities": probs,
        "top_predictions": top_3,
        "metrics": {k: v for k, v in features.items() if k != "cv_probabilities"},
        "evidence": evidence,
        "quality_warnings": quality_warnings,
    }
