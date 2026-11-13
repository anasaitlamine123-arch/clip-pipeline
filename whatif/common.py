import cairo, numpy as np, subprocess, wave, math, random, os

W, H, FPS = 1080, 1920, 30
SR = 44100
FFMPEG = "ffmpeg"


class Canvas:
    def __init__(self):
        self.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.c = cairo.Context(self.s)
        self.c.set_antialias(cairo.ANTIALIAS_BEST)

    def frame_bytes(self):
        self.s.flush()
        return self.s.get_data()


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def hsv(h, s=0.8, v=1.0):
    import colorsys
    return colorsys.hsv_to_rgb(h % 1.0, s, v)


def bg_gradient(c, top, bottom):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bottom)
    c.set_source(g)
    c.paint()


def text(c, s, x, y, size, fill=(1, 1, 1), stroke=(0, 0, 0), sw=12,
         align="center", alpha=1.0, font="Impact"):
    c.save()
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    e = c.text_extents(s)
    x0 = x - e.width / 2 - e.x_bearing if align == "center" else x
    c.move_to(x0, y)
    c.text_path(s)
    if sw:
        c.set_source_rgba(*stroke, alpha)
        c.set_line_width(sw)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
    c.set_source_rgba(*fill, alpha)
    c.fill()
    c.restore()


def text_width(c, s, size, font="Impact"):
    c.save()
    c.select_font_face(font)
    c.set_font_size(size)
    w = c.text_extents(s).width
    c.restore()
    return w


def glow_circle(c, x, y, r, col, alpha=1.0, glow=2.2):
    g = cairo.RadialGradient(x, y, r * 0.2, x, y, r * glow)
    g.add_color_stop_rgba(0, *col, alpha * 0.55)
    g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g)
    c.arc(x, y, r * glow, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(*col, alpha)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.55 * alpha)
    c.arc(x - r * 0.3, y - r * 0.3, r * 0.3, 0, 2 * math.pi)
    c.fill()


def rounded_rect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def ease_out_back(t):
    t = max(0, min(1, t))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


class FFPipe:
    def __init__(self, out):
        self.p = subprocess.Popen(
            [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
             *(["-crf", "24", "-preset", "veryfast"] if os.environ.get("WHATIF_PREVIEW") else ["-crf", "16", "-preset", "medium"]),
             "-pix_fmt", "yuv420p", out],
            stdin=subprocess.PIPE)

    def write(self, b):
        self.p.stdin.write(b)

    def close(self):
        self.p.stdin.close()
        self.p.wait()


# ---------------- audio ----------------
PENTA = [0, 2, 4, 7, 9]  # major pentatonic


def pnote(root_hz, idx):
    octv, k = divmod(idx, 5)
    return root_hz * 2 ** ((PENTA[k] + 12 * octv) / 12)


class Mix:
    def __init__(self, dur):
        self.n = int(dur * SR)
        self.b = np.zeros(self.n, dtype=np.float32)
        self.rng = np.random.default_rng(7)

    def _add(self, t, sig):
        i = int(t * SR)
        if i >= self.n or i < 0:
            return
        j = min(self.n, i + len(sig))
        self.b[i:j] += sig[:j - i].astype(np.float32)

    def bell(self, t, f, vol=0.4, dur=0.6):
        x = np.arange(int(dur * SR)) / SR
        s = (np.sin(2 * np.pi * f * x) * np.exp(-x * 7)
             + 0.4 * np.sin(2 * np.pi * 2 * f * x) * np.exp(-x * 11)
             + 0.15 * np.sin(2 * np.pi * 3.01 * f * x) * np.exp(-x * 18))
        s *= np.minimum(1, x / 0.003)
        self._add(t, s * vol)

    def pluck(self, t, f, vol=0.2, dur=0.45):
        x = np.arange(int(dur * SR)) / SR
        s = (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 6)
        s *= np.minimum(1, x / 0.004)
        self._add(t, s * vol)

    def bass(self, t, f, vol=0.45, dur=0.5):
        x = np.arange(int(dur * SR)) / SR
        s = np.sin(2 * np.pi * f * x) * np.exp(-x * 4)
        s += 0.25 * np.sin(4 * np.pi * f * x) * np.exp(-x * 7)
        s *= np.minimum(1, x / 0.005)
        self._add(t, s * vol)

    def kick(self, t, vol=0.7):
        x = np.arange(int(0.25 * SR)) / SR
        f = 45 + 110 * np.exp(-x * 30)
        ph = 2 * np.pi * np.cumsum(f) / SR
        self._add(t, np.sin(ph) * np.exp(-x * 14) * vol)

    def hat(self, t, vol=0.12):
        x = np.arange(int(0.06 * SR)) / SR
        n = np.diff(self.rng.standard_normal(len(x) + 1))
        self._add(t, n * np.exp(-x * 70) * vol)

    def clap(self, t, vol=0.25):
        x = np.arange(int(0.18 * SR)) / SR
        n = np.diff(self.rng.standard_normal(len(x) + 1))
        self._add(t, n * np.exp(-x * 25) * vol)

    def whoosh(self, t, dur=0.5, vol=0.3, rising=True):
        x = np.arange(int(dur * SR)) / SR
        n = self.rng.standard_normal(len(x))
        k = 40
        n = np.convolve(n, np.ones(k) / k, mode="same")
        env = (x / dur) ** 2 if rising else (1 - x / dur) ** 2
        self._add(t, n * env * vol * 4)

    def chime(self, t, root=523.25, vol=0.4):
        for i, k in enumerate([0, 2, 4, 5, 7]):
            self.bell(t + i * 0.09, root * 2 ** (k / 12 * 1), vol=vol, dur=0.9)

    def music(self, dur, bpm=104, root=220.0, vol=1.0):
        beat = 60 / bpm
        t, bar = 0.0, 0
        prog = [0, 5, 3, 4]  # scale degrees (in semitone offsets below)
        offs = [0, -3, -5, -7]
        while t < dur:
            o = offs[bar % 4]
            for b in range(4):
                tt = t + b * beat
                self.kick(tt, 0.55 * vol)
                if b in (1, 3):
                    self.clap(tt, 0.18 * vol)
                self.hat(tt + beat / 2, 0.10 * vol)
                self.bass(tt, root / 2 * 2 ** (o / 12), 0.35 * vol, beat * 0.9)
            for e in range(8):
                k = [0, 7, 12, 7, 16, 12, 7, 4][e]
                self.pluck(t + e * beat / 2, root * 2 * 2 ** ((o + k) / 12), 0.10 * vol)
            t += 4 * beat
            bar += 1

    def save(self, path, peak=0.89):
        b = self.b
        m = np.max(np.abs(b)) or 1
        b = np.tanh(b / m * 1.4) / np.tanh(1.4) * peak
        pcm = (b * 32767).astype(np.int16)
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())


def mux(video, audio, out):
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", video, "-i", audio,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
