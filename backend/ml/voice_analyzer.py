"""
Voice Analyzer: Multilingual Whisper Speech-to-Text (Kannada, Hindi, English)
+ Symptom NLP Matcher across PlantVillage & Nutrient Deficiency Classes.
"""

import os
import shutil
import threading
import wave
import numpy as np

from ml.disease_catalog import CLASS_NAMES, DISEASE_CATALOG

_WHISPER_LOCK = threading.Lock()
_WHISPER_MODEL = None

SUPPORTED_LANGUAGES = {"en": "English", "kn": "Kannada", "hi": "Hindi"}

# Category/symptom keyword patterns mapped cleanly onto PlantVillage + Nutrient classes
TRANSLITERATED_PATTERNS = [
    (["brown spot", "target spot", "alternaria", "kandu kale", "bhura dhabba", "jhulsa"], lambda k: "early_blight" in k.lower() or "target_spot" in k.lower()),
    (["black rot", "watery spot", "kappu kale", "pacheti jhulsa", "wet leaf"], lambda k: "late_blight" in k.lower()),
    (["white dust", "boodi roga", "bili pudi", "safed powder", "safed parat"], lambda k: "powdery_mildew" in k.lower() or "leaf_mold" in k.lower()),
    (["black dot", "shot hole", "sanna chukke", "kala dhabba"], lambda k: "bacterial_spot" in k.lower() or "septoria" in k.lower()),
    (["yellow leaf", "haladi ele", "peela patta", "pila patta", "sarajanaka", "pale leaf"], lambda k: "nitrogen_deficiency" in k.lower()),
    (["curling", "mosaic", "whitefly", "bili nona", "henu", "mahu"], lambda k: "virus" in k.lower() or "curl" in k.lower()),
    (["chewed", "holes", "kambali hulu", "laddi hulu", "sundi", "illi", "spider mite", "mite"], lambda k: "spider_mites" in k.lower()),
    (["healthy", "hasiru", "swasth", "hara", "no disease"], lambda k: DISEASE_CATALOG[k]["category"] == "healthy"),
]


def _load_whisper(model_size: str = "base"):
    global _WHISPER_MODEL
    with _WHISPER_LOCK:
        if _WHISPER_MODEL is not None:
            return _WHISPER_MODEL
        import whisper

        _WHISPER_MODEL = whisper.load_model(model_size)
        return _WHISPER_MODEL


def _read_wav_as_float32_16k(wav_path: str) -> np.ndarray:
    """Decode PCM WAV purely in Python/NumPy without requiring external ffmpeg binary."""
    with wave.open(wav_path, "rb") as wf:
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        framerate = wf.getframerate()
        raw = wf.readframes(wf.getnframes())

    if sampwidth == 2:
        audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sampwidth == 4:
        audio = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    elif sampwidth == 1:
        audio = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
    else:
        raise ValueError(f"Unsupported WAV sample width: {sampwidth} bytes")

    if n_channels > 1:
        audio = audio.reshape(-1, n_channels).mean(axis=1)

    if framerate != 16000 and len(audio) > 0:
        target_len = int(round(len(audio) * 16000.0 / framerate))
        x_old = np.linspace(0, 1, num=len(audio), endpoint=False)
        x_new = np.linspace(0, 1, num=max(1, target_len), endpoint=False)
        audio = np.interp(x_new, x_old, audio).astype(np.float32)

    return audio


def transcribe_audio_whisper(audio_path: str, language: str = "en", model_size: str = "base") -> dict:
    """Transcribe audio in Kannada (kn), Hindi (hi), or English (en) using Whisper."""
    lang = language if language in SUPPORTED_LANGUAGES else "en"
    has_ffmpeg = shutil.which("ffmpeg") is not None
    ext = os.path.splitext(audio_path)[1].lower()

    if not has_ffmpeg and ext != ".wav":
        raise RuntimeError(
            "ffmpeg is required on PATH to decode non-WAV audio formats. "
            "Please upload a .wav recording or install ffmpeg."
        )

    model = _load_whisper(model_size)
    audio_input = _read_wav_as_float32_16k(audio_path) if (ext == ".wav" and not has_ffmpeg) else audio_path

    result = model.transcribe(audio_input, language=lang, fp16=False)
    transcript = (result.get("text") or "").strip()
    return {
        "transcript": transcript,
        "detected_language": result.get("language", lang),
        "language_name": SUPPORTED_LANGUAGES.get(lang, "English"),
        "engine": f"OpenAI Whisper ({model_size})",
    }


def analyze_voice_symptoms(
    transcript_text: str = "",
    audio_path: str | None = None,
    language: str = "en",
    whisper_model_size: str = "base",
    crop_hint: str = "",
) -> dict:
    """Transcribe (if audio given) and extract symptom-based probabilities across EN/HI/KN."""
    lang = language if language in SUPPORTED_LANGUAGES else "en"
    transcription_meta = {
        "transcript": (transcript_text or "").strip(),
        "detected_language": lang,
        "language_name": SUPPORTED_LANGUAGES[lang],
        "engine": "Text Symptom Input" if transcript_text else "OpenAI Whisper",
    }

    if audio_path and not transcription_meta["transcript"]:
        transcription_meta = transcribe_audio_whisper(
            audio_path, language=lang, model_size=whisper_model_size
        )

    text = transcription_meta["transcript"].lower()
    if not text:
        return {
            "modality": "voice",
            "transcript": "",
            "language": lang,
            "language_name": SUPPORTED_LANGUAGES[lang],
            "engine": transcription_meta["engine"],
            "primary_key": None,
            "primary_label": "No speech/symptom text detected",
            "confidence": 0.0,
            "uncertain": True,
            "probabilities": {cls: round(1.0 / len(CLASS_NAMES), 4) for cls in CLASS_NAMES},
            "matched_keywords": [],
            "evidence": ["Audio/text contained no recognizable symptom description."],
        }

    raw_scores = {cls: 0.02 for cls in CLASS_NAMES}
    matched_map: dict[str, set[str]] = {}

    crop_lower = (crop_hint or "").lower().strip()
    for cls in CLASS_NAMES:
        info = DISEASE_CATALOG[cls]
        kw_pool = []
        for l_code in ("en", "hi", "kn"):
            kw_pool.extend(info["keywords"].get(l_code, []))

        hits = [kw for kw in kw_pool if kw.lower() in text]
        for extra_kws, predicate in TRANSLITERATED_PATTERNS:
            if predicate(cls):
                hits.extend([kw for kw in extra_kws if kw in text])

        if hits:
            crop_bonus = 1.3 if (crop_lower and crop_lower in info["crop_species"].lower()) else 1.0
            raw_scores[cls] += len(set(hits)) * 1.2 * crop_bonus
            matched_map[info["display_name"]] = set(hits)

    matched = [{"disease": d, "keywords": sorted(kws)} for d, kws in matched_map.items()]
    total = sum(raw_scores.values()) or 1.0
    probs = {k: round(v / total, 4) for k, v in raw_scores.items()}
    ranked = sorted(probs.items(), key=lambda x: x[1], reverse=True)
    top_class, top_conf = ranked[0]

    has_match = len(matched) > 0
    if not has_match:
        top_conf = 0.15
    else:
        # Scale voice confidence cleanly when multiple crops share the same symptom keyword
        top_conf = max(top_conf, 0.42 if len(matched) <= 4 else 0.36)

    evidence = [
        f"Transcript ({SUPPORTED_LANGUAGES[lang]}): \"{transcription_meta['transcript']}\"",
    ]
    if matched:
        for m in matched[:4]:
            evidence.append(f"Matched symptoms for {m['disease']}: {', '.join(m['keywords'])}")
    else:
        evidence.append("No specific disease/pest keywords matched in spoken description.")

    return {
        "modality": "voice",
        "transcript": transcription_meta["transcript"],
        "language": lang,
        "language_name": SUPPORTED_LANGUAGES[lang],
        "engine": transcription_meta["engine"],
        "primary_key": top_class if has_match else None,
        "primary_label": DISEASE_CATALOG[top_class]["display_name"] if has_match else "Unspecified Symptoms",
        "confidence": round(float(top_conf), 4),
        "uncertain": not has_match or top_conf < 0.35,
        "probabilities": probs,
        "matched_keywords": matched,
        "evidence": evidence,
    }
