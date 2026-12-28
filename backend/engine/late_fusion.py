"""
Late-Fusion Multimodal Engine for PROP CROP.
Combines independent predictions from Image (MobileNetV2+OpenCV), Video (temporal frames),
Voice (Whisper STT + NLP), and PDF Soil Report (PyMuPDF+OCR) using reliability-weighted fusion,
explicit conflict detection, and responsible uncertainty quantification.
"""

from engine.expert_system import evaluate_expert_rules
from ml.disease_catalog import CLASS_NAMES, DISEASE_CATALOG

BASE_MODALITY_WEIGHTS = {
    "image": 0.48,
    "video": 0.36,
    "voice": 0.22,
    "soil_pdf": 0.16,
}


def fuse_modalities(
    modality_results: dict,
    crop_type: str = "General",
    weather_data: dict | None = None,
) -> dict:
    active = {k: v for k, v in modality_results.items() if v is not None}
    if not active:
        raise ValueError("At least one input modality (image, video, voice, or soil PDF) is required.")

    fused_scores = {cls: 0.0 for cls in CLASS_NAMES}
    total_weight = 0.0
    all_evidence = {}

    for mod_name, res in active.items():
        base_w = BASE_MODALITY_WEIGHTS.get(mod_name, 0.2)
        mod_conf = float(res.get("confidence", 0.35))
        effective_w = base_w * (0.4 + 0.6 * mod_conf) if mod_name != "soil_pdf" else base_w
        if res.get("uncertain"):
            effective_w *= 0.65

        probs = res.get("probabilities", {})
        for cls in CLASS_NAMES:
            fused_scores[cls] += probs.get(cls, 0.0) * effective_w
        total_weight += effective_w
        all_evidence[mod_name] = res.get("evidence", [])

    if total_weight <= 0:
        total_weight = 1.0

    normalized = {cls: round(fused_scores[cls] / total_weight, 4) for cls in CLASS_NAMES}
    ranked = sorted(normalized.items(), key=lambda x: x[1], reverse=True)
    primary_key, primary_conf = ranked[0]
    second_key, second_conf = ranked[1]

    # Conflict detection across decisive modalities (baseline across 39 classes is ~0.026)
    decisive_preds = {}
    for mod_name in ("image", "video", "voice"):
        res = active.get(mod_name)
        if res and res.get("primary_key") and float(res.get("confidence", 0)) >= 0.22:
            decisive_preds[mod_name] = (res["primary_key"], float(res["confidence"]))

    conflict_flag = False
    conflict_reasons = []
    # Compare disease categories / keys across decisive modalities
    unique_keys = {v[0] for v in decisive_preds.values()}
    unique_cats = {DISEASE_CATALOG[v[0]]["category"] for v in decisive_preds.values()}
    if len(unique_keys) > 1 and (len(unique_cats) > 1 or "healthy" in unique_cats):
        conflict_flag = True
        summary_parts = [
            f"{m.capitalize()} suggests {DISEASE_CATALOG[k]['display_name']} ({c * 100:.0f}%)"
            for m, (k, c) in decisive_preds.items()
        ]
        conflict_reasons.append("Disagreement across modalities: " + "; ".join(summary_parts) + ".")

    # Biological conflict: foliage looks healthy while soil shows critically low Nitrogen
    soil_res = active.get("soil_pdf")
    if (
        DISEASE_CATALOG[primary_key]["category"] == "healthy"
        and soil_res
        and soil_res.get("nitrogen_kg_ha") is not None
        and soil_res["nitrogen_kg_ha"] < 200
    ):
        conflict_flag = True
        conflict_reasons.append(
            f"Foliage appears healthy, but soil test shows critically low Nitrogen ({soil_res['nitrogen_kg_ha']} kg/ha). Monitor early chlorosis."
        )

    margin = primary_conf - second_conf
    all_uncertain = all(bool(res.get("uncertain", False)) for res in active.values() if "uncertain" in res)
    uncertainty_flag = bool(
        primary_conf < 0.40
        or margin < 0.05
        or all_uncertain
        or (conflict_flag and primary_conf < 0.62)
    )

    if uncertainty_flag and not conflict_reasons:
        conflict_reasons.append(
            f"Low confidence separation ({primary_conf * 100:.1f}% vs {second_conf * 100:.1f}% for {DISEASE_CATALOG[second_key]['display_name']}). Consider uploading a sharper close-up leaf photo or voice description."
        )

    possible_diagnoses = [
        {
            "disease_key": cls,
            "label": DISEASE_CATALOG[cls]["display_name"],
            "category": DISEASE_CATALOG[cls]["category"],
            "confidence": round(score, 4),
            "confidence_pct": round(score * 100, 1),
        }
        for cls, score in ranked[:3]
    ]

    expert_advice = evaluate_expert_rules(
        primary_key=primary_key,
        crop_type=crop_type,
        soil_data=soil_res,
        weather_data=weather_data,
        uncertainty_flag=uncertainty_flag,
        conflict_flag=conflict_flag,
    )

    return {
        "crop_type": crop_type,
        "modalities_used": list(active.keys()),
        "modality_summary": "+".join(active.keys()),
        "primary_key": primary_key,
        "primary_diagnosis": DISEASE_CATALOG[primary_key]["display_name"],
        "confidence": round(float(primary_conf), 4),
        "confidence_pct": round(float(primary_conf) * 100, 1),
        "uncertainty_flag": uncertainty_flag,
        "conflict_flag": conflict_flag,
        "conflict_reason": " ".join(conflict_reasons) if conflict_reasons else None,
        "possible_diagnoses": possible_diagnoses,
        "evidence": all_evidence,
        "modality_details": {
            k: {
                "primary_label": v.get("primary_label") or v.get("soil_health_status"),
                "confidence": v.get("confidence"),
                "uncertain": v.get("uncertain"),
            }
            for k, v in active.items()
        },
        "expert_recommendations": expert_advice,
    }
