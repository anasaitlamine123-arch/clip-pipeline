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
            space = size * 0.28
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
                    pop = 1 + 0.28 * math.sin(age / 0.18 * math.pi) * (1 if active else 0.4)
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


def text_(c, s, x, y, size, fill):
    text(c, s, x, y, size, fill=fill, stroke=(0, 0, 0), sw=size * 0.14)


def top_chip(c, label="WHAT IF?"):
    c.set_source_rgba(1, 0.85, 0.1, 1)
    rounded_rect(c, 40, 70, 250, 84, 24)
    c.fill()
    text(c, label, 165, 134, 60, fill=(0.08, 0.05, 0.15), sw=0)


# ---------------- sfx / audio synthesis ----------------
class Sfx(Mix):
    def lowpass_noise(self, n, k):
        x = self.rng.standard_normal(n + k)
        c = np.cumsum(x)
        return (c[k:] - c[:-k])[:n] / math.sqrt(k)

    def impact(self, t, vol=0.8):
        self.kick(t, vol)
        n = int(1.0 * SR)
        x = np.arange(n) / SR
        noise = self.lowpass_noise(n, 12) * np.exp(-x * 5)
        self._add(t, noise * vol * 0.35)
        sub = np.sin(2 * np.pi * 38 * x) * np.exp(-x * 3.2)
        self._add(t, sub * vol * 0.6)

    def riser(self, t, dur=1.5, vol=0.4):
        n = int(dur * SR)
        x = np.arange(n) / SR
        f = 180 * (1 + 5 * (x / dur) ** 2)
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = np.sin(ph) * 0.5 + self.lowpass_noise(n, 8) * 0.5
        env = (x / dur) ** 1.7
        self._add(t, s * env * vol)

    def rumble(self, t, dur=3.0, vol=0.5, start=0.2, end=1.0):
        n = int(dur * SR)
        x = np.arange(n) / SR
        s = self.lowpass_noise(n, 250) * 0.6 + np.sin(2 * np.pi * 48 * x + 3 * np.sin(2 * np.pi * 7 * x)) * 0.7
        env = np.linspace(start, end, n) * np.minimum(1, x / 0.3) * np.minimum(1, (dur - x) / 0.3)
        self._add(t, s * env * vol)

    def pad(self, t, f, dur, vol=0.12):
        n = int(dur * SR)
        x = np.arange(n) / SR
        s = np.zeros(n)
        for det in (-0.004, 0, 0.004):
            s += np.sin(2 * np.pi * f * (1 + det) * x + det * 40)
        s += 0.4 * np.sin(2 * np.pi * f * 2 * x)
        env = np.minimum(1, x / 1.2) * np.minimum(1, (dur - x) / 1.5)
        lfo = 0.8 + 0.2 * np.sin(2 * np.pi * 0.25 * x)
        self._add(t, s * env * lfo * vol)

    def ping(self, t, f=1318.5, vol=0.25):
        self.bell(t, f, vol, 1.0)

    def tick(self, t, vol=0.25):
        n = int(0.05 * SR)
        x = np.arange(n) / SR
        self._add(t, np.sin(2 * np.pi * 1700 * x) * np.exp(-x * 90) * vol)

    def ambient_music(self, dur, root=110.0, vol=1.0, bpm=84, pulse=True):
        chords = [[0, 7, 12, 15], [-4, 3, 8, 12], [-7, 0, 5, 9], [-2, 5, 10, 14]]
        t, bar = 0.0, 0
        step = 4 * 60 / bpm * 1.0
        while t < dur:
            ch = chords[bar % 4]
            for n in ch:
                self.pad(t, root * 2 ** (n / 12), step + 1.5, 0.10 * vol)
            t += step
            bar += 1
        beat = 60 / bpm
        tt = 0.0
        k = 0
        while tt < dur and pulse:
            if k % 2 == 0:
                self.kick(tt, 0.20 * vol)
            self.hat(tt + beat / 2, 0.04 * vol)
            if k % 4 == 3:
                self.pluck(tt + beat / 2, root * 8 * 2 ** (chords[(k // 8) % 4][1] / 12), 0.05 * vol, 0.5)
            tt += beat
            k += 1


def mix_down(voice, music_fn, sfx_fn, total, out_wav):
    n = int(total * SR)
    m = Sfx(total)
    music_fn(m)
    s = Sfx(total)
    sfx_fn(s)
    mus = m.b[:n]
    # duck music under the voice
    v = np.zeros(n, dtype=np.float32)
    v[:len(voice)] = voice[:n]
    env = np.abs(v)
    k = int(0.12 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    env = np.clip(env / 0.12, 0, 1)
    duck = 1 - 0.6 * env
    mus = mus * duck.astype(np.float32)
    mix = v * 1.0 + mus * 0.55 + s.b[:n] * 0.7
    mix = np.tanh(mix * 1.1) / np.tanh(1.1) * 0.85
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def render_video(draw, total, out_mp4, fps_total=None):
    cv = Canvas()
    pipe = FFPipe(out_mp4)
    n = int(total * FPS)
    for f in range(n):
        t = f / FPS
        c = cv.c
        c.set_operator(cairo.OPERATOR_OVER)
        c.set_source_rgb(0, 0, 0)
        c.paint()
        draw(c, t, total)
        pipe.write(cv.frame_bytes())
    pipe.close()


# ---------------- real (recorded) SFX + music ----------------
SP = os.environ.get("WHATIF_ASSETS", r"C:\Users\ANASAI~1\AppData\Local\Temp\claude\924c47ff32f14352\eb67d3b5-da0a-47c7-9225-7b52d0474fda\scratchpad")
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
    for root, _, files in os.walk(os.path.join(SP, "sfx")):
        if sid + ".wav" in files:
            return os.path.join(root, sid + ".wav")
    raise FileNotFoundError(sid)


def real_mix(voice, music_path, music_start, events, total, out_wav, music_gain=0.42, duck=0.55):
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
