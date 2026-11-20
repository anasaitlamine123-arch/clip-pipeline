#!/usr/bin/env python
"""observe.py - look at ONE reference Short without downloading it: contact sheet + numbers.

    python observe.py https://www.youtube.com/shorts/ID [--frames 8] [--audio-seconds 25] [--out DIR]

Reads the stream with ffmpeg (nothing is saved except the output below). Writes
analyse/observations/<id>/ : sheet.png (8 small frames), frame1-3.png (540 px, to read caption font, size,
colour, position) and observe.json: duration, cuts per 10 s, integrated loudness + range (how loud the
mix is), first 3 s of speech and words/min from the auto-captions (captions = ok | none | 429 | error;
429 = rate limited by YouTube: wait 2 minutes and run again). View the PNGs with the Read tool.
"""
import argparse, json, os, re, subprocess, sys
from pathlib import Path

import yt_dlp


def repo_root():
    if os.environ.get("UNOCLIPS_REPO"):
        return Path(os.environ["UNOCLIPS_REPO"])
    p = Path(__file__).resolve()
    return p.parents[5] if len(p.parents) > 5 else Path.home() / "clip-pipeline"


def ff(*args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--frames", type=int, default=8)
    ap.add_argument("--audio-seconds", type=int, default=25)
    ap.add_argument("--out")
    a = ap.parse_args()

    # Rights gate: observing reads the video's frames and audio, so it needs a granted
    # private_analysis permission for THIS source (config/rights.json). Unknown rights: refused,
    # nothing is streamed; metadata research (veille.py) still runs.
    root = repo_root()
    sys.path.insert(0, str(root / "job-code" / "tools"))
    import rights_gate
    try:
        registry = rights_gate.load_registry(root / "config" / "rights.json")
    except rights_gate.RegistryError as ex:
        sys.exit(f"observe refused: rights registry error: {ex}")
    decision = rights_gate.check(registry, a.url, "private_analysis")
    if not decision.allowed:
        sys.exit(f"observe refused for {a.url}: {decision.reason}. Use metadata research only.")

    opts = {"quiet": True, "no_warnings": True, "skip_download": True, "logger": None,
            "format": "bv*[height<=1080]+ba/b[height<=1080]/b"}  # best quality: captions must be readable
    with yt_dlp.YoutubeDL(opts) as y:
        i = y.extract_info(a.url, download=False)
    fmts = i.get("requested_formats") or [i]
    vurl = next(f["url"] for f in fmts if f.get("vcodec") not in (None, "none"))
    aurl = next((f["url"] for f in fmts if f.get("acodec") not in (None, "none")), vurl)
    dur = i["duration"]
    out = Path(a.out) if a.out else repo_root() / "analyse" / "observations" / i["id"]
    out.mkdir(parents=True, exist_ok=True)

    ff("-y", "-loglevel", "error", "-i", vurl, "-vf", f"fps={a.frames}/{dur},scale=270:-2,tile=4x{(a.frames + 3) // 4}",
       "-frames:v", "1", str(out / "sheet.png"))
    # 3 full-size frames (540 px wide) to read caption font, size, colour and position
    for n, frac in enumerate((0.15, 0.45, 0.75), 1):
        ff("-y", "-loglevel", "error", "-ss", f"{dur * frac:.2f}", "-i", vurl, "-frames:v", "1", "-vf", "scale=540:-2",
           str(out / f"frame{n}.png"))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from veille import add_speech, cap_url
    sp = {"cap_url": cap_url(i), "duration": dur}
    add_speech(sp)  # hook, words, wpm, captions status (ok | none | 429 | error)
    sc = ff("-i", vurl, "-an", "-vf", "select='gt(scene,0.35)',showinfo", "-f", "null", "-")
    cuts = len(re.findall(r"pts_time:", sc))
    ld = ff("-t", str(a.audio_seconds), "-i", aurl, "-vn", "-af", "ebur128", "-f", "null", "-")
    s = ld[ld.rfind("Summary"):]
    num = lambda p: float(m.group(1)) if (m := re.search(p, s)) else None
    res = {"id": i["id"], "title": i.get("title"), "channel": i.get("channel"), "duration_s": dur,
           "views": i.get("view_count"), "resolution": f'{i.get("width")}x{i.get("height")}',
           "cuts": cuts, "cuts_per_10s": round(10 * cuts / dur, 1),
           "loudness_lufs": num(r"I:\s+(-?\d+\.?\d*) LUFS"), "loudness_range_lu": num(r"LRA:\s+(-?\d+\.?\d*) LU"),
           "sheet": str(out / "sheet.png"), "frames": [str(out / f"frame{n}.png") for n in (1, 2, 3)],
           "captions": sp["captions"], "wpm": sp.get("wpm"), "hook": sp.get("hook"),
           "description": (i.get("description") or "")[:500], "tags": i.get("tags") or []}
    (out / "observe.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
