"""
PDF Soil Report Analyzer: PyMuPDF text extraction + Tesseract OCR fallback
for extracting pH, Nitrogen (N), Phosphorus (P), Potassium (K), and Organic Carbon (OC).
"""

import io
import re
import fitz  # PyMuPDF
from PIL import Image

from ml.disease_catalog import CLASS_NAMES, DISEASE_CATALOG


def _extract_text_from_pdf(pdf_path: str, tesseract_cmd: str = "") -> tuple[str, str, list[str]]:
    """Extract text via PyMuPDF first; fall back to page rendering + OCR if text layer is empty."""
    warnings = []
    doc = fitz.open(pdf_path)
    if doc.page_count == 0:
        raise ValueError("Uploaded PDF has zero pages.")

    text_chunks = [page.get_text("text") or "" for page in doc]
    combined_text = "\n".join(text_chunks).strip()

    if len(combined_text) >= 25:
        doc.close()
        return combined_text, "pymupdf_text", warnings

    ocr_chunks = []
    try:
        import pytesseract

        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

        for page_index in range(min(doc.page_count, 5)):
            pix = doc[page_index].get_pixmap(dpi=200)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            ocr_chunks.append(pytesseract.image_to_string(img))
        doc.close()
        ocr_text = "\n".join(ocr_chunks).strip()
        if not ocr_text:
            warnings.append("Scanned PDF yielded empty OCR text.")
        return ocr_text, "ocr_fallback", warnings
    except Exception as exc:
        doc.close()
        warnings.append(
            f"PDF appears scanned (minimal text layer) and OCR engine failed: {exc}. "
            "Ensure Tesseract OCR is installed for scanned reports."
        )
        return combined_text, "ocr_unavailable", warnings


def _find_metric(text: str, patterns: list[str], min_val: float, max_val: float) -> float | None:
    for pat in patterns:
        match = re.search(pat, text, flags=re.IGNORECASE)
        if match:
            try:
                val = float(match.group(1))
                if min_val <= val <= max_val:
                    return round(val, 2)
            except (ValueError, IndexError):
                continue
    return None


def analyze_soil_pdf(pdf_path: str, tesseract_cmd: str = "") -> dict:
    """Parse pH, N, P, K, and Organic Carbon from a soil test report PDF."""
    raw_text, method, warnings = _extract_text_from_pdf(pdf_path, tesseract_cmd=tesseract_cmd)

    ph = _find_metric(
        raw_text,
        [
            r"(?:soil\s*)?pH\s*(?:value|level)?\s*[:=\-]?\s*(\d{1,2}(?:\.\d{1,2})?)",
            r"reaction\s*\(pH\)\s*[:=\-]?\s*(\d{1,2}(?:\.\d{1,2})?)",
        ],
        2.5,
        11.0,
    )
    nitrogen = _find_metric(
        raw_text,
        [
            r"(?:available\s*)?nitrogen\s*(?:\(N\))?\s*[:=\-]?\s*(\d{1,4}(?:\.\d{1,2})?)",
            r"\bN\b\s*[:=\-]\s*(\d{1,4}(?:\.\d{1,2})?)\s*(?:kg/ha|ppm|mg/kg)?",
        ],
        0.0,
        2000.0,
    )
    phosphorus = _find_metric(
        raw_text,
        [
            r"(?:available\s*)?phosphor(?:us|ous)\s*(?:\(P(?:2O5)?\))?\s*[:=\-]?\s*(\d{1,4}(?:\.\d{1,2})?)",
            r"\bP(?:2O5)?\b\s*[:=\-]\s*(\d{1,4}(?:\.\d{1,2})?)\s*(?:kg/ha|ppm|mg/kg)?",
        ],
        0.0,
        1000.0,
    )
    potassium = _find_metric(
        raw_text,
        [
            r"(?:available\s*)?potassium\s*(?:\(K(?:2O)?\))?\s*[:=\-]?\s*(\d{1,4}(?:\.\d{1,2})?)",
            r"\bK(?:2O)?\b\s*[:=\-]\s*(\d{1,4}(?:\.\d{1,2})?)\s*(?:kg/ha|ppm|mg/kg)?",
        ],
        0.0,
        2500.0,
    )
    organic_carbon = _find_metric(
        raw_text,
        [
            r"organic\s*carbon\s*(?:\(OC\))?\s*[:=\-]?\s*(\d{1,2}(?:\.\d{1,2})?)\s*%?",
            r"\bOC\b\s*[:=\-]\s*(\d{1,2}(?:\.\d{1,2})?)\s*%?",
        ],
        0.01,
        15.0,
    )

    findings = []
    soil_issues = []

    if ph is not None:
        if ph < 5.5:
            soil_issues.append("Strongly acidic soil (pH < 5.5) reduces N/P uptake; apply agricultural lime.")
        elif ph > 8.0:
            soil_issues.append("Alkaline soil (pH > 8.0) risks micronutrient/phosphorus lockup; apply gypsum/organic matter.")
        else:
            findings.append(f"Soil pH {ph} is in optimal/near-optimal range (5.5-8.0).")
    else:
        warnings.append("Could not detect soil pH value in report.")

    if nitrogen is not None:
        if nitrogen < 240:
            soil_issues.append(f"Low Nitrogen ({nitrogen} kg/ha): high risk of leaf chlorosis and stunted growth.")
        elif nitrogen > 480:
            findings.append(f"High Nitrogen ({nitrogen} kg/ha): avoid excess urea to deter sap-sucking pests.")
        else:
            findings.append(f"Medium/adequate Nitrogen ({nitrogen} kg/ha).")

    if phosphorus is not None:
        if phosphorus < 11:
            soil_issues.append(f"Low Phosphorus ({phosphorus} kg/ha): apply DAP or rock phosphate at root zone.")
        else:
            findings.append(f"Adequate Phosphorus ({phosphorus} kg/ha).")

    if potassium is not None:
        if potassium < 110:
            soil_issues.append(f"Low Potassium ({potassium} kg/ha): lowers plant disease resistance; apply MOP/wood ash.")
        else:
            findings.append(f"Adequate Potassium ({potassium} kg/ha).")

    if organic_carbon is not None:
        if organic_carbon < 0.5:
            soil_issues.append(f"Low Organic Carbon ({organic_carbon}%): incorporate FYM, compost, or green manure.")
        else:
            findings.append(f"Healthy Organic Carbon ({organic_carbon}%).")

    extracted_count = sum(v is not None for v in (ph, nitrogen, phosphorus, potassium, organic_carbon))
    if extracted_count == 0:
        health_status = "Unparsed / Needs Manual Review"
    elif len(soil_issues) == 0:
        health_status = "Healthy & Balanced"
    elif len(soil_issues) <= 2:
        health_status = "Moderately Deficient"
    else:
        health_status = "Critical Soil Stress"

    soil_scores = {cls: 0.02 for cls in CLASS_NAMES}
    for cls in CLASS_NAMES:
        low = cls.lower()
        cat = DISEASE_CATALOG[cls]["category"]
        if nitrogen is not None and nitrogen < 240 and cls == "Nitrogen_Deficiency_Chlorosis":
            soil_scores[cls] += 0.65
        if nitrogen is not None and nitrogen > 480 and ("powdery_mildew" in low or "spider_mites" in low):
            soil_scores[cls] += 0.12
        if potassium is not None and potassium < 110 and ("early_blight" in low or "late_blight" in low):
            soil_scores[cls] += 0.10
        if extracted_count > 0 and len(soil_issues) == 0 and cat == "healthy":
            soil_scores[cls] += 0.12

    total = sum(soil_scores.values()) or 1.0
    probs = {k: round(v / total, 4) for k, v in soil_scores.items()}

    return {
        "modality": "soil_pdf",
        "extraction_method": method,
        "extracted_parameters_count": extracted_count,
        "ph": ph,
        "nitrogen_kg_ha": nitrogen,
        "phosphorus_kg_ha": phosphorus,
        "potassium_kg_ha": potassium,
        "organic_carbon_pct": organic_carbon,
        "soil_health_status": health_status,
        "findings": findings,
        "soil_issues": soil_issues,
        "warnings": warnings,
        "probabilities": probs,
        "raw_text_excerpt": raw_text[:600],
        "evidence": findings + soil_issues + warnings,
    }
