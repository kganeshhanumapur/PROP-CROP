"""
Agricultural Disease, Pest & Pesticide Knowledge Catalog for PROP CROP.
Integrates all 38 PlantVillage classes with verified pesticide & safety guidance
from backend/data/PROP_CROP_Pest_Disease_Dataset_Updated.csv.
"""

import csv
import os

CSV_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "data", "PROP_CROP_Pest_Disease_Dataset_Updated.csv")
)

# Exact 1-to-1 mapping from PlantVillage directory name -> (Crop_Species, Disease_Name) in CSV
PLANTVILLAGE_TO_CSV = {
    "Apple___Apple_scab": ("Apple", "Apple Scab"),
    "Apple___Black_rot": ("Apple", "Apple Black Rot"),
    "Apple___Cedar_apple_rust": ("Apple", "Cedar Apple Rust"),
    "Blueberry___healthy": ("Blueberry", "Blueberry Healthy"),
    "Cherry_(including_sour)___Powdery_mildew": ("Cherry", "Cherry Powdery Mildew"),
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": ("Corn (Maize)", "Corn Cercospora Leaf Spot"),
    "Corn_(maize)___Common_rust_": ("Corn (Maize)", "Corn Common Rust"),
    "Corn_(maize)___Northern_Leaf_Blight": ("Corn (Maize)", "Corn Northern Leaf Blight"),
    "Grape___Black_rot": ("Grape", "Grape Black Rot"),
    "Grape___Esca_(Black_Measles)": ("Grape", "Grape Esca"),
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": ("Grape", "Grape Leaf Blight"),
    "Orange___Haunglongbing_(Citrus_greening)": ("Orange", "Orange Huanglongbing"),
    "Peach___Bacterial_spot": ("Peach", "Peach Bacterial Spot"),
    "Pepper,_bell___Bacterial_spot": ("Bell Pepper", "Pepper Bacterial Spot"),
    "Potato___Early_blight": ("Potato", "Potato Early Blight"),
    "Potato___Late_blight": ("Potato", "Potato Late Blight"),
    "Raspberry___healthy": ("Raspberry", "Raspberry Healthy"),
    "Soybean___healthy": ("Soybean", "Soybean Healthy"),
    "Squash___Powdery_mildew": ("Squash", "Squash Powdery Mildew"),
    "Strawberry___Leaf_scorch": ("Strawberry", "Strawberry Leaf Scorch"),
    "Tomato___Bacterial_spot": ("Tomato", "Tomato Bacterial Spot"),
    "Tomato___Early_blight": ("Tomato", "Tomato Early Blight"),
    "Tomato___Late_blight": ("Tomato", "Tomato Late Blight"),
    "Tomato___Leaf_Mold": ("Tomato", "Tomato Leaf Mold"),
    "Tomato___Tomato_mosaic_virus": ("Tomato", "Tomato Mosaic Virus"),
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": ("Tomato", "Tomato Yellow Leaf Curl Virus"),
}

PLANTVILLAGE_CLASSES = [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Apple___Cedar_apple_rust",
    "Apple___healthy",
    "Blueberry___healthy",
    "Cherry_(including_sour)___Powdery_mildew",
    "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight",
    "Corn_(maize)___healthy",
    "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot",
    "Peach___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Raspberry___healthy",
    "Soybean___healthy",
    "Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch",
    "Strawberry___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
]

SUPPLEMENTAL_CLASSES = {
    "Tomato___Septoria_leaf_spot": {
        "Crop_Species": "Tomato",
        "Disease_Name": "Tomato Septoria Leaf Spot",
        "Pathogen_Type": "Fungal",
        "Pesticide_or_Treatment_Options": "Mancozeb; chlorothalonil; copper fungicide (verify local tomato label)",
        "Preferred_Pesticide_or_Treatment": "Mancozeb",
        "Non_Chemical_Management": "Remove infected lower leaves; mulch around base to prevent soil splash; stake plants for airflow.",
        "Dataset_Notes_and_Safety": "Confirm current local registration and pre-harvest interval on product label.",
        "Reference_Source": "University of Minnesota Extension / TNAU",
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "Crop_Species": "Tomato",
        "Disease_Name": "Tomato Two-Spotted Spider Mite",
        "Pathogen_Type": "Pest (Mite)",
        "Pesticide_or_Treatment_Options": "Horticultural oil; insecticidal soap; abamectin or spiromesifen (miticide where labelled)",
        "Preferred_Pesticide_or_Treatment": "Horticultural oil / Neem miticide",
        "Non_Chemical_Management": "Wash leaf undersides with water spray; conserve predatory mites; reduce dust and drought stress.",
        "Dataset_Notes_and_Safety": "Do not apply broad-spectrum pyrethroids as they flare spider mite outbreaks; check local miticide label.",
        "Reference_Source": "UC IPM Tomato Spider Mites",
    },
    "Tomato___Target_Spot": {
        "Crop_Species": "Tomato",
        "Disease_Name": "Tomato Target Spot",
        "Pathogen_Type": "Fungal",
        "Pesticide_or_Treatment_Options": "Azoxystrobin; chlorothalonil; mancozeb (verify tomato label)",
        "Preferred_Pesticide_or_Treatment": "Azoxystrobin",
        "Non_Chemical_Management": "Improve canopy airflow; avoid prolonged leaf wetness; remove lower infected foliage and rotate crops.",
        "Dataset_Notes_and_Safety": "Confirm target spot label and rotate fungicide FRAC groups.",
        "Reference_Source": "UF/IFAS & TNAU",
    },
    "Nitrogen_Deficiency_Chlorosis": {
        "Crop_Species": "General",
        "Disease_Name": "Nitrogen Deficiency / Nutrient Chlorosis",
        "Pathogen_Type": "Nutrient Deficiency",
        "Pesticide_or_Treatment_Options": "NONE — Do not apply pesticides for nutrient deficiency; apply split Nitrogen / Urea or compost",
        "Preferred_Pesticide_or_Treatment": "No pesticide treatment recommended (Nutrient Management)",
        "Non_Chemical_Management": "Top-dress with vermicompost/FYM, green manure, or split Urea/foliar 1% NPK after checking soil pH.",
        "Dataset_Notes_and_Safety": "Nutrient chlorosis is non-infectious; avoid unnecessary fungicide sprays.",
        "Reference_Source": "ICAR / Soil Health Card Advisory",
    },
}


def load_pesticide_dataset_rows() -> list[dict]:
    if not os.path.exists(CSV_PATH):
        return []
    with open(CSV_PATH, "r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def _normalize_category(pathogen_type: str) -> str:
    low = (pathogen_type or "").lower()
    if "healthy" in low:
        return "healthy"
    if "fungal" in low or "oomycete" in low:
        return "fungal"
    if "bacterial" in low:
        return "bacterial"
    if "viral" in low:
        return "viral"
    if "mite" in low or "pest" in low:
        return "pest"
    if "nutrient" in low:
        return "nutrient"
    return "fungal"


def _keywords_for_entry(cls_key: str, crop: str, disease_name: str, category: str) -> dict:
    en = [disease_name.lower()]
    hi = []
    kn = []
    low = cls_key.lower()

    if category == "healthy":
        en.extend(["healthy", "green", "normal", "good leaf", "no spots"])
        hi.extend(["स्वस्थ", "हरा", "अच्छा", "कोई रोग नहीं"])
        kn.extend(["ಆರೋಗ್ಯಕರ", "ಹಸಿರು", "ಚೆನ್ನಾಗಿದೆ", "ರೋಗವಿಲ್ಲ"])
    if "early_blight" in low or "target_spot" in low or "scorch" in low or "black_rot" in low:
        en.extend(["brown spot", "dark rings", "target spot", "early blight", "dry spots", "alternaria"])
        hi.extend(["भूरे धब्बे", "अगेती झुलसा", "झुलसा", "पीले घेरे"])
        kn.extend(["ಕಂದು ಕಲೆ", "ಬೆಂಕಿ ರೋಗ", "ಹಳದಿ ಅಂಚು", "ಮಚ್ಚೆ"])
    if "late_blight" in low:
        en.extend(["water soaked", "black patches", "late blight", "rotting", "wet spots"])
        hi.extend(["पछेती झुलसा", "काले धब्बे", "सड़न", "गीले धब्बे"])
        kn.extend(["ಕಪ್ಪು ಕಲೆ", "ಕೊಳೆಯುವಿಕೆ", "ಒದ್ದೆ ಮಚ್ಚೆ", "ತಡವಾದ ಬ್ಲೈಟ್"])
    if "powdery_mildew" in low or "leaf_mold" in low:
        en.extend(["white powder", "powdery mildew", "white coating", "mildew", "mold"])
        hi.extend(["सफेद पाउडर", "चूर्णिल आसिता", "सफेद परत", "फफूंदी"])
        kn.extend(["ಬಿಳಿ ಪುಡಿ", "ಬೂದಿ ರೋಗ", "ಬಿಳಿ ಪದರ", "ಶಿಲೀಂಧ್ರ"])
    if "bacterial" in low or "septoria" in low or "scab" in low:
        en.extend(["small black spots", "bacterial spot", "specks", "scab", "leaf spot"])
        hi.extend(["काले छोटे धब्बे", "जीवाणु धब्बा", "धब्बा"])
        kn.extend(["ಸಣ್ಣ ಕಪ್ಪು ಚುಕ್ಕೆ", "ಬ್ಯಾಕ್ಟೀರಿಯಾ ಮಚ್ಚೆ", "ಚುಕ್ಕೆ"])
    if "rust" in low:
        en.extend(["rust", "orange pustules", "reddish spots", "brown pustules"])
        hi.extend(["रतुआ", "गेरुई", "नारंगी धब्बे"])
        kn.extend(["ತುಕ್ಕು ರೋಗ", "ಕಿತ್ತಳೆ ಚುಕ್ಕೆ"])
    if "virus" in low or "curl" in low or "mosaic" in low or "haunglongbing" in low:
        en.extend(["curling leaves", "mosaic", "yellow curl", "virus", "mottled", "whitefly"])
        hi.extend(["पत्ते मुड़", "मोज़ेक", "वायरस", "पीला मरोड़"])
        kn.extend(["ಎಲೆ ಮುದುಡುವಿಕೆ", "ಹಳದಿ ಎಲೆ", "ವೈರಸ್", "ಬಿಳಿ ನೊಣ"])
    if "spider_mites" in low:
        en.extend(["spider mite", "tiny mites", "webbing", "stippling", "bronzing", "pest", "caterpillar", "holes"])
        hi.extend(["मकड़ी", "माइट", "जाला", "छोटे कीड़े", "कीड़ा"])
        kn.extend(["ಜೇಡರ ನುಸಿ", "ಸಣ್ಣ ಹುಳು", "ಬಲೆ", "ಎಲೆ ತೂತು", "ಕಂಬಳಿ ಹುಳು"])
    if "nutrient" in low or "nitrogen" in low:
        en.extend(["yellowing", "pale leaves", "yellow leaves", "stunted", "nitrogen", "chlorosis"])
        hi.extend(["पीलापन", "पीले पत्ते", "नाइट्रोजन की कमी", "कमजोर पौधा"])
        kn.extend(["ಹಳದಿ ಎಲೆ", "ಸಾರಜನಕ ಕೊರತೆ", "ಬೆಳವಣಿಗೆ ಕುಂಠಿತ"])

    return {"en": sorted(set(en)), "hi": sorted(set(hi)), "kn": sorted(set(kn))}


def _build_catalog() -> dict:
    csv_rows = load_pesticide_dataset_rows()
    csv_lookup = {(r["Crop_Species"].strip(), r["Disease_Name"].strip()): r for r in csv_rows}
    catalog = {}

    for cls_key in PLANTVILLAGE_CLASSES + ["Nitrogen_Deficiency_Chlorosis"]:
        if cls_key in PLANTVILLAGE_TO_CSV:
            row = csv_lookup.get(PLANTVILLAGE_TO_CSV[cls_key], {})
        elif cls_key in SUPPLEMENTAL_CLASSES:
            row = SUPPLEMENTAL_CLASSES[cls_key]
        elif cls_key.endswith("___healthy"):
            crop_part = cls_key.split("___")[0].replace("_", " ").replace(",", "").strip()
            row = {
                "Crop_Species": crop_part,
                "Disease_Name": f"{crop_part} Healthy",
                "Pathogen_Type": "Healthy / no disease",
                "Pesticide_or_Treatment_Options": "NONE",
                "Preferred_Pesticide_or_Treatment": "No pesticide treatment recommended",
                "Non_Chemical_Management": "No pesticide recommendation. Maintain monitoring and good cultural practices.",
                "Dataset_Notes_and_Safety": "Healthy class: return 'No disease detected' and do not recommend pesticide.",
                "Reference_Source": "PROP CROP Safety Rule (aligned with PlantVillage Healthy)",
            }
        else:
            row = {}

        crop_species = row.get("Crop_Species") or cls_key.split("___")[0].replace("_", " ")
        disease_name = row.get("Disease_Name") or cls_key.replace("___", " — ").replace("_", " ")
        pathogen_type = row.get("Pathogen_Type", "Fungal")
        category = _normalize_category(pathogen_type)

        pesticide_opts = row.get("Pesticide_or_Treatment_Options", "Consult local agronomist")
        preferred_pest = row.get("Preferred_Pesticide_or_Treatment", "Seek local agronomist guidance")
        non_chem = row.get("Non_Chemical_Management", "Remove infected debris and maintain canopy airflow.")
        safety_notes = row.get("Dataset_Notes_and_Safety", "Confirm local product registration and label dosage.")
        ref_source = row.get("Reference_Source", "Agricultural Extension Reference")

        non_chem_list = [s.strip() for s in non_chem.split(";") if s.strip()]
        if not non_chem_list:
            non_chem_list = [non_chem]

        chemical_list = []
        if "none" in pesticide_opts.lower() or "no pesticide" in preferred_pest.lower() or "no curative" in preferred_pest.lower():
            chemical_list.append(f"{preferred_pest}. ({pesticide_opts})")
        else:
            chemical_list.append(f"Preferred option: {preferred_pest}")
            chemical_list.append(f"Reference options: {pesticide_opts}")
        chemical_list.append(f"Safety check: {safety_notes}")

        catalog[cls_key] = {
            "display_name": disease_name,
            "crop_species": crop_species,
            "pathogen_type": pathogen_type,
            "category": category,
            "affected_crops": [crop_species.split("(")[0].strip()],
            "visual_signature": f"{disease_name} ({pathogen_type}) on {crop_species} foliage.",
            "pesticide_options": pesticide_opts,
            "preferred_pesticide": preferred_pest,
            "non_chemical_management": non_chem,
            "safety_notes": safety_notes,
            "reference_source": ref_source,
            "keywords": _keywords_for_entry(cls_key, crop_species, disease_name, category),
            "organic_treatment": non_chem_list,
            "chemical_treatment": chemical_list,
            "preventive_measures": non_chem_list + [f"Reference: {ref_source}"],
        }

    return catalog


DISEASE_CATALOG = _build_catalog()
CLASS_NAMES = list(DISEASE_CATALOG.keys())
PESTICIDE_DATASET_ROWS = load_pesticide_dataset_rows()
