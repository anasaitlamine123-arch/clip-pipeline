#!/usr/bin/env python
"""qa.py - measured quality gate for one Short. Exit code 0 = PASS, 1 = FAIL. Read-only on the video.

    python qa.py renders/whatif_sun_final_14LUFS.mp4 [--lufs -14] [--tp -1.0] [--max-dur 60]
                 [--scene whatif/sun.py] [--brief jobs/<job>/short-01.brief.md] [--max-still 2.0] [--max-static 0.45] [--no-sheet]

Checks: 1080x1920, fps, H.264 + AAC stereo 48 kHz, duration, integrated loudness (+/-1 LU),
true peak, silences inside the voice, black first frame, banned SFX ids in the scene code,
motion (longest frozen shot, share of frozen frames), and with --brief: the brief's `mp4:`/`scène:` paths.
Also writes a contact sheet (one frame per 2 s) to <video>_qa/sheet.png and the full report to <video>_qa/qa.txt.
It cannot listen: loudness numbers are not a verdict on taste.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

# SFX families the user banned (8 Nov and 11 Nov 2026) - "ai slop" sounds.
_ID = re.compile(r'["\']([a-z][\w.-]*)["\']', re.I)
_BAD = re.compile(r"(?:^|[-_.])(sting|riser|boom|wow|boing|hit|airhorn)(?:$|[-_.])|air[-_]horn|whoosh[-_]up|reverse-whoosh", re.I)


HERE = Path(__file__).resolve().parents[5]  # repo root (scripts > equipe-shorts > skills > unoclips-shorts > plugins > repo)


def banned_sfx(text):
    """Quoted ids like 'riser-2s-strong' or 'boom-hit-strong' (whole words only: 'white' is fine)."""
    return sorted({m for m in _ID.findall(text) if _BAD.search(m)})


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def probe(path):
    p = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
             "-show_entries", "format=duration", "-of", "json", str(path)])
    j = json.loads(p.stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    n, d = v["r_frame_rate"].split("/")
    return v, a, float(j["format"]["duration"]), float(n) / float(d)


def check_brief(path):
    """(ok, label, detail) list for a brief's `mp4:` / `scène:` lines. Splits on \n only: str.splitlines would cut at \r and \x0c."""
    out, mp4s = [], []
    text = Path(path).read_bytes().decode("utf-8", "replace")  # not read_text: it turns a lone CR into a newline
    for line in text.split("\n"):
        m = re.match(r"\s*[-*]?\s*(mp4|sc[eè]ne)\s*:(.*)$", line.rstrip("\r"), re.I)
        if not m:
            continue
        key, raw = m.group(1).lower(), m.group(2).strip()
        if key == "mp4":
            mp4s.append(raw)
        val = re.sub(r"\s+\(.*\)\s*$", "", raw)  # drop a trailing "(comment)"
        if key.startswith("sc") and (not val or val.lower().startswith("aucune")):
            continue
        bad = [f"\\x{ord(c):02x}" for c in val if ord(c) < 32]
        if bad:
            out.append((False, f"brief {key} : caractère de contrôle", f"{' '.join(bad)} dans {val!r}"))
        elif not (Path(val).is_file() or (HERE / val).is_file()):  # relative paths: cwd, then repo root
            out.append((False, f"brief {key} : fichier existe", f"introuvable : {val}"))
    out.append((len(mp4s) <= 1, "brief : une seule ligne mp4:", f"{len(mp4s)} lignes" if len(mp4s) > 1 else "ok"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.0)
    ap.add_argument("--max-dur", type=float, default=60.0)
    ap.add_argument("--scene")
    ap.add_argument("--brief")
    ap.add_argument("--max-still", type=float, default=2.0)
    ap.add_argument("--max-static", type=float, default=0.45)
    ap.add_argument("--no-sheet", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    vid = Path(a.video)
    res = []  # (ok, label, detail)

    def chk(ok, label, detail=""):
        res.append((ok, label, detail))

    v, au, dur, fps = probe(vid)
    chk((v["width"], v["height"]) == (1080, 1920), "format 9:16 1080x1920", f'{v["width"]}x{v["height"]}')
    chk(24 <= fps <= 60, "fps 24-60", f"{fps:g}")
    chk(v["codec_name"] == "h264", "video H.264", v["codec_name"])
    chk(dur <= a.max_dur, f"durée <= {a.max_dur:g}s", f"{dur:.1f}s")
    chk(bool(au), "piste audio présente")
    if au:
        chk(au["codec_name"] == "aac" and int(au["sample_rate"]) == 48000 and au["channels"] == 2,
            "audio AAC stéréo 48 kHz", f'{au["codec_name"]} {au["sample_rate"]} Hz {au["channels"]} ch')
        e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(vid), "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
        s = e[e.rfind("Summary"):]
        I = float(re.search(r"I:\s+(-?\d+\.?\d*) LUFS", s).group(1))
        LRA = float(re.search(r"LRA:\s+(-?\d+\.?\d*) LU", s).group(1))
        TP = float(re.search(r"Peak:\s+(-?\d+\.?\d*) dBFS", s).group(1))
        chk(abs(I - a.lufs) <= 1.0, f"loudness {a.lufs:g} LUFS +/-1", f"{I} LUFS (LRA {LRA})")
        chk(TP <= a.tp, f"true peak <= {a.tp:g} dBTP", f"{TP} dBFS")
        sil = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(vid), "-af", "silencedetect=noise=-45dB:d=0.8", "-f", "null", "-"]).stderr
        starts = [float(x) for x in re.findall(r"silence_start: (-?\d+\.?\d*)", sil)]
        inner = [t for t in starts if 0.5 < t < dur - 1.0]
        chk(not inner, "pas de silence > 0,8 s au milieu", f"à {', '.join(f'{t:.1f}s' for t in inner)}" if inner else "ok")
    blk = run(["ffmpeg", "-hide_banner", "-nostats", "-t", "1", "-i", str(vid), "-vf", "blackdetect=d=0.1:pix_th=0.1", "-an", "-f", "null", "-"]).stderr
    chk("black_start:0" not in blk, "première image non noire")
    fz = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(vid), "-vf", "freezedetect=n=0.001:d=0.5", "-an", "-f", "null", "-"]).stderr
    starts = [float(x) for x in re.findall(r"freeze_start: (-?\d+\.?\d*)", fz)]
    durs = [float(x) for x in re.findall(r"freeze_duration: (-?\d+\.?\d*)", fz)]
    freezes = [(t, durs[i] if i < len(durs) else dur - t) for i, t in enumerate(starts)]  # unmatched last start = still until the end
    longest, share = max((d for _, d in freezes), default=0.0), sum(d for _, d in freezes) / dur
    long = [f"{t:.1f}-{t + d:.1f}s" for t, d in freezes if d > a.max_still]
    chk(longest <= a.max_still, f"plus long plan fixe <= {a.max_still:g}s", f"{longest:.1f}s" + (f" ({', '.join(long)})" if long else ""))
    chk(share <= a.max_static, f"part d'images fixes <= {a.max_static:g}", f"{share:.2f}" + (f" (plans fixes : {', '.join(f'{t:.1f}-{t + d:.1f}s' for t, d in freezes)})" if share > a.max_static else ""))
    if a.brief:
        bp = Path(a.brief)
        if bp.is_file():
            res.extend(check_brief(bp))
        else:
            chk(False, "brief lisible", f"introuvable : {a.brief}")
    if a.scene:
        sp = Path(a.scene)
        if not sp.is_file():
            chk(False, "scène lisible", f"introuvable : {a.scene}")
        else:
            txt = sp.read_text(encoding="utf-8", errors="replace")
            bad = banned_sfx(txt)
            chk(not bad, "aucun bruitage interdit dans la scène", ", ".join(bad) if bad else "ok")
    out = vid.with_name(vid.stem + "_qa")
    out.mkdir(exist_ok=True)
    lines = []
    if not a.no_sheet:
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-vf", "fps=1/2,scale=270:480,tile=5x2", "-frames:v", "1", str(out / "sheet.png")])
        lines.append(f"planche d'images : {out / 'sheet.png'}")

    lines += [f"{'PASS' if ok else 'FAIL'}  {label}  {detail}" for ok, label, detail in res]
    ok_all = all(r[0] for r in res)
    lines.append("RESULT: " + ("PASS" if ok_all else "FAIL"))
    print("\n".join(lines))
    (out / "qa.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
