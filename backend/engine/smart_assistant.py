"""
Smart Assistance Module: Weather Advisory, Irrigation Scheduler, Crop Recommender,
Multilingual Agricultural Chatbot, and Seeded Market Prices / Govt Schemes.
"""

from datetime import date
import os
import requests

from ml.disease_catalog import DISEASE_CATALOG


def get_weather_advisory(location: str = "Bengaluru, Karnataka", api_key: str = "") -> dict:
    """Fetch live weather if OPENWEATHER_API_KEY is set, otherwise provide localized agro-weather estimate."""
    loc_clean = (location or "Bengaluru, Karnataka").strip()
    if api_key:
        try:
            resp = requests.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"q": loc_clean, "appid": api_key, "units": "metric"},
                timeout=4,
            )
            if resp.status_code == 200:
                payload = resp.json()
                temp = round(float(payload["main"]["temp"]), 1)
                humidity = int(payload["main"]["humidity"])
                wind_kmh = round(float(payload["wind"]["speed"]) * 3.6, 1)
                cond = payload["weather"][0]["description"].title()
                rain_prob = 70 if "rain" in cond.lower() or "drizzle" in cond.lower() else (40 if humidity > 78 else 15)
                return _build_weather_response(loc_clean, temp, humidity, wind_kmh, rain_prob, cond, source="OpenWeatherMap Live")
        except Exception:
            pass

    # Deterministic regional baseline by Indian agro-climatic keywords
    low = loc_clean.lower()
    if any(k in low for k in ("mangaluru", "udupi", "kochi", "mumbai", "coastal", "konkan", "chennai")):
        temp, humidity, wind, rain, cond = 29.5, 82, 14.0, 65, "Humid Coastal Partly Cloudy"
    elif any(k in low for k in ("mysuru", "bengaluru", "hassan", "pune", "nashik", "hyderabad")):
        temp, humidity, wind, rain, cond = 26.8, 66, 11.5, 25, "Mild Pleasant Breeze"
    elif any(k in low for k in ("raichur", "kalaburagi", "jaipur", "jodhpur", "ballari", "vidarbha")):
        temp, humidity, wind, rain, cond = 34.2, 42, 13.0, 10, "Warm Dry & Sunny"
    elif any(k in low for k in ("ludhiana", "amritsar", "karnal", "lucknow", "patna", "delhi")):
        temp, humidity, wind, rain, cond = 28.4, 58, 9.5, 20, "Clear Sub-Tropical Sky"
    else:
        temp, humidity, wind, rain, cond = 27.5, 64, 10.5, 25, "Moderate Agricultural Weather"

    return _build_weather_response(loc_clean, temp, humidity, wind, rain, cond, source="Regional Agro-Climatic Model")


def _build_weather_response(location, temp_c, humidity_pct, wind_kmh, rain_prob, condition, source):
    alerts = []
    if humidity_pct >= 78:
        alerts.append("High humidity alert: increased risk of Early/Late Blight and fungal spores. Avoid evening overhead irrigation.")
    if temp_c >= 34:
        alerts.append("Heat stress advisory: irrigate early morning/late evening and apply organic mulch to conserve soil moisture.")
    if wind_kmh >= 15:
        alerts.append("Moderate-high wind: postpone foliar pesticide spraying to prevent drift.")
    if not alerts:
        alerts.append("Favorable conditions for field scouting and scheduled bio-spray application.")

    return {
        "location": location,
        "temp_c": temp_c,
        "humidity_pct": humidity_pct,
        "wind_kmh": wind_kmh,
        "rain_probability_pct": rain_prob,
        "condition": condition,
        "source": source,
        "spray_window": "Safe for morning spraying" if wind_kmh < 15 and rain_prob < 45 else "Hold spraying due to rain/wind risk",
        "advisories": alerts,
    }


def compute_irrigation_plan(crop: str, soil_type: str, growth_stage: str, temp_c: float, rain_prob: float) -> dict:
    crop_water_mm = {
        "rice": 7.5,
        "sugarcane": 6.5,
        "tomato": 4.8,
        "maize": 4.5,
        "potato": 4.2,
        "cotton": 4.0,
        "chilli": 3.8,
        "pulses": 3.0,
    }
    base_mm = crop_water_mm.get((crop or "tomato").lower(), 4.2)

    stage_factor = {"seedling": 0.65, "vegetative": 1.0, "flowering": 1.25, "fruiting": 1.15, "maturity": 0.6}.get(
        (growth_stage or "vegetative").lower(), 1.0
    )
    temp_factor = 1.2 if temp_c >= 33 else (0.85 if temp_c <= 22 else 1.0)
    daily_need_mm = round(base_mm * stage_factor * temp_factor, 2)

    interval_days = {"sandy": 2, "loamy": 4, "clay": 6, "red": 3, "black": 5}.get(
        (soil_type or "loamy").lower(), 4
    )

    if rain_prob >= 60:
        recommendation = "Skip scheduled irrigation today due to high rainfall probability; ensure field drainage channels are clear."
        next_irrigation = "Re-evaluate after rainfall (2-3 days)"
    else:
        liters_per_acre = int(round(daily_need_mm * interval_days * 4046.86))
        recommendation = (
            f"Irrigate {crop.title()} every {interval_days} days with ~{round(daily_need_mm * interval_days, 1)} mm "
            f"({liters_per_acre:,} liters/acre per cycle) during early morning (6-9 AM)."
        )
        next_irrigation = f"Every {interval_days} days"

    return {
        "crop": crop.title(),
        "soil_type": soil_type.title(),
        "growth_stage": growth_stage.title(),
        "daily_evapotranspiration_mm": daily_need_mm,
        "interval_days": interval_days,
        "next_irrigation": next_irrigation,
        "recommendation": recommendation,
        "water_saving_tip": "Drip irrigation with crop-residue mulching reduces water usage by 35-45% and suppresses soil-borne blight.",
    }


def recommend_crops(ph: float, nitrogen: float, phosphorus: float, potassium: float, season: str = "Kharif") -> dict:
    candidates = [
        {"crop": "Rice (Paddy)", "ph_range": (5.5, 7.5), "n_min": 220, "season": ["Kharif", "Rabi"], "notes": "Thrives in fertile loamy/clay soils with assured irrigation."},
        {"crop": "Maize", "ph_range": (5.8, 7.5), "n_min": 200, "season": ["Kharif", "Rabi", "Zaid"], "notes": "High yield response to split Nitrogen and well-drained soil."},
        {"crop": "Tomato", "ph_range": (6.0, 7.2), "n_min": 180, "season": ["Kharif", "Rabi", "Zaid"], "notes": "Ideal in neutral loamy soil; use staking & drip irrigation."},
        {"crop": "Chilli", "ph_range": (6.0, 7.5), "n_min": 160, "season": ["Kharif", "Rabi"], "notes": "Good market returns; requires good drainage to avoid root rot."},
        {"crop": "Groundnut", "ph_range": (5.8, 7.0), "n_min": 120, "season": ["Kharif", "Zaid"], "notes": "Nitrogen-fixing legume suitable for lower-N sandy/red loams."},
        {"crop": "Chickpea / Pulses", "ph_range": (6.0, 8.0), "n_min": 110, "season": ["Rabi"], "notes": "Fixes atmospheric nitrogen and restores depleted soils."},
        {"crop": "Cotton", "ph_range": (6.0, 8.2), "n_min": 180, "season": ["Kharif"], "notes": "Well-suited for black cotton soils and slightly alkaline pH."},
        {"crop": "Finger Millet (Ragi)", "ph_range": (5.0, 7.5), "n_min": 100, "season": ["Kharif", "Rabi"], "notes": "Drought-resilient Karnataka staple tolerant of mildly acidic red soils."},
    ]

    scored = []
    for item in candidates:
        score = 50
        reasons = []
        lo, hi = item["ph_range"]
        if lo <= ph <= hi:
            score += 25
            reasons.append(f"pH {ph} fits optimal range ({lo}-{hi})")
        else:
            score -= 15
            reasons.append(f"pH {ph} is outside optimal ({lo}-{hi})")

        if nitrogen >= item["n_min"]:
            score += 12
            reasons.append("Adequate Nitrogen")
        elif item["crop"] in {"Groundnut", "Chickpea / Pulses", "Finger Millet (Ragi)"}:
            score += 10
            reasons.append("Tolerates low soil Nitrogen")

        if season in item["season"]:
            score += 13
            reasons.append(f"Matches {season} season")

        if phosphorus >= 15 and potassium >= 120:
            score += 5

        scored.append(
            {
                "crop": item["crop"],
                "suitability_score": max(10, min(99, score)),
                "reasons": reasons,
                "management_note": item["notes"],
            }
        )

    scored.sort(key=lambda x: x["suitability_score"], reverse=True)
    return {"season": season, "recommendations": scored[:4]}


def answer_farmer_chat(message: str, language: str = "en", farmer_location: str = "Karnataka") -> str:
    """Multilingual (EN/HI/KN) rule-and-knowledge-backed agricultural assistant."""
    text = (message or "").lower().strip()
    if not text:
        return "Please enter your crop, pest, soil, weather, or scheme question."

    # 1. Greetings / Help
    if any(w == text or text.startswith(w + " ") for w in ("hi", "hello", "hey", "namaste", "namaskara", "help", "ನಮಸ್ಕಾರ", "नमस्ते")):
        if language == "hi":
            return (
                "नमस्ते! मैं **PROP CROP कृषि सहायक** हूँ। आप मुझसे पूछ सकते हैं:\n"
                "• फसल रोग और कीट नियंत्रण (टमाटर, आलू, मक्का, धान, मिर्च)\n"
                "• जैविक खाद, नीम तेल और IPM उपाय\n"
                "• मिट्टी pH, NPK और उर्वरक सलाह\n"
                "• सिंचाई, मौसम, मंडी भाव और PM-KISAN / PMFBY योजनाएं"
            )
        if language == "kn":
            return (
                "ನಮಸ್ಕಾರ! ನಾನು **PROP CROP ಕೃಷಿ ಸಹಾಯಕ**. ನೀವು ನನ್ನನ್ನು ಕೇಳಬಹುದು:\n"
                "• ಬೆಳೆ ರೋಗಗಳು ಮತ್ತು ಕೀಟ ನಿಯಂತ್ರಣ (ಟೊಮೇಟೊ, ಆಲೂಗಡ್ಡೆ, ಮೆಕ್ಕೆಜೋಳ, ಭತ್ತ)\n"
                "• ಸಾವಯವ ಗೊಬ್ಬರ, ಬೇವಿನ ಎಣ್ಣೆ ಮತ್ತು IPM ಕ್ರಮಗಳು\n"
                "• ಮಣ್ಣಿನ pH, NPK ಮತ್ತು ಗೊಬ್ಬರ ಸಲಹೆ\n"
                "• ನೀರಾವರಿ, ಹವಾಮಾನ, APMC ದರಗಳು ಮತ್ತು PM-KISAN / PMFBY ಯೋಜನೆಗಳು"
            )
        return (
            "Hello! I am the **PROP CROP Smart Agricultural Assistant**. You can ask me about:\n"
            "• Crop diseases & verified pesticide safety (Tomato, Potato, Maize, Grape, Apple, Rice)\n"
            "• Pest & IPM control (aphids, whiteflies, spider mites, caterpillars)\n"
            "• Organic farming (Neem oil, Trichoderma, vermicompost, Jeevamrutha)\n"
            "• Soil pH/NPK balancing, irrigation timing, harvest storage, APMC prices, and Govt schemes"
        )

    # 2. Best-match disease/pest from PlantVillage + Pesticide CSV catalog
    best_match = None
    best_score = 0
    for _key, info in DISEASE_CATALOG.items():
        if info["category"] == "healthy":
            continue
        score = 0
        if info["display_name"].lower() in text:
            score += 6
        crop_word = info.get("crop_species", "").lower().split("(")[0].strip()
        if crop_word and crop_word in text:
            score += 3
        kws = []
        for l in ("en", "hi", "kn"):
            kws.extend(info["keywords"].get(l, []))
        hits = sum(1 for kw in set(kws) if kw.lower() in text)
        score += hits * 2
        if hits > 0 and score > best_score:
            best_score = score
            best_match = info

    if best_match and best_score >= 2:
        organic = best_match["organic_treatment"][0]
        chem = best_match["chemical_treatment"][0]
        safety = best_match.get("safety_notes", "")
        if language == "hi":
            return (
                f"संभावित समस्या: **{best_match['display_name']}** ({best_match['pathogen_type']})।\n"
                f"• लक्षण: {best_match['visual_signature']}\n"
                f"• गैर-रासायनिक प्रबंधन: {organic}\n"
                f"• उपचार विकल्प: {chem}\n"
                f"• सुरक्षा नोट: {safety}"
            )
        if language == "kn":
            return (
                f"ಸಂಭಾವ್ಯ ಸಮಸ್ಯೆ: **{best_match['display_name']}** ({best_match['pathogen_type']}).\n"
                f"• ಲಕ್ಷಣಗಳು: {best_match['visual_signature']}\n"
                f"• ರಾಸಾಯನಿಕರಹಿತ ನಿರ್ವಹಣೆ: {organic}\n"
                f"• ಚಿಕಿತ್ಸೆ: {chem}\n"
                f"• ಸುರಕ್ಷತಾ ಸೂಚನೆ: {safety}"
            )
        return (
            f"Possible condition: **{best_match['display_name']}** ({best_match['pathogen_type']}).\n"
            f"• **Non-Chemical Management:** {organic}\n"
            f"• **Pesticide/Treatment Guidance:** {chem}\n"
            f"• **Safety Note:** {safety}\n"
            f"Tip: Upload a leaf photo in **Multimodal Studio** for MobileNetV2 AI verification."
        )

    # 3. Organic & Bio-Control Practices
    if any(w in text for w in ("organic", "neem", "trichoderma", "vermicompost", "jeevamrutha", "panchagavya", "bio", "compost", "ಸಾವಯವ", "ಬೇವಿನ", "जैविक", "नीम")):
        if language == "hi":
            return (
                "**जैविक और बायो-कंट्रोल सलाह:**\n"
                "• रस चूसने वाले कीड़ों के लिए 3–5 ml/लीटर नीम तेल (Azadirachtin 1500 ppm) का छिड़काव शाम को करें।\n"
                "• मृदा जनित फफूंद के लिए Trichoderma viride (2.5 kg/एकड़ कम्पोस्ट के साथ) मिलाएं।\n"
                "• मिट्टी में जैविक कार्बन बढ़ाने के लिए केंचुआ खाद या गोबर की खाद (FYM) डालें।"
            )
        if language == "kn":
            return (
                "**ಸಾವಯವ ಮತ್ತು ಜೈವಿಕ ನಿಯಂತ್ರಣ ಸಲಹೆ:**\n"
                "• ರಸ ಹೀರುವ ಕೀಟಗಳಿಗೆ ಸಂಜೆ ವೇಳೆ 3–5 ml/ಲೀಟರ್ ಬೇವಿನ ಎಣ್ಣೆ ಸಿಂಪಡಿಸಿ.\n"
                "• ಮಣ್ಣಿನ ಶಿಲೀಂಧ್ರ ತಡೆಗೆ ಟ್ರೈಕೋಡರ್ಮಾ (2.5 kg/ಎಕರೆ ಕಾಂಪೋಸ್ಟ್ ಜೊತೆ) ಬಳಸಿ.\n"
                "• ಮಣ್ಣಿನ ಫಲವತ್ತತೆಗಾಗಿ ಎರೆಹುಳು ಗೊಬ್ಬರ, ಜೀವಾಮೃತ ಮತ್ತು ಹಸಿರೆಲೆ ಗೊಬ್ಬರ ಬಳಸಿ."
            )
        return (
            "**Organic & Bio-Control Guidance:**\n"
            "• **Sap-sucking pests:** Spray Neem oil / Azadirachtin 1500 ppm (3–5 ml/L) in late afternoon + yellow sticky traps (12–15/acre).\n"
            "• **Soil-borne fungi:** Enrich FYM/compost with *Trichoderma viride* (2.5 kg/acre) before planting.\n"
            "• **Caterpillars:** Apply *Bacillus thuringiensis* (Bt) at 2 g/L during early larval stages."
        )

    # 4. General Pest & IPM Management
    if any(w in text for w in ("pest", "insect", "aphid", "whitefly", "caterpillar", "armyworm", "thrips", "borer", "trap", "ಕೀಟ", "ಹುಳು", "ಬಿಳಿ ನೊಣ", "कीट", "कीड़ा", "सुंडी")):
        if language == "hi":
            return (
                "**एकीकृत कीट प्रबंधन (IPM):**\n"
                "• सफेद मक्खी और माहू के लिए 15 पीले चिपचिपे जाल (Yellow Sticky Traps) प्रति एकड़ लगाएं।\n"
                "• इल्ली/सुंडी की निगरानी के लिए फेरोमोन ट्रैप (5/एकड़) लगाएं।\n"
                "• बिना लेबल और सही पहचान के रासायनिक कीटनाशक का छिड़काव न करें।"
            )
        if language == "kn":
            return (
                "**ಸಮಗ್ರ ಕೀಟ ನಿರ್ವಹಣೆ (IPM):**\n"
                "• ಬಿಳಿ ನೊಣ ಮತ್ತು ಹೇನು ನಿಯಂತ್ರಣಕ್ಕೆ ಎಕರೆಗೆ 15 ಹಳದಿ ಅಂಟು ಬಲೆಗಳನ್ನು (Yellow Sticky Traps) ಅಳವಡಿಸಿ.\n"
                "• ಕಂಬಳಿ ಹುಳು ಪತ್ತೆಗೆ ಎಕರೆಗೆ 5 ಫೆರೋಮೋನ್ ಬಲೆಗಳನ್ನು ಬಳಸಿ.\n"
                "• ಬೇವಿನ ಎಣ್ಣೆ ಸಿಂಪಡಿಸಿ ಮತ್ತು ಲೇಬಲ್ ಪರಿಶೀಲಿಸಿದ ನಂತರವೇ ರಾಸಾಯನಿಕ ಸಿಂಪಡಿಸಿ."
            )
        return (
            "**Integrated Pest Management (IPM) Tips:**\n"
            "• **Monitoring:** Place Yellow Sticky Traps (12–15/acre) for whiteflies/aphids and Pheromone Traps (5/acre) for borers/armyworms.\n"
            "• **Border Crops:** Plant maize or marigold borders to attract beneficial predators like ladybird beetles.\n"
            "• **Safe Spraying:** Always inspect pest density first and confirm the crop + pest on the registered product label."
        )

    # 5. Soil, pH, NPK & Fertilizers
    if any(w in text for w in ("soil", "ph", "npk", "urea", "dap", "mop", "potash", "nitrogen", "phosphorus", "acidic", "alkaline", "fertilizer", "ಮಣ್ಣು", "ಗೊಬ್ಬರ", "मिट्टी", "खाद")):
        if language == "hi":
            return (
                "**मिट्टी और उर्वरक सलाह:**\n"
                "• अपनी PDF रिपोर्ट **Multimodal Studio** में अपलोड करें।\n"
                "• आदर्श pH 6.0–7.5 है: अम्लीय मिट्टी (pH < 5.5) में कृषि चूना और क्षारीय मिट्टी (pH > 8.0) में जिप्सम व हरी खाद डालें।\n"
                "• नाइट्रोजन (यूरिया) को 2–3 बार में दें; अधिक नाइट्रोजन से कीट प्रकोप बढ़ता है।"
            )
        if language == "kn":
            return (
                "**ಮಣ್ಣು ಮತ್ತು ಗೊಬ್ಬರ ಸಲಹೆ:**\n"
                "• ನಿಮ್ಮ PDF ಮಣ್ಣಿನ ವರದಿಯನ್ನು **Multimodal Studio** ದಲ್ಲಿ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.\n"
                "• ಸೂಕ್ತ pH 6.0–7.5 ಆಗಿದೆ: ಆಮ್ಲೀಯ ಮಣ್ಣಿಗೆ (pH < 5.5) ಸುಣ್ಣ ಮತ್ತು ಕ್ಷಾರೀಯ ಮಣ್ಣಿಗೆ (pH > 8.0) ಜಿಪ್ಸಂ/ಕಾಂಪೋಸ್ಟ್ ಸೇರಿಸಿ.\n"
                "• ಸಾರಜನಕವನ್ನು (ಯೂರಿಯಾ) ಕಂತುಗಳಲ್ಲಿ ನೀಡಿ; ಅತಿಯಾದ ಯೂರಿಯಾ ಕೀಟಗಳನ್ನು ಆಕರ್ಷಿಸುತ್ತದೆ."
            )
        return (
            "**Soil Health & NPK Balancing:**\n"
            "• Upload your lab PDF in **Multimodal Studio** or **Smart Assist** to auto-extract pH, N, P, K, and Organic Carbon.\n"
            "• Target **pH 6.0–7.5** (use agricultural lime if <5.5; gypsum + FYM if >8.0).\n"
            "• Apply Nitrogen in split doses—excess Nitrogen triggers soft foliage that attracts whiteflies and mildew."
        )

    # 6. Crop Sowing & Season Recommendations
    if any(w in text for w in ("sow", "season", "kharif", "rabi", "zaid", "recommend", "variety", "seed", "ragi", "ಬಿತ್ತನೆ", "ಬೆಳೆ", "ಫಸಲು", "बुवाई", "फसल", "बीज")):
        return (
            "**Seasonal Crop Selection Guide:**\n"
            "• **Kharif (Monsoon):** Rice (Paddy), Maize, Finger Millet (Ragi), Cotton, Groundnut, Tomato, Chilli.\n"
            "• **Rabi (Winter):** Wheat, Chickpea/Pulses, Potato, Tomato, Mustard.\n"
            "• **Seed Treatment:** Treat seeds with *Trichoderma* or hot water before sowing, and use **Smart Assist -> Crop Recommender** with your NPK values."
        )

    # 7. Harvest & Post-Harvest Storage
    if any(w in text for w in ("harvest", "storage", "store", "dry", "moisture", "shelf", "ಕೊಯ್ಲು", "ಸಂಗ್ರಹ", "कटाई", "भंडारण")):
        return (
            "**Harvest & Post-Harvest Storage Tips:**\n"
            "• Harvest during cool morning hours and pre-cool vegetables (Tomato, Chilli) in shade before crating.\n"
            "• Dry grains (Rice, Maize, Pulses) to **12–13% moisture** before bagging to prevent aflatoxin and storage weevils.\n"
            "• Observe pre-harvest intervals (PHI) after any fungicide/pesticide spray."
        )

    # 8. Government Schemes & Subsidies
    if any(w in text for w in ("scheme", "subsidy", "pm-kisan", "pmfby", "pmksy", "insurance", "loan", "kcc", "fasal", "ಯೋಜನೆ", "ಸಬ್ಸಿಡಿ", "ವಿಮೆ", "योजना", "बीमा")):
        if language == "hi":
            return (
                "**प्रमुख सरकारी किसान योजनाएं:**\n"
                "• **PM-KISAN:** ₹6,000/वर्ष प्रत्यक्ष सहायता (3 किश्तों में)।\n"
                "• **PMFBY:** कम प्रीमियम पर फसल बीमा (रोग/कीट/मौसम नुकसान कवर)।\n"
                "• **PMKSY:** ड्रिप और स्प्रिंकलर सिंचाई पर 55–90% सब्सिडी।\n"
                "• **किसान क्रेडिट कार्ड (KCC):** कम ब्याज पर कृषि ऋण। सभी लिंक **Farmer Hub** में देखें।"
            )
        if language == "kn":
            return (
                "**ಪ್ರಮುಖ ಸರ್ಕಾರಿ ರೈತ ಯೋಜನೆಗಳು:**\n"
                "• **PM-KISAN:** ವಾರ್ಷಿಕ ₹6,000 ನೇರ ಆರ್ಥಿಕ ನೆರವು.\n"
                "• **PMFBY:** ಬೆಳೆ ವಿಮೆ (ಮಳೆ, ಬರ ಮತ್ತು ರೋಗ ನಷ್ಟಕ್ಕೆ ರಕ್ಷಣೆ).\n"
                "• **PMKSY:** ಹನಿ ನೀರಾವರಿ ಮತ್ತು ತುಂತುರು ನೀರಾವರಿಗೆ 55–90% ಸಬ್ಸಿಡಿ.\n"
                "• **ರೈತ ಸಿರಿ (ಕರ್ನಾಟಕ):** ಸಿರಿಧಾನ್ಯ ಬೆಳೆಗಾರರಿಗೆ ಪ್ರೋತ್ಸಾಹಧನ."
            )
        return (
            "**Key Farmer Schemes & Subsidies:**\n"
            "• **PM-KISAN:** ₹6,000/year DBT income support.\n"
            "• **PMFBY:** Crop insurance (1.5–2% farmer premium) covering weather, pest, and disease loss.\n"
            "• **PMKSY:** 55–90% micro-irrigation (drip/sprinkler) subsidy.\n"
            "• **Soil Health Card & KCC:** Free soil testing and low-interest Kisan Credit Card loans. See **Farmer Hub -> Schemes** below."
        )

    # 9. Market Prices & e-NAM
    if any(w in text for w in ("price", "mandi", "market", "apmc", "rate", "enam", "sell", "ದರ", "ಮಾರುಕಟ್ಟೆ", "मंडी", "भाव")):
        sample_rates = ", ".join(
            f"{r['crop_name']}: ₹{r['modal_price_inr']}/{r['unit']} ({r['market_name']})"
            for r in get_seed_market_prices()[:3]
        )
        return (
            f"**APMC Market Insights:**\n"
            f"• Current reference modal rates: {sample_rates}.\n"
            f"• Check full crop filters in the **APMC Market Prices** table on this page, or register on **e-NAM** (`enam.gov.in`) for interstate online bidding."
        )

    # 10. Irrigation & Weather
    if any(w in text for w in ("water", "irrigate", "irrigation", "drip", "rain", "weather", "humidity", "spray", "ನೀರು", "ಮಳೆ", "ಹವಾಮಾನ", "सिंचाई", "मौसम", "पानी")):
        w = get_weather_advisory(farmer_location)
        if language == "hi":
            return (
                f"**{w['location']} मौसम और सिंचाई सलाह:**\n"
                f"• तापमान: {w['temp_c']}°C, नमी: {w['humidity_pct']}%, बारिश संभावना: {w['rain_probability_pct']}%।\n"
                f"• स्प्रे विंडो: {w['spray_window']}।\n"
                f"• सुबह 6–9 बजे जड़ क्षेत्र में सिंचाई करें और शाम को पत्तियों को गीला करने से बचें।"
            )
        if language == "kn":
            return (
                f"**{w['location']} ಹವಾಮಾನ ಮತ್ತು ನೀರಾವರಿ ಸಲಹೆ:**\n"
                f"• ತಾಪಮಾನ: {w['temp_c']}°C, ತೇವಾಂಶ: {w['humidity_pct']}%, ಮಳೆ ಸಾಧ್ಯತೆ: {w['rain_probability_pct']}%.\n"
                f"• ಸಿಂಪಡಣೆ ಸಮಯ: {w['spray_window']}.\n"
                f"• ಬೆಳಿಗ್ಗೆ ಬೇಗನೆ ಹನಿ/ಸಾಲು ನೀರಾವರಿ ನೀಡಿ; ಸಂಜೆ ಎಲೆಗಳ ಮೇಲೆ ನೀರು ಸಿಂಪಡಿಸಬೇಡಿ."
            )
        return (
            f"**Weather & Irrigation Outlook for {w['location']}:**\n"
            f"• Temp: {w['temp_c']}°C | Humidity: {w['humidity_pct']}% | Rain chance: {w['rain_probability_pct']}%.\n"
            f"• **Spray Window:** {w['spray_window']}.\n"
            f"• Irrigate at the root zone in early morning (6–9 AM) and use **Smart Assist -> Irrigation** for exact liter/acre schedules."
        )

    if language == "hi":
        return "मैं PROP CROP कृषि सहायक हूँ। आप फसल रोग, कीट नियंत्रण, जैविक खाद, मिट्टी (pH/NPK), सिंचाई, मंडी भाव या सरकारी योजनाओं के बारे में पूछ सकते हैं।"
    if language == "kn":
        return "ನಾನು PROP CROP ಕೃಷಿ ಸಹಾಯಕ. ಬೆಳೆ ರೋಗಗಳು, ಕೀಟ ನಿಯಂತ್ರಣ, ಸಾವಯವ ಗೊಬ್ಬರ, ಮಣ್ಣು (pH/NPK), ನೀರಾವರಿ, ಮಾರುಕಟ್ಟೆ ದರಗಳು ಅಥವಾ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳ ಬಗ್ಗೆ ಕೇಳಿ."
    return (
        "I am the **PROP CROP** Smart Assistant. Ask me about crop diseases (blight, rust, powdery mildew, leaf curl), "
        "organic/IPM pest control, soil pH/NPK, irrigation & weather, harvest storage, APMC market prices, or government schemes (PM-KISAN, PMFBY)."
    )


def get_seed_market_prices() -> list[dict]:
    today = date.today().isoformat()
    return [
        {"crop_name": "Tomato", "variety": "Hybrid Local", "market_name": "Kolar APMC", "state": "Karnataka", "min_price_inr": 1400, "max_price_inr": 2350, "modal_price_inr": 1950, "unit": "Quintal", "trend": "up", "recorded_date": today},
        {"crop_name": "Rice (Paddy)", "variety": "Sona Masoori", "market_name": "Raichur APMC", "state": "Karnataka", "min_price_inr": 2450, "max_price_inr": 2980, "modal_price_inr": 2760, "unit": "Quintal", "trend": "stable", "recorded_date": today},
        {"crop_name": "Maize", "variety": "Yellow Hybrid", "market_name": "Davangere APMC", "state": "Karnataka", "min_price_inr": 1980, "max_price_inr": 2320, "modal_price_inr": 2180, "unit": "Quintal", "trend": "up", "recorded_date": today},
        {"crop_name": "Potato", "variety": "Jyoti", "market_name": "Hassan APMC", "state": "Karnataka", "min_price_inr": 1650, "max_price_inr": 2200, "modal_price_inr": 1900, "unit": "Quintal", "trend": "stable", "recorded_date": today},
        {"crop_name": "Dry Chilli", "variety": "Byadgi", "market_name": "Byadgi APMC", "state": "Karnataka", "min_price_inr": 14500, "max_price_inr": 23800, "modal_price_inr": 18900, "unit": "Quintal", "trend": "up", "recorded_date": today},
        {"crop_name": "Cotton", "variety": "DCH-32", "market_name": "Hubballi APMC", "state": "Karnataka", "min_price_inr": 6600, "max_price_inr": 7450, "modal_price_inr": 7100, "unit": "Quintal", "trend": "down", "recorded_date": today},
        {"crop_name": "Onion", "variety": "Nasik Red", "market_name": "Lasalgaon APMC", "state": "Maharashtra", "min_price_inr": 1800, "max_price_inr": 2850, "modal_price_inr": 2400, "unit": "Quintal", "trend": "up", "recorded_date": today},
        {"crop_name": "Wheat", "variety": "Sharbati", "market_name": "Ludhiana Mandi", "state": "Punjab", "min_price_inr": 2275, "max_price_inr": 2590, "modal_price_inr": 2425, "unit": "Quintal", "trend": "stable", "recorded_date": today},
    ]


def get_seed_govt_schemes() -> list[dict]:
    return [
        {
            "scheme_name": "PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)",
            "category": "Income Support",
            "eligibility": "All landholding farmer families with cultivable land records.",
            "benefits": "Direct income support of Rs. 6,000 per year in three equal Rs. 2,000 installments via DBT.",
            "application_url": "https://pmkisan.gov.in/",
            "state_scope": "All India",
        },
        {
            "scheme_name": "PMFBY (Pradhan Mantri Fasal Bima Yojana)",
            "category": "Crop Insurance",
            "eligibility": "Loanee and non-loanee farmers cultivating notified crops in insured areas.",
            "benefits": "Low farmer premium (2% Kharif, 1.5% Rabi) covering yield loss from pests, diseases, drought, or excess rain.",
            "application_url": "https://pmfby.gov.in/",
            "state_scope": "All India",
        },
        {
            "scheme_name": "Soil Health Card Scheme",
            "category": "Soil Health",
            "eligibility": "All farmers seeking periodic soil nutrient testing.",
            "benefits": "Free/subsidized soil testing for pH, N, P, K, OC & micronutrients with crop-wise fertilizer advice.",
            "application_url": "https://soilhealth.dac.gov.in/",
            "state_scope": "All India",
        },
        {
            "scheme_name": "PMKSY - Per Drop More Crop (Micro-Irrigation)",
            "category": "Irrigation Subsidy",
            "eligibility": "Small, marginal, and general farmers adopting drip or sprinkler irrigation.",
            "benefits": "55% to 90% subsidy (varies by state/category) on drip and sprinkler irrigation installations.",
            "application_url": "https://pmksy.gov.in/",
            "state_scope": "All India",
        },
        {
            "scheme_name": "Raitha Siri & Krishi Bhagya (Karnataka)",
            "category": "State Support & Millets",
            "eligibility": "Karnataka farmers cultivating minor millets or building farm ponds/polyhouses.",
            "benefits": "Rs. 10,000/hectare incentive for millets plus subsidies for farm ponds, solar pumps, and shade nets.",
            "application_url": "https://raitamitra.karnataka.gov.in/",
            "state_scope": "Karnataka",
        },
        {
            "scheme_name": "e-NAM (National Agriculture Market)",
            "category": "Market Access",
            "eligibility": "Farmers registered at e-NAM integrated APMC mandis.",
            "benefits": "Transparent online bidding across mandis, assaying quality checks, and direct bank settlement.",
            "application_url": "https://enam.gov.in/",
            "state_scope": "All India",
        },
    ]
