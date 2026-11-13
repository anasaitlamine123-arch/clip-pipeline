"""Pure validation helpers. No network calls and no external dependencies."""
from pathlib import Path
import mimetypes

MAX_VIDEO_BYTES = 256 * 1024**3
ALLOWED_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi"}


def validate_video(path: str) -> dict:
    if not isinstance(path, str) or not path.strip():
        raise ValueError("Video file path is required.")
    f = Path(path).expanduser().resolve()
    if not f.is_file():
        raise ValueError("Video does not exist on this computer: " + str(f))
    if f.suffix.lower() not in ALLOWED_EXT:
        raise ValueError("Unsupported extension. Use an ordinary video file such as MP4/MOV/WebM.")
    size = f.stat().st_size
    if size == 0:
        raise ValueError("Video file is empty.")
    if size > MAX_VIDEO_BYTES:
        raise ValueError("Video exceeds YouTube Data API 256 GiB maximum.")
    mime = mimetypes.guess_type(str(f))[0] or "application/octet-stream"
    return {"path": str(f), "size_bytes": size, "size_mb": round(size / (1024**2), 1), "mime": mime}


def validate_metadata(title: str, description: str, privacy: str, tags: list[str] | None) -> dict:
    title = (title or "").strip()
    if not title or len(title) > 100:
        raise ValueError("YouTube title must contain 1–100 characters.")
    description = description or ""
    if len(description) > 5000:
        raise ValueError("YouTube description must be <= 5,000 characters.")
    privacy = (privacy or "").strip().lower()
    if privacy not in ("private", "unlisted", "public"):
        raise ValueError("privacy must be private, unlisted or public")
    if tags is None:
        tags = []
    if not isinstance(tags, list) or any(not isinstance(t, str) or not t.strip() for t in tags):
        raise ValueError("tags must be a list of nonempty strings")
    return {"title": title, "description": description, "privacy": privacy, "tags": tags}


def require_confirmation(confirmed: bool, channel_id: str, actual_channel_id: str, operation: str):
    if not confirmed:
        raise ValueError(f"{operation} requires explicit approval: set confirm=True only after the user approves the exact target and settings.")
    if not channel_id or channel_id != actual_channel_id:
        raise ValueError("Channel mismatch. Call my_channel and supply its exact channel ID after the user checks it.")
