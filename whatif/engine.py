"""Shared engine for narrated 'What if' Shorts: TTS, word captions, music, SFX, mux."""
import asyncio, hashlib, os, subprocess, wave, math, random
import numpy as np
import edge_tts
from common import *

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "tts_cache")
os.makedirs(CACHE, exist_ok=True)
VOICE = "en-US-AndrewMultilingualNeural"
TEMPO = 1.08


def _tts_file(text, voice):
    key = hashlib.md5((voice + text).encode()).hexdigest()[:16]
    mp3 = os.path.join(CACHE, key + ".mp3")
    wav = os.path.join(CACHE, key + f"_{int(TEMPO*100)}.wav")
    if not os.path.exists(wav):
        async def go():
            c = edge_tts.Communicate(text, voice)
            with open(mp3, "wb") as f:
                async for ch in c.stream():
                    if ch["type"] == "audio":
                        f.write(ch["data"])
        import time
        for attempt in range(12):
            try:
                asyncio.run(go())
                if os.path.getsize(mp3) > 1000:
                    break
            except Exception as e:
                print("tts retry", attempt, type(e).__name__)
            time.sleep(3)
        else:
            raise RuntimeError("TTS failed for: " + text)
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", mp3, "-ar", str(SR), "-ac", "1",
                        "-af", f"atempo={TEMPO},silenceremove=start_periods=1:start_threshold=-45dB",
                        wav], check=True)
    with wave.open(wav, "rb") as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return data


def build_voice(lines, gaps=None, start=0.35, voice=VOICE):
    """lines: list of sentences. Returns (voice_array, starts, durs, words) where words[i] =
    list of (word, t0, t1) in seconds."""
    gaps = gaps or [0.28] * len(lines)
    import re
    def one(txt):
        parts = re.split(r'(?<=[.?!])\s+', txt.strip())
        pieces = []
        for i, pt in enumerate(parts):
            pieces.append(_tts_file(pt, voice))
            if i < len(parts) - 1:
                pieces.append(np.zeros(int(0.16 * SR), dtype=np.float32))
        return np.concatenate(pieces)
    import re as _re
    from concurrent.futures import ThreadPoolExecutor
    sents = sorted({pt for t in lines for pt in _re.split(r'(?<=[.?!])\s+', t.strip())})
    with ThreadPoolExecutor(max_workers=8) as ex:  # fetch uncached voice lines in parallel
        list(ex.map(lambda s: _tts_file(s, voice), sents))
    arrs = [one(t) for t in lines]
    starts, t = [], start
    for a, g in zip(arrs, gaps):
        starts.append(t)
        t += len(a) / SR + g
    total = t + 0.6
    buf = np.zeros(int(total * SR), dtype=np.float32)
    durs, words = [], []
    for s, a, txt in zip(starts, arrs, lines):
        i = int(s * SR)
        buf[i:i + len(a)] += a
        d = len(a) / SR
        durs.append(d)
        ws = txt.split()
        wt = [len(w.strip(".,?!")) + 1.2 + (0.8 if w[-1] in ".?!," else 0) for w in ws]
        tot = sum(wt)
        cur = s
        ww = []
        for w, x in zip(ws, wt):
            dt = d * x / tot
            ww.append((w, cur, cur + dt))
            cur += dt
        words.append(ww)
    return buf, starts, durs, words, total


def chunk_words(words, max_words=3, max_chars=16):
    out, cur = [], []
    for w in words:
        trial = cur + [w]
        if cur and (len(trial) > max_words or sum(len(x[0]) + 1 for x in trial) > max_chars):
            out.append(cur)
            cur = [w]
        else:
            cur = trial
        if w[0][-1] in ".?!":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def draw_caption(c, chunks, t, y=1390, size=104):
    for ch in chunks:
        if ch[0][1] - 0.02 <= t <= ch[-1][2] + 0.12:
            # layout
            c.save()
            c.select_font_face("Impact")
            c.set_font_size(size)
            widths = [c.text_extents(w[0].upper()).x_advance for w in ch]
            space = size * 0.42
            tot = sum(widths) + space * (len(ch) - 1)
            if tot > 980:
                sc = 980 / tot
            else:
                sc = 1.0
            c.restore()
            x = 540 - tot * sc / 2
            for w, wd in zip(ch, widths):
                active = w[1] <= t <= w[2]
                age = t - w[1]
                pop = 1.0
                if 0 <= age < 0.18:
                    pop = 1 + 0.18 * math.sin(age / 0.18 * math.pi) * (1 if active else 0.4)
                elif age < 0:
                    pop = 0
                if pop <= 0:
                    x += (wd + space) * sc
                    continue
                col = (1, 0.88, 0.15) if active else (1, 1, 1)
                c.save()
                cx = x + wd * sc / 2
                c.translate(cx, y)
                c.scale(sc * pop, sc * pop)
                text_(c, w[0].upper(), 0, 0, size, col)
                c.restore()
                x += (wd + space) * sc
            break


TOOL_WORDS = {"a", "an", "the", "of", "to", "in", "on", "at", "and", "or", "for", "with", "is", "are", "was", "its"}


def phrase_chunks(words, max_words=5, max_chars=24):
    """Group one line's words into small meaning units (2-5 words), breaking after punctuation."""
    out, cur = [], []
    for w in words:
        if cur and (len(cur) + 1 > max_words or sum(len(x[0]) + 1 for x in cur + [w]) > max_chars):
            out.append(cur)
            cur = []
        cur.append(w)
        end = w[0][-1]
        if end in ".?!" or (end in ",:;" and len(cur) >= 2):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    for i in range(len(out) - 1):  # never end a group on a function word: carry it to the next group
        g = out[i]
        while len(g) > 1 and g[-1][0].lower() in TOOL_WORDS:
            out[i + 1] = [g.pop()] + out[i + 1]
    if len(out) > 1 and len(out[-1]) == 1:  # no lonely last word
        merged = out[-2] + out[-1]
        if len(merged) <= max_words + 1 and sum(len(x[0]) + 1 for x in merged) <= max_chars + 6:
            out[-2:] = [merged]
    return out


def draw_caption2(c, chunks, t, hi=(), y=1390, size=88, max_w=800, cx=520):
    """White text, dark outline, key words (in `hi`, lower-case, no punctuation) in yellow.
    The whole unit appears at once; the key word gets a short accent."""
    cur = None
    for ch in chunks:
        if ch[0][1] - 0.02 <= t <= ch[-1][2] + 0.12:
            cur = ch
    if cur is None:
        return
    c.save()
    c.select_font_face("Impact")
    c.set_font_size(size)
    widths = [c.text_extents(w[0].upper()).x_advance for w in cur]
    c.restore()
    space = size * 0.36
    tot = sum(widths) + space * (len(cur) - 1)
    sc = min(1.0, max_w / tot)
    appear = min(1.0, (t - (cur[0][1] - 0.02)) / 0.08)
    x = cx - tot * sc / 2
    for w, wd in zip(cur, widths):
        key = w[0].lower().strip(".,?!:;'\"")
        is_hi = key in hi
        age = t - w[1]
        pop = 1.0
        if is_hi and 0 <= age < 0.16:
            pop = 1 + 0.14 * math.sin(age / 0.16 * math.pi)
        c.save()
        c.translate(x + wd * sc / 2, y)
        s = sc * pop * (0.94 + 0.06 * appear)
        c.scale(s, s)
        text(c, w[0].upper(), 0, 0, size, fill=(1, 0.88, 0.15) if is_hi else (1, 1, 1),
             stroke=(0.05, 0.03, 0.1), sw=size * 0.14, alpha=appear)
        c.restore()
        x += (wd + space) * sc


OUT_SR = 48000  # sortie finale stéréo 48 kHz ; le mixage reste à SR (44,1 kHz) pour le cache voix


def master(src, dst, I=-14.0, TP=-1.0, LRA=9.0):
    """Gentle compression + two-pass loudness normalisation (not an official platform requirement)."""
    import json, re
    pre = "acompressor=threshold=0.125:ratio=3:attack=8:release=140:makeup=2"
    base = f"loudnorm=I={I}:TP={TP}:LRA={LRA}"
    r = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", src, "-af", f"{pre},{base}:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True, check=True)
    m = json.loads(re.findall(r"\{.*?\}", r.stderr, re.S)[-1])
    af = (f"{pre},{base}:measured_I={m['input_i']}:measured_LRA={m['input_lra']}:measured_TP={m['input_tp']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-af", af, "-ac", "2", "-ar", str(OUT_SR),
                    "-c:a", "pcm_s16le", dst], check=True)


def finish(video, raw_wav, out):
    """Chemin de sortie unique : mastering (-14 LUFS, -1 dBTP), puis mux en AAC stéréo 48 kHz."""
    master(raw_wav, "final_audio.wav")
    mux(video, "final_audio.wav", out)


def text_(c, s, x, y, size, fill):
    text(c, s, x, y, size, fill=fill, stroke=(0, 0, 0), sw=size * 0.14)


SAFE_TOP, SAFE_BOTTOM, SAFE_RIGHT = 250, 1580, 960  # Shorts UI covers the rest; not yet enforced by scenes or qa.py


def top_chip(c, label="WHAT IF?", y=70):  # y=260 puts it in the safe zone, once scene titles are moved
    c.set_source_rgba(1, 0.85, 0.1, 1)
    rounded_rect(c, 40, y, 250, 84, 24)
    c.fill()
    text(c, label, 165, y + 64, 60, fill=(0.08, 0.05, 0.15), sw=0)


# ---------------- sfx / audio synthesis ----------------
def render_video(draw, total, out_mp4, fps_total=None, push=0.0):
    """push>0 (new scenes: 0.04): slow breathing zoom about the centre, so no shot is ever static."""
    cv = Canvas()
    pipe = FFPipe(out_mp4)
    n = int(total * FPS)
    for f in range(n):
        t = f / FPS
        c = cv.c
        c.set_operator(cairo.OPERATOR_OVER)
        c.set_source_rgb(0, 0, 0)
        c.paint()
        c.save()
        if push:
            s = 1 + push * 0.5 * (1 - math.cos(2 * math.pi * t / 4))
            c.translate(540, 960)
            c.scale(s, s)
            c.translate(-540, -960)
        draw(c, t, total)
        c.restore()
        pipe.write(cv.frame_bytes())
    pipe.close()


# ---------------- real (recorded) SFX + music ----------------
AUDIO = os.environ.get("UNOCLIPS_AUDIO", r"C:\Users\Anas Ait Lamine\clip-pipeline\audio")  # repo audio/
SYNC = {
    "whoosh-slow-hard": .403, "whoosh-medium-hard": .201, "whoosh-medium-medium": .209, "whoosh-fast-hard": .092,
    "reverse-whoosh-medium-strong": .682, "riser-1s-strong": .984, "riser-2s-strong": 1.978, "riser-4s-strong": 3.977,
    "faller-2s-strong": .034, "impact-deep-hard": .010, "impact-heavy-hard": .010, "cinematic-thunder-big": .011,
    "cinematic-drum-massive": .034, "cinematic-slam-big": .011, "bass-rumble-long": .052, "bass-rumble-medium": .017,
    "bass-sub-drop-medium": .021, "boom-drop-strong": .095, "boom-hit-strong": .047, "bass-808-medium": .011,
    "shimmer-long-soft": .010, "shimmer-medium-bright": .011, "sting-airy-short": .148, "sting-minimal-short": .100,
    "sting-bold-short": .304, "time-clock": 0.0, "time-stopwatch": 0.0, "tone-ding-high": 0.0, "move-zoom-in": .489,
    "move-spin": .007, "appear-poof": .026, "pop-large-in": .011,
}
_cache = {}


def _load_audio(path):
    if path in _cache:
        return _cache[path]
    r = subprocess.run([FFMPEG, "-loglevel", "error", "-i", path, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"],
                       capture_output=True, check=True)
    a = np.frombuffer(r.stdout, dtype=np.float32).copy()
    _cache[path] = a
    return a


def _find_sfx(sid):
    for root, _, files in os.walk(os.path.join(AUDIO, "sfx-kit-cc0")):
        if sid + ".wav" in files:
            return os.path.join(root, sid + ".wav")
    raise FileNotFoundError(sid)


def real_mix(voice, music_path, music_start, events, total, out_wav, music_gain=0.42, duck=0.55):
    """music_gain=None or "auto": music RMS set 12 dB under the voice RMS (measured, not listened)."""
    n = int(total * SR)
    buf = np.zeros(n, dtype=np.float32)
    m = _load_audio(music_path)
    i0 = int(music_start * SR)
    seg = m[i0:i0 + n]
    seg = np.pad(seg, (0, n - len(seg)))
    fi, fo = int(0.8 * SR), int(1.5 * SR)
    seg[:fi] *= np.linspace(0, 1, fi)
    seg[-fo:] *= np.linspace(1, 0, fo)
    v = np.zeros(n, dtype=np.float32)
    v[:len(voice)] = voice[:n]
    if music_gain is None or music_gain == "auto":
        vv, mr = v[np.abs(v) > 0.01], float(np.sqrt(np.mean(seg ** 2)))
        if len(vv) == 0 or mr < 1e-6:
            raise ValueError("music_gain auto: no voice or silent music")
        music_gain = float(np.sqrt(np.mean(vv ** 2))) * 10 ** (-12 / 20) / mr
    env = np.convolve(np.abs(v), np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
    env = np.clip(env / 0.10, 0, 1)
    seg = seg * (1 - duck * env).astype(np.float32) * music_gain
    buf += seg
    for sid, t, gain in events:
        a = _load_audio(_find_sfx(sid))
        start = int((t - SYNC[sid]) * SR)
        a0 = 0
        if start < 0:
            a0 = -start
            start = 0
        part = a[a0:a0 + n - start]
        buf[start:start + len(part)] += part * gain
    buf += v * 1.0
    peak = np.max(np.abs(buf)) or 1
    buf = buf / max(1.0, peak / 0.89)
    pcm = (buf * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
