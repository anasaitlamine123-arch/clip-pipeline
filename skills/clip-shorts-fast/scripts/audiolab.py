"""Small numpy synth + mixing toolkit used to make original SFX and music beds.

Everything here is generated from scratch (no samples, no third-party audio), so it is
free to use. Run make_audio.py to build the assets, render_shorts.py to mix them.
"""
import math
import wave

import numpy as np

SR = 44100
_RNG = np.random.default_rng(20241107)


# ----------------------------------------------------------------------------- basics
def dbv(x):
    return 10.0 ** (x / 20.0)


def to_db(x):
    return 20.0 * math.log10(max(x, 1e-9))


def st(x):
    x = np.asarray(x, dtype=np.float64)
    return np.stack([x, x], 1) if x.ndim == 1 else x


def peak(x):
    return float(np.max(np.abs(x))) if len(x) else 0.0


def norm(x, level=0.9):
    p = peak(x)
    return x * (level / p) if p > 0 else x


def write_wav(path, x):
    x = st(x)
    pcm = (np.clip(x, -1.0, 1.0) * 32767.0).round().astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def read_wav(path):
    with wave.open(path, 'rb') as w:
        n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(n)
    assert sw == 2 and sr == SR, (sw, sr)
    a = np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768.0
    a = a.reshape(-1, ch)
    return np.repeat(a, 2, axis=1) if ch == 1 else a


def pan(x, p):
    """Equal-power pan, p in [-1, 1]; centre keeps unity gain per channel."""
    ang = (p + 1.0) * math.pi / 4.0
    l, r = math.cos(ang) * math.sqrt(2), math.sin(ang) * math.sqrt(2)
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 2:
        return np.stack([x[:, 0] * l, x[:, 1] * r], 1)
    return np.stack([x * l, x * r], 1)


def fade_tail(x, d):
    n = int(d * SR)
    if n <= 0 or len(x) < n:
        return x
    x = np.array(x, dtype=np.float64)
    ramp = np.linspace(1.0, 0.0, n)
    if x.ndim == 2:
        ramp = ramp[:, None]
    x[-n:] *= ramp
    return x


def fade_head(x, d):
    n = int(d * SR)
    if n <= 0 or len(x) < n:
        return x
    x = np.array(x, dtype=np.float64)
    ramp = np.linspace(0.0, 1.0, n)
    if x.ndim == 2:
        ramp = ramp[:, None]
    x[:n] *= ramp
    return x


def sat(x, drive=2.0):
    return np.tanh(drive * x) / np.tanh(drive)


# ----------------------------------------------------------------------------- filters
def _spec(x, gain):
    x = np.asarray(x, dtype=np.float64)
    n = x.shape[0]
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    g = gain(f)
    if x.ndim == 2:
        g = g[:, None]
    return np.fft.irfft(X * g, n, axis=0)


def lp(x, fc, order=2):
    return _spec(x, lambda f: 1.0 / np.sqrt(1.0 + (f / fc) ** (2 * order)))


def hp(x, fc, order=2):
    return _spec(x, lambda f: 1.0 / np.sqrt(1.0 + (fc / np.maximum(f, 1e-3)) ** (2 * order)))


def bp(x, lo, hi, order=2):
    return hp(lp(x, hi, order), lo, order)


def noise(n, color='white', rng=None):
    r = rng if rng is not None else _RNG
    x = r.standard_normal(n)
    if color == 'white':
        return x
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    f[0] = f[1] if len(f) > 1 else 1.0
    if color == 'pink':
        X = X / np.sqrt(f)
    elif color == 'brown':
        X = X / f
    y = np.fft.irfft(X, n)
    return y / (np.std(y) + 1e-12)


def sweep_noise(dur, f0, f1, bw_oct=0.8, color='white', win=2048, hop=512, rng=None, low_cut=140.0):
    """Noise through a band-pass whose centre glides f0 -> f1 (the core of a real-sounding whoosh/riser).
    The band is Gaussian on a log-frequency axis so nothing leaks into the sub-bass."""
    n = int(dur * SR)
    x = noise(n + win, color, rng)
    w = np.hanning(win)
    fr = np.fft.rfftfreq(win, 1.0 / SR)
    lf = np.log2(np.maximum(fr, 1.0))
    out = np.zeros(n + win)
    nrm = np.zeros(n + win)
    for s in range(0, n, hop):
        fc = f0 * (f1 / f0) ** (s / max(n, 1))
        g = np.exp(-0.5 * ((lf - math.log2(fc)) / bw_oct) ** 2)
        seg = x[s:s + win] * w
        y = np.fft.irfft(np.fft.rfft(seg) * g, win) * w
        out[s:s + win] += y
        nrm[s:s + win] += w * w
    out = out[:n] / np.maximum(nrm[:n], 1e-3)
    out = hp(out, low_cut, 2)
    return out / (np.std(out) + 1e-12)


# ----------------------------------------------------------------------------- space
def make_ir(rt60, predelay=0.012, bright=7000.0, dark=1500.0, seed=3):
    r = np.random.default_rng(seed)
    n = int((rt60 + predelay) * SR)
    t = np.arange(n) / SR
    env = np.exp(-6.91 * np.maximum(t - predelay, 0.0) / rt60)
    env[t < predelay] = 0.0
    mix = np.clip(t / (rt60 * 0.6), 0, 1)
    chans = []
    for _ in range(2):
        x = r.standard_normal(n) * env
        chans.append(lp(x, bright) * (1 - mix) + lp(x, dark) * mix)
    ir = np.stack(chans, 1)
    ir /= np.sqrt(np.sum(ir ** 2, axis=0)).max()
    return ir


def fftconv(x, ir):
    x2 = st(x)
    n = len(x2) + len(ir) - 1
    nf = 1 << (n - 1).bit_length()
    out = np.zeros((n, 2))
    for c in range(2):
        out[:, c] = np.fft.irfft(np.fft.rfft(x2[:, c], nf) * np.fft.rfft(ir[:, c], nf), nf)[:n]
    return out


def reverb(x, rt60=1.0, wet=0.25, predelay=0.012, bright=7000.0, dark=1500.0, seed=3):
    dry = st(x)
    w = fftconv(dry, make_ir(rt60, predelay, bright, dark, seed)) * wet
    w[:len(dry)] += dry
    return w


# ----------------------------------------------------------------------------- one-shot SFX
def _t(n):
    return np.arange(n) / SR


def sfx_whoosh(dur=0.7, up=True, seed=11):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    f0, f1 = (320, 6800) if up else (6800, 320)
    left = sweep_noise(dur, f0, f1, bw_oct=0.8, color='pink', rng=r)
    right = sweep_noise(dur, f0 * 1.05, f1 * 0.96, bw_oct=0.8, color='pink', rng=r)
    x = _t(n) / dur
    env = (np.clip(x, 0, 1) ** 1.7) * ((1 - np.clip(x, 0, 1)) ** 1.15)
    env /= env.max()
    rumble = bp(noise(n, 'brown', r), 90, 260) * 0.12 * env
    sig = np.stack([left * env + rumble, right * env + rumble], 1)
    sig = reverb(sig, rt60=0.55, wet=0.22, bright=6000, dark=1200, seed=seed)
    return norm(fade_tail(sig, 0.04), 0.85)


def sfx_boom(dur=1.9, depth=1.0, seed=21):
    n = int(dur * SR)
    t = _t(n)
    r = np.random.default_rng(seed)
    sub = np.sin(2 * np.pi * np.cumsum(36 + 92 * np.exp(-t / 0.055)) / SR) * np.exp(-t / 0.5) * np.minimum(1, t / 0.002)
    body = np.sin(2 * np.pi * np.cumsum(80 + 190 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.16) * 1.0
    thump = bp(noise(n, 'white', r), 90, 700) * np.exp(-t / 0.06) * 1.1
    crack = bp(noise(n, 'white', r), 400, 3500) * np.exp(-t / 0.035) * 0.8
    snap = hp(lp(noise(n, 'white', r), 7500), 1100) * np.exp(-t / 0.006) * 0.4
    x = sat(0.55 * depth * sub + body + thump + crack + snap, 1.9)
    x = fade_tail(lp(x, 9000), 0.3)
    sig = reverb(x, rt60=1.15, wet=0.3, bright=4500, dark=700, seed=seed)
    return norm(fade_tail(sig, 0.08), 0.92)


def sfx_hit(dur=0.55, seed=31):
    n = int(dur * SR)
    t = _t(n)
    r = np.random.default_rng(seed)
    body = np.sin(2 * np.pi * np.cumsum(62 + 170 * np.exp(-t / 0.028)) / SR) * np.exp(-t / 0.12) * np.minimum(1, t / 0.001)
    crack = bp(noise(n, 'white', r), 500, 4000) * np.exp(-t / 0.02) * 0.9
    snap = hp(lp(noise(n, 'white', r), 6000), 900) * np.exp(-t / 0.012) * 0.5
    x = fade_tail(sat(0.8 * body + crack + snap, 2.0), 0.15)
    sig = reverb(x, rt60=0.45, wet=0.18, bright=5000, dark=900, seed=seed)
    return norm(fade_tail(sig, 0.05), 0.9)


def sfx_riser(dur=2.4, seed=41):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = _t(n)
    x = t / dur
    air = sweep_noise(dur, 300, 6500, bw_oct=1.0, color='pink', rng=r)
    glass = sweep_noise(dur, 600, 8500, bw_oct=0.45, color='white', rng=r) * 0.22
    f = 170 * 2 ** (2.2 * x)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = sum(np.sin(k * ph + 0.3 * k) / k for k in range(1, 6)) + 0.6 * sum(np.sin(k * ph * 1.006) / k for k in range(1, 5))
    tone = lp(tone, 3200) * 0.5
    env = x ** 2.3
    sig = (air + glass + tone) * env
    sig = np.stack([sig, np.roll(sig, 31)], 1)
    sig = reverb(sig, rt60=0.7, wet=0.2, seed=seed)
    sig = sig[:n]
    return norm(fade_tail(sig, 0.012), 0.8)


def sfx_bell(freq=1568.0, dur=1.6, seed=51):
    n = int(dur * SR)
    t = _t(n)
    r = np.random.default_rng(seed)
    parts = [(1.0, 1.0, 0.9), (2.0, 0.45, 0.5), (2.76, 0.32, 0.38), (5.4, 0.12, 0.2), (8.93, 0.06, 0.1)]
    x = sum(a * np.sin(2 * np.pi * freq * rt * t) * np.exp(-t / (tau * dur)) for rt, a, tau in parts)
    x *= np.minimum(1, t / 0.0012)
    x += hp(noise(n, 'white', r), 3500) * np.exp(-t / 0.0025) * 0.12
    x = fade_tail(x, 0.4)
    sig = reverb(x, rt60=1.3, wet=0.3, bright=8000, dark=2500, seed=seed)
    return norm(fade_tail(sig, 0.1), 0.8)


# ----------------------------------------------------------------------------- drum + instrument voices
def kick(dur=0.55, f0=170.0, f1=50.0, tf=0.035, tau=0.24, click=0.25, drive=2.2):
    n = int(dur * SR)
    t = _t(n)
    body = np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / tf)) / SR) * np.exp(-t / tau) * np.minimum(1, t / 0.0008)
    c = hp(noise(n), 1500) * np.exp(-t / 0.005) * click
    return fade_tail(sat(body + c, drive), 0.02)


def snare(dur=0.36, tone=185.0):
    n = int(dur * SR)
    t = _t(n)
    nz = bp(noise(n), 1800, 9000) * np.exp(-t / 0.085)
    low = bp(noise(n), 400, 1200) * np.exp(-t / 0.05) * 0.35
    tn = np.sin(2 * np.pi * np.cumsum(tone * (1 + 0.35 * np.exp(-t / 0.018))) / SR) * np.exp(-t / 0.06) * 0.55
    return fade_tail(sat(0.85 * nz + low + tn, 1.6), 0.02)


def clap(dur=0.42):
    n = int(dur * SR)
    y = np.zeros(n)
    for k, off in enumerate([0.0, 0.010, 0.021, 0.034]):
        i = int(off * SR)
        m = n - i
        y[i:] += bp(noise(m), 900, 4500) * np.exp(-np.arange(m) / SR / (0.004 if k < 3 else 0.07)) * (0.7 if k < 3 else 1.0)
    return fade_tail(sat(y, 1.4), 0.02)


def hat(open_=False):
    n = int((0.42 if open_ else 0.11) * SR)
    t = _t(n)
    tau = 0.13 if open_ else 0.02
    met = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (205.3, 304.4, 369.6, 522.7, 540.0, 800.0)) / 6.0
    y = (hp(noise(n), 7500, 3) * 0.8 + hp(met, 6000, 3) * 0.55) * np.exp(-t / tau)
    return fade_tail(y, 0.01)


def shaker():
    n = int(0.09 * SR)
    t = _t(n)
    return bp(noise(n), 5000, 11000) * np.minimum(1, t / 0.012) * np.exp(-t / 0.035)


def sub808(freq, dur, tau=None, drive=2.0):
    n = int(dur * SR)
    t = _t(n)
    f = freq * (1 + 0.5 * np.exp(-t / 0.018))
    e = np.minimum(1, t / 0.003) * np.exp(-t / (tau or dur * 0.55))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * e
    return fade_tail(sat(y, drive), 0.03)


def rhodes(freq, dur, vel=1.0, seed=0):
    tail = 0.35
    n = int((dur + tail) * SR)
    t = _t(n)
    amp = np.minimum(1, t / 0.002) * np.exp(-t / 1.1)
    idx = 1.6 * np.exp(-t / 0.22) + 0.18
    ph = 2 * np.pi * freq * t
    car = np.sin(ph + idx * np.sin(ph))
    tine = 0.16 * np.sin(2 * np.pi * freq * 6.9 * t + 0.4) * np.exp(-t / 0.05) + 0.06 * np.sin(2 * np.pi * freq * 13.8 * t) * np.exp(-t / 0.03)
    gate = np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.09))
    trem = 1 + 0.06 * np.sin(2 * np.pi * 4.6 * t + seed)
    return (car + tine) * amp * gate * trem * vel


def pluck(freq, dur=0.5):
    n = int(dur * SR)
    t = _t(n)
    y = np.zeros(n)
    for k in range(1, 10):
        if freq * k > 9000:
            break
        y += (1.0 / k ** 1.15) * np.sin(2 * np.pi * freq * k * t + 0.3 * k) * np.exp(-t / (0.26 / k ** 0.7))
    return fade_tail(y * np.minimum(1, t / 0.001), 0.01)


def bell_note(freq, dur=1.0):
    n = int(dur * SR)
    t = _t(n)
    parts = [(1.0, 1.0, 0.8), (2.0, 0.4, 0.45), (2.76, 0.25, 0.3), (5.4, 0.08, 0.12)]
    y = sum(a * np.sin(2 * np.pi * freq * rt * t) * np.exp(-t / (tau * dur)) for rt, a, tau in parts)
    return fade_tail(y * np.minimum(1, t / 0.001), 0.02)


def pad(freqs, dur, attack=0.4, release=0.6, bright=1800.0):
    n = int((dur + release) * SR)
    t = _t(n)
    y = np.zeros(n)
    for f in freqs:
        for det in (-0.0035, 0.0, 0.0035):
            ff = f * (1 + det)
            for k in range(1, 9):
                if ff * k < 8000:
                    y += np.sin(2 * np.pi * ff * k * t + 0.7 * k) / k ** 1.3
    gate = np.minimum(1, t / attack) * np.where(t < dur, 1.0, np.exp(-(t - dur) / (release * 0.35)))
    return lp(y * gate, bright)


def stab(freqs, dur=0.22):
    n = int(dur * SR)
    t = _t(n)
    y = np.zeros(n)
    for f in freqs:
        for det in (-0.006, -0.002, 0.0, 0.002, 0.006):
            ff = f * (1 + det)
            for k in range(1, 12):
                if ff * k < 9000:
                    y += np.sin(2 * np.pi * ff * k * t + 0.9 * k) / k
    env = np.minimum(1, t / 0.004) * np.exp(-t / 0.09)
    return lp(fade_tail(y * env, 0.02), 3600)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12.0)


# ----------------------------------------------------------------------------- song sequencer
class Song:
    LAYERS = ('drums', 'bass', 'chords', 'lead', 'fx')

    def __init__(self, dur, tail=2.5):
        self.dur = dur
        self.n = int((dur + tail) * SR)
        self.l = {k: np.zeros((self.n, 2)) for k in self.LAYERS}
        self.kicks = []

    def put(self, layer, sig, t, gain=1.0, p=0.0):
        i = int(round(t * SR))
        if i >= self.n or i < 0:
            return
        s = pan(sig, p) * gain
        m = min(len(s), self.n - i)
        self.l[layer][i:i + m] += s[:m]

    def duck(self, layers=('bass', 'chords', 'lead'), depth=0.4, rel=0.2):
        env = np.ones(self.n)
        for tk in self.kicks:
            i = int(tk * SR)
            if i >= self.n:
                continue
            m = min(int(rel * 5 * SR), self.n - i)
            seg = 1 - depth * np.exp(-np.arange(m) / SR / rel) * np.minimum(1, np.arange(m) / (0.004 * SR))
            env[i:i + m] = np.minimum(env[i:i + m], seg)
        for k in layers:
            self.l[k] *= env[:, None]

    def render(self, gains, sends=None, master_lp=14000.0, drive=1.25, fade=0.5, air=0.0):
        out = np.zeros((self.n, 2))
        for k, g in gains.items():
            sig = self.l[k]
            if sends and k in sends:
                rt, wet = sends[k]
                sig = reverb(sig, rt60=rt, wet=wet)[:self.n]
            out += sig * g
        out = hp(out, 28.0)
        out = lp(out, master_lp)
        if air:
            out = out + air * hp(out, 2500.0, 2)
        out = sat(out * 0.9, drive)
        out = out[:int(self.dur * SR)]
        out = fade_tail(out, fade)
        return norm(out, 0.9)


def steps(bpm, swing=0.0):
    step = 60.0 / bpm / 4.0

    def tm(i):
        return i * step + (swing * step if (i % 2 == 1) else 0.0)

    return step, tm


# ----------------------------------------------------------------------------- the three beds
def song_lofi(dur, bpm=84, swing=0.16):
    """Warm, slow Rhodes + dusty drums. Relaxed and a bit funny, good under 'he fell asleep'."""
    step, tm = steps(bpm, swing)
    bar = 16 * step
    S = Song(dur)
    chords = [[48, 52, 55, 59, 62], [45, 48, 52, 55, 59], [50, 53, 57, 60, 64], [43, 53, 59, 64, 69]]
    roots = [36, 33, 38, 31]
    K, SN, CL, HH, HO, SH = kick(tau=0.16, f0=150), snare(), clap(), hat(), hat(True), shaker()
    nb = int((dur + 1.0) / bar) + 1
    for b in range(nb):
        t0 = b * bar
        ch, rt = chords[b % 4], roots[b % 4]
        for j, m in enumerate(ch):
            for side, det in ((-0.4, -3), (0.4, 3)):
                S.put('chords', rhodes(hz(m) * 2 ** (det / 1200), 7 * step, 0.5, seed=j + b), t0 + 0.008 * j, 0.5, side)
        for j, m in enumerate(ch[1:]):
            S.put('chords', rhodes(hz(m), 4 * step, 0.35, seed=j), t0 + tm(10) + 0.006 * j, 0.4, 0.0)
        S.put('bass', sub808(hz(rt), 6.5 * step, drive=1.7), t0, 0.9)
        S.put('bass', sub808(hz(rt + (7 if b % 2 else 0)), 3 * step, drive=1.7), t0 + tm(10), 0.7)
        kicks = [0, 10] + ([6] if b % 2 else [])
        if b >= 1:
            for i in kicks:
                S.put('drums', K, t0 + tm(i), 1.0)
                S.kicks.append(t0 + tm(i))
        for i in (4, 12):
            S.put('drums', SN, t0 + tm(i), 0.5)
            S.put('drums', CL, t0 + tm(i), 0.5, 0.1)
        for i in range(0, 16, 2):
            S.put('drums', HH, t0 + tm(i), 0.26 if i % 4 else 0.36, -0.25)
        S.put('drums', HO, t0 + tm(14), 0.16, 0.3)
        for i in range(1, 16, 2):
            S.put('drums', SH, t0 + tm(i), 0.1, 0.35)
    # vinyl dust
    n = S.n
    dust = np.zeros(n)
    idx = _RNG.integers(0, n, int(n / SR * 9))
    dust[idx] = _RNG.standard_normal(len(idx)) * 0.5
    S.l['fx'] += st(hp(lp(dust, 9000), 800)) * 0.4 + st(lp(noise(n, 'pink'), 6000)) * 0.004
    S.duck(depth=0.3, rel=0.2)
    return S.render({'drums': 0.8, 'bass': 0.38, 'chords': 0.95, 'lead': 0.0, 'fx': 0.35},
                    sends={'chords': (1.7, 0.25), 'drums': (0.35, 0.1)}, master_lp=9500.0, drive=1.35, air=0.3)


def song_trap(dur, bpm=96):
    """Bouncy minor-key trap bounce with 808s and a bell hook. For the funny 'Drake pulled up' story."""
    step, tm = steps(bpm, 0.0)
    bar = 16 * step
    S = Song(dur)
    prog = [([57, 60, 64], 33), ([53, 57, 60], 29), ([55, 60, 64], 36), ([55, 59, 62], 31)]
    K, CL, SNG, HH, HO = kick(tau=0.2, f0=140), clap(), snare(tone=200), hat(), hat(True)
    mel = {0: 76, 2: 74, 4: 72, 6: 74, 8: 76, 10: 79, 12: 76, 14: 74}
    nb = int((dur + 1.0) / bar) + 1
    for b in range(nb):
        t0 = b * bar
        ch, rt = prog[b % 4]
        S.put('chords', pad([hz(m) for m in ch], bar * 0.95, attack=0.25, release=0.5, bright=1400.0), t0, 0.28)
        S.put('bass', sub808(hz(rt), 12 * step, tau=0.9, drive=2.2), t0, 1.0)
        S.put('bass', sub808(hz(rt), 4 * step, drive=2.2), t0 + tm(11), 0.8)
        for i in (0, 7, 10):
            S.put('drums', K, t0 + tm(i), 1.0 if i == 0 else 0.8)
            S.kicks.append(t0 + tm(i))
        S.put('drums', CL, t0 + tm(8), 0.85, 0.05)
        S.put('drums', SNG, t0 + tm(8), 0.28)
        S.put('drums', SNG, t0 + tm(15), 0.1)
        for i in range(0, 16, 2):
            S.put('drums', HH, t0 + tm(i), 0.26 if i % 4 else 0.38, -0.2)
        if b % 2:
            for i in (13, 14, 15):
                S.put('drums', HH, t0 + tm(i), 0.2, 0.2)
        S.put('drums', HO, t0 + tm(6), 0.16, 0.25)
        for i, m in mel.items():
            if (b + i // 2) % 5 == 4:
                continue
            S.put('lead', bell_note(hz(m), 0.9), t0 + tm(i), 0.2, -0.3 + 0.05 * i / 2)
    S.duck(depth=0.4, rel=0.22)
    return S.render({'drums': 0.9, 'bass': 0.4, 'chords': 0.95, 'lead': 1.1, 'fx': 0.0},
                    sends={'chords': (1.4, 0.2), 'lead': (1.2, 0.3), 'drums': (0.3, 0.08)}, master_lp=12000.0, drive=1.3, air=0.7)


def song_edm(dur, bpm=128, drop=2.55):
    """Build -> drop. The drop lands on `drop` seconds so it can hit exactly on 'OH MY GOD'."""
    beat = 60.0 / bpm
    bar = 4 * beat
    S = Song(dur)
    prog = [([57, 60, 64, 69], 33), ([53, 57, 60, 65], 29), ([55, 60, 64, 67], 36), ([55, 59, 62, 67], 31)]
    K, CL, SN, HH, HO = kick(tau=0.18, f0=165), clap(), snare(tone=210), hat(), hat(True)
    # build: swelling pad, heartbeat, snare roll
    S.put('chords', pad([hz(57), hz(60), hz(64), hz(69)], drop - 0.02, attack=drop * 0.9, release=0.1, bright=2600.0), 0.0, 0.5)
    for k in range(5, 0, -1):
        tk = drop - k * beat
        if tk >= 0:
            S.put('drums', K, tk, 0.35 + 0.1 * (5 - k))
    roll = []
    t = drop - 0.9
    gap = 0.2
    while t < drop - 0.02:
        roll.append(t)
        t += gap
        gap = max(gap * 0.72, 0.045)
    for j, tr in enumerate(roll):
        S.put('drums', SN, tr, 0.2 + 0.5 * j / max(len(roll) - 1, 1))
    # drop
    nb = int((dur - drop) / bar) + 2
    for b in range(nb):
        t0 = drop + b * bar
        ch, rt = prog[b % 4]
        for j in range(4):
            S.put('drums', K, t0 + j * beat, 1.0)
            S.kicks.append(t0 + j * beat)
        for j in (1, 3):
            S.put('drums', CL, t0 + j * beat, 0.8, 0.05)
        for i in range(16):
            S.put('drums', HO if i % 4 == 2 else HH, t0 + i * beat / 4, (0.26 if i % 4 == 2 else 0.16 + 0.06 * (i % 2 == 0)), 0.2 * (-1) ** i)
        for j in range(4):
            S.put('bass', sub808(hz(rt), 0.9 * beat * 0.5, drive=2.0), t0 + (j + 0.5) * beat, 0.9)
        for i in (3, 10):
            S.put('lead', stab([hz(m) for m in ch[:3]], 0.2), t0 + i * beat / 4, 0.32, 0.0)
        for i in range(0, 16):
            m = ch[(i * 3) % len(ch)] + 12
            S.put('lead', pluck(hz(m), 0.16), t0 + i * beat / 4, 0.16, -0.4 if i % 2 else 0.4)
    S.duck(depth=0.5, rel=0.16)
    return S.render({'drums': 0.9, 'bass': 0.42, 'chords': 0.7, 'lead': 0.8, 'fx': 0.0},
                    sends={'chords': (1.2, 0.15), 'lead': (0.9, 0.18), 'drums': (0.3, 0.07)}, master_lp=15000.0, drive=1.25, fade=0.4, air=0.7)
