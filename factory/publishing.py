"""Garde de publication. Ce module ne publie rien : il dit seulement si une publication serait permise."""
from __future__ import annotations


def publish_gate(rights: dict, publishing_cfg: dict | None) -> tuple[bool, str]:
    if not rights["permissions"].get("publish"):
        return False, f"droits insuffisants pour publier (classe {rights['class']})"
    if (publishing_cfg or {}).get("auto_publish_authorized") is not True:
        return False, "publication automatique non autorisée par écrit (config/publishing.json)"
    return True, "publication permise par la configuration (aucun envoi effectué par ce module)"
