#!/usr/bin/env python
"""mesures.py - the measurements verification used to skip, in ONE call. Read-only on the video.

    python mesures.py renders/x_final_14LUFS.mp4 [--out <dir>]

Writes <out>/frames/*.png (hook 0.1/1.0/2.0 s, 6 spread frames, the frame 0.6 s before the end),
and prints one JSON: cuts (scene changes), volume per 5 s, clipped samples, overall peak.
Only the measured facts: no verdict, no opinion on taste. Frames are for the agent to read.
"""
import argparse, json, re, subprocess
from pathlib import Path


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def duration(path):
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(p.stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out")
    a = ap.parse_args()
    vid = Path(a.video)
    out = Path(a.out) if a.out else vid.with_name(vid.stem + "_qa") / "frames"
    out.mkdir(parents=True, exist_ok=True)
    dur = duration(vid)

    # 1. frames: hook, spread, end-0.6 s (the end check)
    times = [0.1, 1.0, 2.0] + [round(dur * f, 2) for f in (0.25, 0.5, 0.75, 0.95)] + [round(dur - 0.6, 2)]
    frames = []
    for t in times:
        f = out / f"f_{t:05.2f}.png"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(vid), "-frames:v", "1", str(f)])
        frames.append({"t": t, "file": str(f)})

    # 2. scene cuts
    sc = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(vid), "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"]).stderr
    cuts = [float(x) for x in re.findall(r"pts_time:(\d+\.?\d*)", sc)]

    # 3. volume per 5 s (mean, dB) and overall clipping
    volume = []
    for s in range(0, int(dur), 5):
        v = run(["ffmpeg", "-nostats", "-ss", str(s), "-t", "5", "-i", str(vid), "-af", "volumedetect", "-f", "null", "-"]).stderr
        m = re.search(r"mean_volume: (-?\d+\.?\d*) dB", v)
        volume.append({"from": s, "mean_db": float(m.group(1)) if m else None})
    ast = run(["ffmpeg", "-nostats", "-i", str(vid), "-af", "astats", "-f", "null", "-"]).stderr
    clipped = [int(x) for x in re.findall(r"Number of clipped samples: (\d+)", ast)]
    peak = [float(x) for x in re.findall(r"Peak level dB: (-?\d+\.?\d*)", ast)]

    report = {
        "video": str(vid), "duration_s": dur, "frames": frames, "cuts_s": cuts,
        "volume_per_5s": volume, "clipped_samples": sum(clipped), "peak_db": max(peak) if peak else None,
    }
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
