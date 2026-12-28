import os
import re
import uuid
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {
    "image": {"jpg", "jpeg", "png", "webp", "bmp"},
    "video": {"mp4", "avi", "mov", "mkv", "webm"},
    "audio": {"wav", "mp3", "m4a", "ogg", "webm", "flac"},
    "pdf": {"pdf"},
}

MAX_FILE_SIZE_BYTES = {
    "image": 10 * 1024 * 1024,   # 10 MB
    "video": 40 * 1024 * 1024,   # 40 MB
    "audio": 15 * 1024 * 1024,   # 15 MB
    "pdf": 15 * 1024 * 1024,     # 15 MB
}

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_REGEX = re.compile(r"^\+?[0-9\s\-]{8,16}$")


def validate_registration_payload(data: dict) -> list[str]:
    errors = []
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip()
    phone = (data.get("phone") or "").strip()
    password = data.get("password") or ""
    lang = data.get("preferred_language", "en")

    if len(full_name) < 2:
        errors.append("Full name must be at least 2 characters.")
    if not EMAIL_REGEX.match(email):
        errors.append("Please enter a valid email address.")
    if not PHONE_REGEX.match(phone):
        errors.append("Please enter a valid phone number (8-16 digits).")
    if len(password) < 6:
        errors.append("Password must be at least 6 characters.")
    if lang not in {"en", "kn", "hi"}:
        errors.append("Preferred language must be one of: en, kn, hi.")
    return errors


def _check_magic_bytes(head: bytes, media_kind: str, ext: str) -> bool:
    if media_kind == "pdf":
        return head.startswith(b"%PDF")
    if media_kind == "image":
        if ext in {"jpg", "jpeg"}:
            return head.startswith(b"\xff\xd8\xff")
        if ext == "png":
            return head.startswith(b"\x89PNG\r\n\x1a\n")
        if ext == "bmp":
            return head.startswith(b"BM")
        if ext == "webp":
            return head.startswith(b"RIFF") and b"WEBP" in head[:16]
    # Audio / video containers vary; allow validated extension + non-empty content
    return len(head) > 0


def validate_and_save_upload(file_storage, media_kind: str, target_dir: str) -> tuple[str | None, str | None]:
    """Validate uploaded file extension, size, and signature; save safely with UUID prefix."""
    if not file_storage or not file_storage.filename:
        return None, f"No {media_kind} file provided."

    filename = secure_filename(file_storage.filename)
    if "." not in filename:
        return None, f"Invalid {media_kind} filename (missing extension)."

    ext = filename.rsplit(".", 1)[1].lower()
    if ext not in ALLOWED_EXTENSIONS[media_kind]:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS[media_kind]))
        return None, f"Unsupported {media_kind} format '.{ext}'. Allowed: {allowed}."

    stream = file_storage.stream
    stream.seek(0, os.SEEK_END)
    size_bytes = stream.tell()
    stream.seek(0)

    if size_bytes == 0:
        return None, f"Uploaded {media_kind} file is empty."
    if size_bytes > MAX_FILE_SIZE_BYTES[media_kind]:
        limit_mb = MAX_FILE_SIZE_BYTES[media_kind] // (1024 * 1024)
        return None, f"{media_kind.capitalize()} file exceeds {limit_mb} MB limit."

    head = stream.read(32)
    stream.seek(0)
    if not _check_magic_bytes(head, media_kind, ext):
        return None, f"File signature does not match a valid {media_kind} file."

    os.makedirs(target_dir, exist_ok=True)
    unique_name = f"{uuid.uuid4().hex}_{filename}"
    dest_path = os.path.join(target_dir, unique_name)
    file_storage.save(dest_path)
    return dest_path, None
