"""Registre des droits, par source. Registre vide = UNKNOWN, jamais « tout est autorisé »."""
from __future__ import annotations

import copy
from pathlib import Path

from .config import CONFIG_DIR, read_json

CLASSES = ("USER_OWNED", "AUTHORIZED", "LICENSED", "PUBLIC_DOMAIN", "LEGAL_EXCEPTION", "UNKNOWN", "PROHIBITED")
PERMISSIONS = ("view", "private_analysis", "download", "extract_clips", "edit", "publish", "commercial_use")

ALL_ON = {p: True for p in PERMISSIONS}
ALL_OFF = {p: False for p in PERMISSIONS}

# Droits par défaut de chaque classe. AUTHORIZED et LICENSED n'accordent rien sans entrée explicite.
BASE = {
    "USER_OWNED": ALL_ON,
    "PUBLIC_DOMAIN": ALL_ON,
    "AUTHORIZED": ALL_OFF,
    "LICENSED": ALL_OFF,
    "LEGAL_EXCEPTION": {**ALL_OFF, "view": True, "private_analysis": True},
    "UNKNOWN": {**ALL_OFF, "view": True, "private_analysis": True},
    "PROHIBITED": ALL_OFF,
}


def load_registry(path: Path | None = None) -> dict[str, dict]:
    """Index des entrées par clé 'plateforme:identifiant'."""
    data = read_json(Path(path or CONFIG_DIR / "rights.json"), {"sources": []})
    return {e["key"]: e for e in data.get("sources", []) if e.get("key")}


def _decision(cls: str, perms: dict, attribution: bool, evidence: str, reason: str) -> dict:
    return {
        "class": cls,
        "permissions": perms,
        "attribution_required": attribution,
        "evidence": evidence,
        "reason": reason,
    }


def _unknown(reason: str) -> dict:
    return _decision("UNKNOWN", copy.deepcopy(BASE["UNKNOWN"]), True, "", reason)


def classify(platform: str, video_id: str | None, registry: dict[str, dict],
             channel_ownership: str | None = None) -> dict:
    """Décide, source par source, ce qui est permis. Ne lève jamais d'exception."""
    if not video_id:
        return _unknown("identifiant vidéo absent")

    entry = registry.get(f"{platform}:{video_id}")
    if entry is None:
        if channel_ownership == "USER_OWNED":
            return _decision("USER_OWNED", copy.deepcopy(ALL_ON), False, "",
                             "vidéo d'une chaîne configurée comme appartenant à l'utilisateur")
        return _unknown("aucune entrée dans config/rights.json (registre vide = UNKNOWN)")

    cls = entry.get("class")
    evidence = str(entry.get("evidence", "")).strip()
    default_attribution = cls not in ("USER_OWNED", "PUBLIC_DOMAIN")
    attribution = bool(entry.get("attribution_required", default_attribution))

    if cls not in CLASSES:
        return _unknown(f"classe inconnue : {cls!r}")
    if cls == "PROHIBITED":
        return _decision(cls, copy.deepcopy(ALL_OFF), attribution, evidence, "source interdite")
    if cls in ("AUTHORIZED", "LICENSED"):
        if not evidence:
            return _unknown(f"{cls} sans preuve écrite : traité comme UNKNOWN")
        given = entry.get("permissions", {})
        perms = {p: bool(given.get(p, False)) for p in PERMISSIONS}
        return _decision(cls, perms, attribution, evidence, "permissions accordées par le registre")
    return _decision(cls, copy.deepcopy(BASE[cls]), attribution, evidence, f"classe {cls}")
