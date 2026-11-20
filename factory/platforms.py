"""Détection de la plateforme et de l'identifiant vidéo à partir d'une URL."""
from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse

SUPPORTED = ("youtube", "tiktok", "instagram")


def detect(url: str) -> tuple[str, str | None]:
    """Retourne (plateforme, identifiant vidéo ou None). Plateforme 'unknown' si non reconnue."""
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return "unknown", None

    host = (parsed.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    path = parsed.path or ""

    if host == "youtu.be":
        return "youtube", path.strip("/").split("/")[0] or None

    if host in {"youtube.com", "m.youtube.com", "music.youtube.com"}:
        if path == "/watch":
            return "youtube", parse_qs(parsed.query).get("v", [None])[0]
        match = re.match(r"^/(shorts|live|embed)/([A-Za-z0-9_-]{6,})", path)
        if match:
            return "youtube", match.group(2)
        return "youtube", None

    if host == "tiktok.com" or host.endswith(".tiktok.com"):
        match = re.search(r"/video/(\d+)", path)
        return "tiktok", match.group(1) if match else None

    if host == "instagram.com":
        match = re.match(r"^/(reel|reels|p)/([A-Za-z0-9_-]+)", path)
        return "instagram", match.group(2) if match else None

    return "unknown", None
