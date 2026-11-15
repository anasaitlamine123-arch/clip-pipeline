import sys, wave, numpy as np
sys.path.insert(0, "../../../whatif")
import engine
from engine import SR, _load_audio, _find_sfx
TOTAL = 30.0
N = int(TOTAL * SR)
rng = np.random.default_rng(4)
buf = np.zeros(N, dtype=np.float32)
tt = np.arange(N) / SR

def add(a, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    a = a[: N - i] * gain
    buf[i:i + len(a)] += a.astype(np.float32)

def env_window(t0, t1, fi=0.05, fo=0.3):
    e = np.zeros(N, dtype=np.float32)
    i0, i1 = int(t0 * SR), int(t1 * SR)
    seg = np.ones(i1 - i0, dtype=np.float32)
    f = min(int(fi * SR), len(seg) // 2); g = min(int(fo * SR), len(seg) // 2)
    seg[:f] *= np.linspace(0, 1, f); seg[-g:] *= np.linspace(1, 0, g)
    e[i0:i1] = seg
    return e

# 1. city bed while time still runs (0 -> 1 s), then a hard cut at the stop
noise = rng.standard_normal(N).astype(np.float32)
lp = np.convolve(noise, np.ones(40) / 40, mode="same")  # crude low-pass
bed = lp * 0.12 * env_window(0.0, engine.STOP_T if hasattr(engine, "STOP_T") else 1.0, 0.05, 0.02)
buf += bed

# 2. the stop: time-clock at 1.0 s
clk = _load_audio(_find_sfx("time-clock"))
add(clk, 1.0, 0.55)

# 3. frozen-world drone under the voice (very quiet), with a slow swell
drone = (np.sin(2 * np.pi * 52 * tt) * 0.6 + np.sin(2 * np.pi * 78 * tt) * 0.3) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * tt))
buf += drone.astype(np.float32) * 0.035 * env_window(1.0, 27.5, 1.2, 2.2)

# 4. footsteps: a footstep is a short low thump plus filtered noise
def step(gain=1.0, dur=0.11, f0=85):
    n = int(dur * SR); x = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (f0 * np.exp(-x * 25)) * x) * np.exp(-x * 38)
    nz = rng.standard_normal(n) * np.exp(-x * 60) * 0.5
    return ((thump + nz) * gain).astype(np.float32)

# his steps: one at 13.0, then closing in, accelerating
t = 13.0; add(step(0.5), t)
t = 13.7
while t < 20.5:
    add(step(0.9), t, 1.0)
    t += max(0.28, 0.6 - (t - 13.7) * 0.07)
# your own steps while running (14.6 -> 20.3)
t = 14.6
while t < 20.3:
    add(step(0.6, f0=110), t, 0.9)
    t += 0.33
# breath while running
br = (rng.standard_normal(N).astype(np.float32) * 0.5)
brf = np.convolve(br, np.ones(90) / 90, mode="same")
buf += brf * 0.06 * env_window(14.6, 20.3, 0.4, 0.6)

# 5. the reveal: short silence, then a brief impact
impact = _load_audio(_find_sfx("impact-deep-hard"))
add(impact, 24.25, 0.22)

# 6. voice on top (already in engine timing: starts at 0.35 s)
with wave.open("voice.wav", "rb") as w:
    v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
add(v, 0.0, 1.0)

buf = buf / max(1.0, float(np.abs(buf).max()) / 0.8)
with wave.open("mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((buf * 32767).astype(np.int16).tobytes())
print("mix ok", round(len(buf) / SR, 2), "s, peak", round(float(np.abs(buf).max()), 3))
