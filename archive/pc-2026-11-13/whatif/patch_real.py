e = open("engine.py", encoding="utf-8").read()
e = e.replace('VOICE = "en-US-AndrewNeural"\nTEMPO = 1.12', 'VOICE = "en-US-AndrewMultilingualNeural"\nTEMPO = 1.08')
e += r'''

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
'''
open("engine.py", "w", encoding="utf-8").write(e)

m = open("moon.py", encoding="utf-8").read()
a = m.index("    def music(m):")
b = m.index("    return voice, draw, music, sfx, total")
new = '''    MUSIC = (os.path.join(SP, "music", "Dark Fog.mp3"), 20.0)

    ev = [
        ("whoosh-medium-medium", T[0], 0.5),
        ("riser-2s-strong", arrive - 0.1, 0.6),
        ("impact-deep-hard", arrive - 0.1, 0.9),
        ("boom-hit-strong", arrive - 0.1, 0.8),
        ("whoosh-fast-hard", T[1], 0.5),
        ("whoosh-medium-hard", T[2], 0.4),
        ("impact-heavy-hard", T[3], 0.7),
        ("bass-rumble-long", T[3] + 0.1, 0.7),
        ("whoosh-slow-hard", T[4] - 0.1, 0.6),
        ("impact-heavy-hard", T[5], 0.6),
        ("riser-4s-strong", t_split - 0.05, 0.55),
        ("cinematic-thunder-big", t_split, 0.9),
        ("boom-drop-strong", t_split, 0.9),
        ("whoosh-slow-hard", t_split + 0.1, 0.5),
        ("shimmer-long-soft", t_earth + 0.2, 0.7),
        ("bass-sub-drop-medium", t_earth, 0.6),
        ("sting-airy-short", total - 2.4, 0.6),
    ]

'''
m = m[:a] + new + m[b:]
m = m.replace("    return voice, draw, music, sfx, total", "    return voice, draw, MUSIC, ev, total")
m = m.replace("    voice, draw, music, sfx, total = build()", "    voice, draw, MUSIC, ev, total = build()")
m = m.replace('    mix_down(voice, music, sfx, total, "moon_audio.wav")', '    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "moon_audio.wav")')
open("moon.py", "w", encoding="utf-8").write(m)

h = open("hole.py", encoding="utf-8").read()
a = h.index("    def music(m):")
b = h.index("    return voice, draw, music, sfx, total")
new = '''    MUSIC = (os.path.join(SP, "music", "Impact Moderato.mp3"), 2.0)

    ev = [("whoosh-medium-medium", T[0], 0.5),
          ("riser-1s-strong", t_jump, 0.6),
          ("impact-heavy-hard", t_jump, 0.8)]
    ev += [("whoosh-fast-hard", tc, 0.55) for tc in cross]
    tk = t_jump + 0.4
    while tk < t_mid - 1.5:
        ev.append(("time-clock", tk, 0.22))
        tk += 3.04
    ev += [("riser-2s-strong", t_mid, 0.6),
           ("boom-hit-strong", t_mid, 0.9),
           ("bass-sub-drop-medium", t_mid, 0.7),
           ("bass-rumble-medium", T[3], 0.5),
           ("reverse-whoosh-medium-strong", t_exit, 0.6),
           ("shimmer-medium-bright", t_exit, 0.7),
           ("tone-ding-high", t_exit, 0.5),
           ("time-stopwatch", t_exit + 0.15, 0.5),
           ("whoosh-medium-medium", t_exit + 1.2, 0.5),
           ("sting-minimal-short", total - 1.9, 0.7)]

'''
h = h[:a] + new + h[b:]
h = h.replace("    return voice, draw, music, sfx, total", "    return voice, draw, MUSIC, ev, total")
h = h.replace("    voice, draw, music, sfx, total = build()", "    voice, draw, MUSIC, ev, total = build()")
h = h.replace('    mix_down(voice, music, sfx, total, "hole_audio.wav")', '    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "hole_audio.wav")')
open("hole.py", "w", encoding="utf-8").write(h)
print("patched")
