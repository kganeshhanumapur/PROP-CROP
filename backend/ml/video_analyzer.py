"""
Video Analyzer: OpenCV frame extraction, sharpness/keyframe filtering, and temporal disease aggregation.
"""

import os
import tempfile
import cv2
import numpy as np

from ml.disease_catalog import CLASS_NAMES, DISEASE_CATALOG
from ml.vision_analyzer import analyze_crop_image


def analyze_crop_video(
    video_path: str,
    model_path: str = "",
    indices_path: str = "",
    max_keyframes: int = 8,
) -> dict:
    """Extract evenly spaced frames from a crop video and aggregate MobileNetV2+OpenCV predictions."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError("Could not open video file. Please upload a valid MP4, AVI, MOV, or WEBM clip.")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
    duration_sec = round(total_frames / fps, 2) if fps > 0 and total_frames > 0 else 0.0

    # Sample up to max_keyframes*2 candidate indices to allow skipping blurry/near-duplicate frames
    step = max(1, total_frames // (max_keyframes * 2)) if total_frames > 0 else 15
    candidates = []
    frame_idx = 0

    while len(candidates) < max_keyframes * 2:
        ret, frame = cap.read()
        if not ret:
            break
        if frame_idx % step == 0:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
            candidates.append((frame_idx, sharpness, frame))
        frame_idx += 1
    cap.release()

    if not candidates:
        raise ValueError("Video contains no readable frames.")

    # Prefer sharpest frames while preserving temporal coverage
    candidates.sort(key=lambda item: item[1], reverse=True)
    selected = sorted(candidates[:max_keyframes], key=lambda item: item[0])

    aggregated_probs = {cls: 0.0 for cls in CLASS_NAMES}
    frame_summaries = []

    with tempfile.TemporaryDirectory() as tmpdir:
        for idx, (f_no, sharpness, frame) in enumerate(selected):
            frame_file = os.path.join(tmpdir, f"frame_{idx}.jpg")
            cv2.imwrite(frame_file, frame)
            res = analyze_crop_image(frame_file, model_path=model_path, indices_path=indices_path)
            weight = max(0.25, res["confidence"])
            for cls in CLASS_NAMES:
                aggregated_probs[cls] += res["probabilities"].get(cls, 0.0) * weight
            frame_summaries.append(
                {
                    "frame_index": int(f_no),
                    "timestamp_sec": round(f_no / fps, 2) if fps > 0 else 0.0,
                    "sharpness": round(sharpness, 1),
                    "prediction": res["primary_label"],
                    "confidence": res["confidence"],
                }
            )

    total_w = sum(aggregated_probs.values()) or 1.0
    probs = {k: round(v / total_w, 4) for k, v in aggregated_probs.items()}
    ranked = sorted(probs.items(), key=lambda x: x[1], reverse=True)
    top_class, top_conf = ranked[0]

    unique_frame_preds = len({f["prediction"] for f in frame_summaries})
    consistency = round(1.0 - max(0, unique_frame_preds - 1) / max(1, len(frame_summaries)), 2)

    evidence = [
        f"Analyzed {len(frame_summaries)} sharp keyframes across {duration_sec}s video ({total_frames} total frames).",
        f"Temporal frame agreement consistency: {consistency * 100:.0f}%.",
        f"Most frequent visual finding across frames: {DISEASE_CATALOG[top_class]['display_name']}.",
    ]
    if consistency < 0.5:
        evidence.append("Frames showed mixed symptoms across different leaves; verify affected plant close-up.")

    return {
        "modality": "video",
        "primary_key": top_class,
        "primary_label": DISEASE_CATALOG[top_class]["display_name"],
        "confidence": round(float(top_conf), 4),
        "uncertain": bool(top_conf < 0.42 or consistency < 0.4),
        "probabilities": probs,
        "top_predictions": [
            {
                "disease_key": cls,
                "label": DISEASE_CATALOG[cls]["display_name"],
                "category": DISEASE_CATALOG[cls]["category"],
                "confidence": round(score, 4),
            }
            for cls, score in ranked[:3]
        ],
        "frame_summaries": frame_summaries,
        "temporal_consistency": consistency,
        "evidence": evidence,
    }
