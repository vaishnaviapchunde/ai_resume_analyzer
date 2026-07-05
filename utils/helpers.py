"""
utils/helpers.py — Shared utility functions for security and file handling.
"""
import os
import uuid
import re
from werkzeug.utils import secure_filename


ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename: str) -> bool:
    """Return True only if the file extension is in the allowed set."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(file, upload_folder: str) -> str:
    """
    Safely save an uploaded FileStorage object.

    - Sanitises the original filename with secure_filename.
    - Prepends a UUID to prevent collisions and path traversal.
    - Returns the saved filename (not the full path).
    """
    original = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex}_{original}"
    save_path = os.path.join(upload_folder, unique_name)
    os.makedirs(upload_folder, exist_ok=True)
    file.save(save_path)
    return unique_name


def sanitize_text_input(text: str, max_length: int = 20_000) -> str:
    """
    Strip potentially dangerous characters from user-pasted text.
    Truncates to max_length to prevent DoS through huge inputs.
    """
    if not text:
        return ""
    # Remove HTML-like tags
    text = re.sub(r"<[^>]+>", " ", text)
    # Collapse excessive whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return text[:max_length]


def format_score_badge(score: float) -> str:
    """Return a Bootstrap badge colour class based on the ATS score."""
    if score >= 75:
        return "success"
    elif score >= 50:
        return "warning"
    else:
        return "danger"
