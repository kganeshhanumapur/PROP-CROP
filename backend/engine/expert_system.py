"""Rule-Based Agricultural Expert System for PROP CROP (backed by verified Pesticide & Safety CSV)."""

from ml.disease_catalog import DISEASE_CATALOG


def evaluate_expert_rules(
    primary_key: str,
    crop_type: str = "General",
    soil_data: dict | None = None,
    weather_data: dict | None = None,
    uncertainty_flag: bool = False,
    conflict_flag: bool = False,
) -> dict:
    """Apply deterministic agronomic IF-THEN rules + verified pesticide safety table."""
    fallback = next((k for k in DISEASE_CATALOG if DISEASE_CATALOG[k]["category"] == "healthy"), "Tomato___healthy")
    catalog_entry = DISEASE_CATALOG.get(primary_key, DISEASE_CATALOG[fallback])
    triggered_rules = []
    action_plan = []

    humidity = (weather_data or {}).get("humidity_pct", 65)
    temp_c = (weather_data or {}).get("temp_c", 28)
    rain_prob = (weather_data or {}).get("rain_probability_pct", 20)

    ph = (soil_data or {}).get("ph")
    nitrogen = (soil_data or {}).get("nitrogen_kg_ha")
    phosphorus = (soil_data or {}).get("phosphorus_kg_ha")
    potassium = (soil_data or {}).get("potassium_kg_ha")
    oc = (soil_data or {}).get("organic_carbon_pct")

    # Rule R0-Safety: Viral, Healthy, or non-curable disease guardrails from CSV
    if catalog_entry["category"] == "healthy":
        triggered_rules.append("RULE_R0_HEALTHY_NO_PESTICIDE")
        action_plan.append("Healthy foliage detected: no pesticide spray is recommended. Continue routine scouting.")
    elif catalog_entry["category"] == "viral":
        triggered_rules.append("RULE_R0_VIRAL_NO_CURATIVE_SPRAY")
        action_plan.append(
            "Viral infection detected: no chemical pesticide cures plant viruses. Remove infected plants, disinfect tools, and manage insect vectors via IPM."
        )

    # Rule R1: Uncertainty or conflict safety check
    if uncertainty_flag or conflict_flag:
        triggered_rules.append("RULE_R1_DIAGNOSTIC_CAUTION")
        action_plan.append(
            "Diagnostic uncertainty or conflicting evidence detected: inspect 5-10 random plants in a W-pattern across the field and confirm local product label before spraying."
        )

    # Rule R2: Fungal spread risk under high humidity / rain
    if catalog_entry["category"] == "fungal" and (humidity >= 75 or rain_prob >= 50):
        triggered_rules.append("RULE_R2_HIGH_HUMIDITY_FUNGAL_ALERT")
        action_plan.append(
            f"High humidity ({humidity}%) accelerates {catalog_entry['display_name']} spore spread. Avoid overhead irrigation and apply preventive protection early."
        )

    # Rule R3: Late blight critical cool-wet threshold
    if "late_blight" in (primary_key or "").lower() and temp_c <= 24 and humidity >= 80:
        triggered_rules.append("RULE_R3_LATE_BLIGHT_OUTBREAK")
        action_plan.append(
            "Cool-humid Late Blight outbreak conditions (Temp <= 24°C, RH >= 80%): isolate infected patches immediately and verify registered late-blight product."
        )

    # Rule R4: Soil pH nutrient lockup check
    if ph is not None:
        if ph < 5.5:
            triggered_rules.append("RULE_R4A_ACIDIC_SOIL_CORRECTION")
            action_plan.append(
                f"Soil pH is acidic ({ph}). Apply agricultural lime (200-400 kg/acre) to restore root nutrient uptake."
            )
        elif ph > 8.0:
            triggered_rules.append("RULE_R4B_ALKALINE_SOIL_CORRECTION")
            action_plan.append(
                f"Soil pH is alkaline ({ph}). Incorporate gypsum and green manure/FYM to unlock phosphorus and micronutrients."
            )

    # Rule R5: Nitrogen vs Pest / Chlorosis coupling
    if nitrogen is not None:
        if nitrogen < 240 and primary_key == "Nitrogen_Deficiency_Chlorosis":
            triggered_rules.append("RULE_R5A_CONFIRMED_NITROGEN_DEFICIENCY")
            action_plan.append(
                f"Low soil nitrogen ({nitrogen} kg/ha) confirms chlorosis. Apply split Urea/vermicompost top-dressing followed by light irrigation."
            )
        elif nitrogen > 480 and catalog_entry["category"] in {"pest", "fungal"}:
            triggered_rules.append("RULE_R5B_EXCESS_NITROGEN_PEST_RISK")
            action_plan.append(
                f"Excess soil nitrogen ({nitrogen} kg/ha) creates lush foliage attractive to pests/mildew. Halt urea top-dressing immediately."
            )

    # Rule R6: Low Potassium weakens disease defense
    if potassium is not None and potassium < 110 and catalog_entry["category"] in {"fungal", "bacterial"}:
        triggered_rules.append("RULE_R6_LOW_POTASSIUM_IMMUNITY")
        action_plan.append(
            f"Low soil potassium ({potassium} kg/ha) weakens plant cell walls. Supplement Muriate of Potash (MOP) or sulphate of potash."
        )

    # Rule R7: Low Organic Carbon long-term soil health
    if oc is not None and oc < 0.5:
        triggered_rules.append("RULE_R7_LOW_ORGANIC_CARBON")
        action_plan.append(
            f"Low organic carbon ({oc}%): enrich field with 2-3 tons/acre compost/FYM and biofertilizers before next sowing."
        )

    # Rule R8: Phosphorus root-zone support
    if phosphorus is not None and phosphorus < 11:
        triggered_rules.append("RULE_R8_LOW_PHOSPHORUS_ROOT_STRESS")
        action_plan.append(
            f"Low phosphorus ({phosphorus} kg/ha): apply basal SSP/DAP near root zone to strengthen root vigor."
        )

    # Rule R9: Crop-species match advisory
    species_clean = catalog_entry.get("crop_species", "General").lower()
    if crop_type and crop_type.lower() not in {"general", "unknown"} and "general" not in species_clean:
        if crop_type.lower() not in species_clean and species_clean not in crop_type.lower():
            triggered_rules.append("RULE_R9_HOST_CROP_REVIEW")
            action_plan.append(
                f"Note: Visual match is '{catalog_entry['display_name']}' ({catalog_entry['crop_species']}), while selected crop is {crop_type}; verify host crop and label before treatment."
            )

    if not triggered_rules:
        triggered_rules.append("RULE_R0_STANDARD_PROTOCOL")
        action_plan.append(f"Follow integrated crop management protocol for {catalog_entry['display_name']}.")

    return {
        "triggered_rules": triggered_rules,
        "action_plan": action_plan,
        "preferred_pesticide": catalog_entry["preferred_pesticide"],
        "pesticide_options": catalog_entry["pesticide_options"],
        "safety_notes": catalog_entry["safety_notes"],
        "reference_source": catalog_entry["reference_source"],
        "organic_treatment": catalog_entry["organic_treatment"],
        "chemical_treatment": catalog_entry["chemical_treatment"],
        "preventive_measures": catalog_entry["preventive_measures"],
        "visual_signature": catalog_entry["visual_signature"],
    }
