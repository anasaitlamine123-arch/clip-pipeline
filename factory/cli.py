"""Commandes du factory : run, process, status.

Ce qui est fait : découverte (métadonnées), anti-doublon, garde des droits, garde de publication, rapport.
Ce qui n'est PAS fait ici : téléchargement, découpe, rendu, publication. Rien n'est envoyé à YouTube.
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from . import config as cfg
from .discovery import discover_channel
from .history import History
from .platforms import SUPPORTED, detect
from .publishing import publish_gate
from .rights import classify, load_registry


@dataclass
class Paths:
    config_dir: Path = cfg.CONFIG_DIR
    queue_dir: Path = cfg.QUEUE_DIR

    @property
    def history(self) -> Path:
        return self.queue_dir / "processed.json"

    @property
    def reports(self) -> Path:
        return self.queue_dir / "reports"


def run(paths: Paths | None = None, fetch=None) -> dict:
    """Parcourt les chaînes activées en parallèle borné, dédoublonne, classe les droits, écrit un rapport."""
    paths = paths or Paths()
    fetch = fetch or discover_channel
    channels = cfg.load_channels(paths.config_dir / "channels.json")
    limits = cfg.load_limits(paths.config_dir / "limits.json")
    registry = load_registry(paths.config_dir / "rights.json")
    publishing = cfg.read_json(paths.config_dir / "publishing.json", {})
    history = History(paths.history)

    active = cfg.enabled_channels(channels)
    report: dict = {
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "channels": {},
        "new_videos": [],
        "errors": [],
    }

    discovered: dict[str, list[dict]] = {}
    with ThreadPoolExecutor(max_workers=max(1, int(limits["max_parallel_channels"]))) as pool:
        futures = {
            pool.submit(fetch, ch["channel_id"], int(limits["max_videos_per_channel"]),
                        int(limits["timeout_seconds"])): ch
            for ch in active
        }
        for future in as_completed(futures):
            ch = futures[future]
            try:
                discovered[ch["key"]] = future.result()
            except Exception as exc:  # une chaîne en échec ne bloque pas les autres
                report["errors"].append({"channel": ch["key"], "error": str(exc)})

    seen_this_run: set[str] = set()
    for ch in active:
        videos = discovered.get(ch["key"], [])
        report["channels"][ch["key"]] = {"name": ch.get("name"), "discovered": len(videos)}
        for video in videos:
            key = f"youtube:{video['id']}"
            if key in seen_this_run:
                continue  # même vidéo vue sur deux chaînes
            seen_this_run.add(key)
            previous = history.status(key)
            if previous is not None and previous != "blocked_rights":
                continue  # déjà traitée : ne pas la retraiter
            rights = classify("youtube", video["id"], registry, ch.get("ownership"))
            status = "ready_for_download" if rights["permissions"]["download"] else "blocked_rights"
            if status == previous:
                continue  # toujours bloquée : rien de nouveau à signaler
            history.record(key, channel=ch["key"], status=status, note=rights["reason"])
            report["new_videos"].append({
                "key": key,
                "channel": ch["key"],
                "title": video.get("title"),
                "views": video.get("views"),
                "duration": video.get("duration"),
                "status": status,
                "rights": rights["class"],
                "reason": rights["reason"],
            })

    history.save()
    paths.reports.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    report_path = paths.reports / f"run_{stamp}.json"
    report["report_file"] = str(report_path)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def process(url: str, paths: Paths | None = None) -> dict:
    """Analyse une URL unique : plateforme, droits, garde de publication. Ne télécharge rien."""
    paths = paths or Paths()
    platform, video_id = detect(url)
    if platform not in SUPPORTED:
        return {"url": url, "status": "unsupported_platform", "platform": platform}
    if not video_id:
        return {"url": url, "status": "invalid_url", "platform": platform}

    registry = load_registry(paths.config_dir / "rights.json")
    key = f"{platform}:{video_id}"
    history = History(paths.history)
    existing = history.videos.get(key)

    # Une vidéo déjà vue lors d'un run hérite de la propriété de sa chaîne d'origine.
    owner = None
    if existing:
        owners = {c["key"]: c.get("ownership") for c in cfg.load_channels(paths.config_dir / "channels.json")}
        owner = owners.get(existing.get("channel"))

    rights = classify(platform, video_id, registry, owner)
    allowed, gate_reason = publish_gate(rights, cfg.read_json(paths.config_dir / "publishing.json", {}))
    status = "ready_for_download" if rights["permissions"]["download"] else "blocked_rights"

    if existing is None or existing.get("status") != status:
        history.record(key, channel=(existing or {}).get("channel", "manual"), status=status, note=rights["reason"])
        history.save()

    return {
        "url": url,
        "platform": platform,
        "video_id": video_id,
        "status": status,
        "rights": rights,
        "publish_allowed": allowed,
        "publish_reason": gate_reason,
        "next_step": (
            "droits suffisants : préparer le téléchargement (non automatisé dans cette version)"
            if status == "ready_for_download"
            else "droits insuffisants : rien n'est téléchargé. Ajouter une preuve dans config/rights.json"
        ),
    }


def status(paths: Paths | None = None) -> dict:
    paths = paths or Paths()
    history = History(paths.history)
    return {
        "total": len(history.videos),
        "by_channel": {ch: dict(counts) for ch, counts in history.counts_by_channel().items()},
    }


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # sortie UTF-8 même dans une console Windows
    parser = argparse.ArgumentParser(prog="factory", description="Factory de clips (sans téléchargement ni publication)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("run", help="découvrir les nouvelles vidéos des chaînes configurées")
    p_process = sub.add_parser("process", help="analyser une URL (plateforme, droits, publication)")
    p_process.add_argument("url")
    sub.add_parser("status", help="afficher l'historique par chaîne")
    args = parser.parse_args(argv)

    if args.command == "run":
        result = run()
    elif args.command == "process":
        result = process(args.url)
    else:
        result = status()
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2, default=str)
    sys.stdout.write("\n")
    return 0
