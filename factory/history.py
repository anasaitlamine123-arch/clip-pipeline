"""Historique de traitement : évite de traiter deux fois une même vidéo, reprise après interruption."""
from __future__ import annotations

import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from .config import read_json


class History:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.videos: dict[str, dict] = read_json(self.path, {"videos": {}}).get("videos", {})

    def seen(self, key: str) -> bool:
        return key in self.videos

    def status(self, key: str) -> str | None:
        rec = self.videos.get(key)
        return rec.get("status") if rec else None

    def record(self, key: str, *, channel: str, status: str, note: str = "") -> None:
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        rec = self.videos.setdefault(key, {"channel": channel, "first_seen": now})
        rec.update({"status": status, "note": note, "updated": now})

    def counts_by_channel(self) -> dict[str, Counter]:
        out: dict[str, Counter] = {}
        for rec in self.videos.values():
            out.setdefault(rec.get("channel", "?"), Counter())[rec.get("status", "?")] += 1
        return out

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(self.path.name + ".tmp")
        tmp.write_text(json.dumps({"videos": self.videos}, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.path)  # écriture atomique : pas de fichier à moitié écrit après interruption
