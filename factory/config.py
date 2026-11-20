"""Chargement et validation de la configuration du factory (stdlib uniquement)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"
QUEUE_DIR = ROOT / "queue"

# Format officiel d'un identifiant de chaîne YouTube : "UC" + 22 caractères.
CHANNEL_ID_RE = re.compile(r"^UC[A-Za-z0-9_-]{22}$")
OWNERSHIP_VALUES = {"USER_OWNED", "UNKNOWN"}

DEFAULT_LIMITS = {
    "max_parallel_channels": 5,
    "max_videos_per_channel": 10,
    "max_clips_per_source": 3,
    "max_retries": 2,
    "timeout_seconds": 120,
}


class ConfigError(ValueError):
    """Configuration invalide : message destiné à l'utilisateur."""


def read_json(path: Path, default):
    path = Path(path)
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"{path}: JSON invalide ({exc})") from exc


def validate_channels(channels: list[dict]) -> list[dict]:
    seen: set[str] = set()
    for ch in channels:
        key = ch.get("key")
        if not key:
            raise ConfigError("chaque chaîne doit avoir une clé 'key'")
        if key in seen:
            raise ConfigError(f"clé de chaîne dupliquée : {key}")
        seen.add(key)

        channel_id = ch.get("channel_id")
        if channel_id is not None and not CHANNEL_ID_RE.match(channel_id):
            raise ConfigError(f"{key}: channel_id invalide ({channel_id!r})")
        if ch.get("enabled") and channel_id is None:
            raise ConfigError(f"{key}: chaîne activée sans channel_id (remplacer le placeholder)")

        ownership = ch.get("ownership", "UNKNOWN")
        if ownership not in OWNERSHIP_VALUES:
            raise ConfigError(f"{key}: ownership inconnu ({ownership!r})")
    return channels


def load_channels(path: Path | None = None) -> list[dict]:
    data = read_json(Path(path or CONFIG_DIR / "channels.json"), {"channels": []})
    return validate_channels(list(data.get("channels", [])))


def enabled_channels(channels: list[dict]) -> list[dict]:
    return [c for c in channels if c.get("enabled") and c.get("channel_id")]


def load_limits(path: Path | None = None) -> dict:
    limits = dict(DEFAULT_LIMITS)
    limits.update(read_json(Path(path or CONFIG_DIR / "limits.json"), {}))
    return limits
