"""Validated, temporary media uploads. Files are deleted after processing."""
import json
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from fastapi import UploadFile

from app.core.config import get_settings
from app.utils.errors import AppError

VIDEO = {".mp4": "video/mp4", ".webm": "video/webm"}
AUDIO = {".wav": "audio/wav", ".webm": "audio/webm", ".mp3": "audio/mpeg"}
LANDMARKS = {".json": "application/json"}


def _looks_valid(suffix: str, data: bytes) -> bool:
    """Check file contents, not only the name and declared type."""
    if suffix == ".mp4":
        return data[4:8] == b"ftyp"
    if suffix == ".webm":
        return data.startswith(b"\x1a\x45\xdf\xa3")
    if suffix == ".wav":
        return data[:4] == b"RIFF" and data[8:12] == b"WAVE"
    if suffix == ".mp3":
        return data.startswith(b"ID3") or data[:1] == b"\xff"
    try:
        json.loads(data)
        return True
    except ValueError:
        return False


@contextmanager
def temp_upload(file: UploadFile, allowed: dict[str, str], consent: bool) -> Iterator[Path]:
    if not consent:
        raise AppError(403, "consent_required", "User consent is required to process camera or microphone input")
    suffix = Path(file.filename or "").suffix.lower()
    content_type = (file.content_type or "").split(";")[0]
    if allowed.get(suffix) != content_type:
        raise AppError(415, "unsupported_media", f"Allowed file types: {', '.join(allowed)}")
    limit = get_settings().max_upload_mb * 1024 * 1024
    data = file.file.read(limit + 1)
    if len(data) > limit:
        raise AppError(413, "file_too_large", f"Maximum size is {get_settings().max_upload_mb} MB")
    if not _looks_valid(suffix, data):
        raise AppError(415, "invalid_content", "File contents do not match the file type")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / f"input{suffix}"
        path.write_bytes(data)
        yield path
