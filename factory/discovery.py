"""Découverte des nouvelles vidéos d'une chaîne, en métadonnées seulement (aucun téléchargement)."""
from __future__ import annotations

import os
import shutil
import subprocess


class DiscoveryError(RuntimeError):
    pass


def ytdlp_binary() -> str:
    return os.environ.get("FACTORY_YTDLP") or shutil.which("yt-dlp") or "yt-dlp"


def _num(value: str) -> int | None:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def parse_listing(text: str) -> list[dict]:
    videos = []
    for line in text.splitlines():
        parts = line.split("\t")
        if len(parts) < 4 or not parts[0] or parts[0] == "NA":
            continue
        video_id, title, duration, views = parts[:4]
        videos.append({"id": video_id, "title": title, "duration": _num(duration), "views": _num(views)})
    return videos


def uploads_playlist_url(channel_id: str) -> str:
    """La playlist « uploads » d'une chaîne a pour identifiant 'UU' + la partie après 'UC'.

    La page /videos renvoie seulement une entrée avec yt-dlp ; la playlist complète donne toutes les vidéos.
    """
    return f"https://www.youtube.com/playlist?list=UU{channel_id[2:]}"


def discover_channel(channel_id: str, max_videos: int, timeout: int, runner=subprocess.run) -> list[dict]:
    url = uploads_playlist_url(channel_id)
    cmd = [
        ytdlp_binary(), "--flat-playlist", "--playlist-end", str(max_videos), "--no-warnings",
        "--print", "%(id)s\t%(title)s\t%(duration)s\t%(view_count)s", url,
    ]
    try:
        result = runner(cmd, capture_output=True, text=True, timeout=timeout,
                        encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise DiscoveryError(f"découverte impossible pour {channel_id}: {exc}") from exc
    if result.returncode != 0:
        raise DiscoveryError(f"yt-dlp a échoué pour {channel_id}: {result.stderr.strip()[-300:]}")
    return parse_listing(result.stdout)
