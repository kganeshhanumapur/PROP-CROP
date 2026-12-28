"""Downloadable PDF Diagnostic Report Generator using ReportLab."""

import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_diagnosis_pdf(diagnosis_dict: dict, farmer_dict: dict, soil_dict: dict | None, out_path: str) -> str:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    doc = SimpleDocTemplate(out_path, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "PropTitle",
        parent=styles["Title"],
        fontSize=18,
        textColor=colors.HexColor("#14532d"),
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "PropH2",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#166534"),
        spaceBefore=12,
        spaceAfter=4,
    )
    body = styles["BodyText"]
    body.fontSize = 9.5
    body.leading = 13

    elements = [
        Paragraph("PROP CROP — Smart Crop Health & Multimodal Diagnostic Report", title_style),
        Paragraph(
            f"<b>Report ID:</b> #{diagnosis_dict['id']} &nbsp;|&nbsp; "
            f"<b>Generated:</b> {(diagnosis_dict.get('created_at') or '')[:19].replace('T', ' ')}",
            body,
        ),
        Spacer(1, 10),
    ]

    farmer_table = Table(
        [
            ["Farmer Name", farmer_dict.get("full_name", "-"), "Location", farmer_dict.get("location", "-")],
            ["Crop Type", diagnosis_dict.get("crop_type", "General"), "Modalities", diagnosis_dict.get("modality_summary", "-")],
            ["Farm Size", f"{farmer_dict.get('farm_size_acres', '-')} acres", "Language", farmer_dict.get("preferred_language", "en").upper()],
        ],
        colWidths=[85, 165, 85, 165],
    )
    farmer_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#dcfce7")),
                ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#dcfce7")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#bbf7d0")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.extend([farmer_table, Spacer(1, 10)])

    conf_pct = round(float(diagnosis_dict.get("confidence", 0)) * 100, 1)
    elements.append(Paragraph("1. Primary Diagnosis & Confidence", h2_style))
    elements.append(
        Paragraph(
            f"<b>Primary Finding:</b> {diagnosis_dict.get('primary_diagnosis')} &nbsp;|&nbsp; "
            f"<b>Confidence:</b> {conf_pct}%",
            body,
        )
    )

    if diagnosis_dict.get("uncertainty_flag") or diagnosis_dict.get("conflict_flag"):
        elements.append(
            Paragraph(
                f"<b>Diagnostic Caution:</b> {diagnosis_dict.get('conflict_reason') or 'Moderate/low certainty — field verification recommended.'}",
                ParagraphStyle("Warn", parent=body, textColor=colors.HexColor("#9a3412")),
            )
        )

    possible = diagnosis_dict.get("possible_diagnoses") or []
    if possible:
        rows = [["Rank", "Possible Condition", "Category", "Confidence"]]
        for idx, p in enumerate(possible, start=1):
            rows.append([str(idx), p.get("label", "-"), str(p.get("category", "-")).title(), f"{round(p.get('confidence', 0) * 100, 1)}%"])
        t = Table(rows, colWidths=[45, 255, 100, 100])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#166534")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.extend([Spacer(1, 6), t])

    if diagnosis_dict.get("voice_transcript"):
        elements.append(Paragraph("2. Farmer Voice Symptom Transcript", h2_style))
        elements.append(Paragraph(f"({diagnosis_dict.get('voice_language', 'en').upper()}) {diagnosis_dict['voice_transcript']}", body))

    if soil_dict:
        elements.append(Paragraph("3. Parsed Soil Report Summary", h2_style))
        soil_table = Table(
            [
                ["pH", "Nitrogen (kg/ha)", "Phosphorus (kg/ha)", "Potassium (kg/ha)", "Organic Carbon (%)"],
                [
                    str(soil_dict.get("ph") or "-"),
                    str(soil_dict.get("nitrogen_kg_ha") or "-"),
                    str(soil_dict.get("phosphorus_kg_ha") or "-"),
                    str(soil_dict.get("potassium_kg_ha") or "-"),
                    str(soil_dict.get("organic_carbon_pct") or "-"),
                ],
            ],
            colWidths=[70, 105, 110, 110, 105],
        )
        soil_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ecfdf5")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#a7f3d0")),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.extend([soil_table, Paragraph(f"<b>Soil Health Status:</b> {soil_dict.get('soil_health_status')}", body)])

    elements.append(Paragraph("4. Supporting Multimodal Evidence", h2_style))
    evidence_map = diagnosis_dict.get("evidence") or {}
    for mod, items in evidence_map.items():
        elements.append(Paragraph(f"<b>{mod.upper()}:</b>", body))
        for item in items[:5]:
            elements.append(Paragraph(f"• {item}", body))

    rec = diagnosis_dict.get("expert_recommendations") or {}
    elements.append(Paragraph("5. Expert System Action Plan & Treatments", h2_style))
    for item in rec.get("action_plan", []):
        elements.append(Paragraph(f"• {item}", body))
    for item in rec.get("organic_treatment", []):
        elements.append(Paragraph(f"• <b>Organic:</b> {item}", body))
    for item in rec.get("chemical_treatment", []):
        elements.append(Paragraph(f"• <b>Chemical:</b> {item}", body))
    for item in rec.get("preventive_measures", []):
        elements.append(Paragraph(f"• <b>Preventive:</b> {item}", body))

    doc.build(elements)
    return out_path
