"""What if Earth lost its magnetic field? (narrated, code-rendered). Run from jobs/<job>/short-03/:
python ../../../whatif/s_magnetic_field_03.py [--dry] [--frames 0,3,...]
The uT counter (50 > 40 > 25 > 0) is an illustration, labelled as such on screen; it is not a forecast."""
import sys, math, random
from engine import *
import engine

engine.TEMPO = 1.14  # brief 1.18 gave 20.5 s for a 22 s target (longer than the brief value: the target prevails)
VOICE_ = "en-US-AndrewMultilingualNeural"
LINES = [
    "What if Earth lost its magnetic field?",
    "At the surface, the field is about 25 to 65 microteslas.",
    "The Sun constantly sends out a stream of charged particles.",
    "Our field deflects most of it around the planet.",
    "Without it, that wind could hit the air directly.",  # brief says "would"; hypothetical -> "could"
    "Mars might have lost much of its air this way.",
    "Would you notice? Comment below.",
]
GAPS = [0.2, 0.2, 0.2, 0.2, 0.2, 1.0, 0.1]  # v2: +0.8 s pause before the question (22 s target)
YEL, WHT, BLU, ORG, RED = (1, 0.88, 0.15), (1, 1, 1), (0.55, 0.8, 1), (1, 0.58, 0.15), (1, 0.3, 0.3)
CAP = {"magnetic": BLU, "field": BLU, "wind": ORG}  # caption words that get a colour
EX, EY, RE, RATM, RMAX, RM = 520, 1010, 135, 152, 310, 130  # Earth centre, radii (planet, air, bubble), Mars
rng = random.Random(7)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.4), rng.uniform(0, 6), rng.uniform(4, 14)) for _ in range(150)]
WIND = [(rng.choice((-1, 1)) * rng.uniform(28, 540), rng.random(), rng.uniform(0.8, 1.2), rng.uniform(4, 8)) for _ in range(75)]
LAND = [(rng.uniform(0, 320), rng.uniform(-70, 70), rng.uniform(25, 50)) for _ in range(6)]
STRIP = [(rng.choice((-1, 1)) * rng.uniform(1.1, 2.0), rng.random()) for _ in range(40)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def mix(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def big(c, s, x, y, size, fill, t, t0, a=1.0):  # text with a pop at t0
    k = 1 + 0.2 * max(0.0, 1 - (t - t0) / 0.18)
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    text(c, s, 0, 0, size, fill=fill, sw=size * 0.14, alpha=a)
    c.restore()


def caps(c, chunks, t):  # like draw_caption2, but with a colour per key word
    cur = None
    for ch in chunks:
        if ch[0][1] - 0.02 <= t <= ch[-1][2] + 0.12:
            cur = ch
    if cur is None:
        return
    size = 88
    c.save()
    c.select_font_face("Impact")
    c.set_font_size(size)
    wd = [c.text_extents(w[0].upper()).x_advance for w in cur]
    c.restore()
    sp = size * 0.36
    tot = sum(wd) + sp * (len(cur) - 1)
    sc = min(1.0, 800 / tot)
    ap = min(1.0, (t - (cur[0][1] - 0.02)) / 0.08)
    x = 520 - tot * sc / 2
    for w, d in zip(cur, wd):
        key = w[0].lower().strip(".,?!:;'\"")
        age = t - w[1]
        pop = 1 + 0.14 * math.sin(age / 0.16 * math.pi) if key in CAP and 0 <= age < 0.16 else 1.0
        c.save()
        c.translate(x + d * sc / 2, 1390)
        s = sc * pop * (0.94 + 0.06 * ap)
        c.scale(s, s)
        text(c, w[0].upper(), 0, 0, size, fill=CAP.get(key, WHT), stroke=(0.05, 0.03, 0.1), sw=size * 0.14, alpha=ap)
        c.restore()
        x += (d + sp) * sc


def push(px, py, pl):
    """Wind particle vs one planet (x, y, bubble radius, air radius, shield up?). Returns (x, y, flash):
    flash 0 = free particle; >0 = it hit the air (flash strength, particle not drawn)."""
    x, y, rb, ra, shield = pl
    dx, dy = px - x, py - y
    if shield:  # flows around the bubble: squashed on the Sun side, long tail on the night side
        sx = max(0.75, ra / rb) if dx > 0 else 1.25
        r = math.hypot(dx / sx, dy)
        if r < rb:
            k = rb / max(r, 1e-6)
            return x + dx * k, y + dy * k, 0.0
        return px, py, 0.0
    r = math.hypot(dx, dy)
    if r < ra:
        k = ra / max(r, 1e-6)
        return x + dx * k, y + dy * k, max(0.001, 1 - (ra - r) / 45) if dx > 0 else 0.001  # flash on the Sun side only
    return px, py, 0.0


def field(c, ex, ey, rb, f, t):  # bubble + dipole field lines, dashes thin out as the field fades
    if f <= 0.01:
        return
    sr = max(0.75, RATM / rb)
    c.save()
    c.translate(ex, ey)
    c.save()
    c.scale(sr, 1)
    c.arc(0, 0, rb, -math.pi / 2, math.pi / 2)
    c.restore()
    c.save()
    c.scale(1.25, 1)
    c.arc(0, 0, rb, math.pi / 2, 3 * math.pi / 2)
    c.restore()
    c.close_path()
    c.set_source_rgba(0.4, 0.7, 1, 0.12 * f)
    c.fill_preserve()
    c.set_source_rgba(0.55, 0.82, 1, 0.9 * f)
    c.set_line_width(7)
    c.stroke()
    for k in range(3):
        L = rb * (0.45 + 0.22 * k)
        for side, sx in ((1, sr), (-1, 1.25)):
            for i in range(41):
                th = math.pi * i / 40
                (c.move_to if i == 0 else c.line_to)(side * sx * L * math.sin(th) ** 3, -L * math.sin(th) ** 2 * math.cos(th))
            c.set_source_rgba(0.55, 0.85, 1, 0.65 * math.sqrt(f))
            c.set_line_width(4)
            c.set_dash([30 * f + 2, 22 + (1 - f) * 70], -t * 90)
            c.stroke()
    c.set_dash([])
    c.restore()


def earth(c, ex, ey, t, f):
    gl = cairo.RadialGradient(ex - 40, ey - 40, 15, ex, ey, RE)
    gl.add_color_stop_rgb(0, 0.35, 0.65, 0.95)
    gl.add_color_stop_rgb(1, 0.05, 0.2, 0.5)
    c.save()
    c.arc(ex, ey, RE, 0, 2 * math.pi)
    c.clip_preserve()
    c.set_source(gl)
    c.fill()
    c.set_source_rgba(0.2, 0.6, 0.3, 0.9)
    for (bx, by, bs) in LAND:
        c.save()
        c.translate(ex - 160 + (bx + t * 30) % 320, ey + by)
        c.scale(1.5, 0.8)
        c.arc(0, 0, bs, 0, 2 * math.pi)
        c.fill()
        c.restore()
    c.restore()
    c.set_source_rgba(*mix(BLU, ORG, 1 - f), 0.9)  # the thin air shell turns orange once wind hits it
    c.set_line_width(12)
    c.arc(ex, ey, RE + 8, 0, 2 * math.pi)
    c.stroke()


def mars(c, ex, ey, t):
    gl = cairo.RadialGradient(ex - 30, ey - 30, 10, ex, ey, RM)
    gl.add_color_stop_rgb(0, 0.9, 0.5, 0.3)
    gl.add_color_stop_rgb(1, 0.45, 0.15, 0.08)
    c.save()
    c.arc(ex, ey, RM, 0, 2 * math.pi)
    c.clip_preserve()
    c.set_source(gl)
    c.fill()
    c.set_source_rgba(0.3, 0.1, 0.05, 0.5)
    for (bx, by, bs) in LAND[:4]:
        c.save()
        c.translate(ex - 130 + (bx + t * 24) % 260, ey + by * 0.8)
        c.scale(1.4, 0.7)
        c.arc(0, 0, bs * 0.7, 0, 2 * math.pi)
        c.fill()
        c.restore()
    c.restore()
    c.set_source_rgba(1, 0.7, 0.5, 0.28 * (0.75 + 0.25 * math.sin(t * 7)))  # very thin air halo
    c.set_line_width(6)
    c.arc(ex, ey, RM + 9, 0, 2 * math.pi)
    c.stroke()
    for ang, ph in STRIP:  # air being blown off the limb, away from the Sun
        age = (t * 0.8 + ph) % 1
        c.set_source_rgba(1, 0.75, 0.55, 0.7 * (1 - age))
        c.arc(ex + RM * math.cos(ang) - age * 320, ey + RM * math.sin(ang) * (1 + 0.3 * age), 4.5, 0, 2 * math.pi)
        c.fill()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, voice=VOICE_)
    chunks = []
    for i, ww in enumerate(WORDS):
        cs = phrase_chunks(ww)
        if i == 6:  # the yellow card carries "COMMENT BELOW"
            cs = [ch for ch in cs if ch[0][0].lower() != "comment"]
        chunks += cs

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    tw = T[1] + 0.5  # v2: wind starts during line 2 (~0:03)
    t_wo, t_wi, t_di = wt(4, "without"), wt(4, "wind"), wt(4, "directly")
    STEPS = [(T[1], 50), (t_wo, 40), (t_wi, 25), (t_di, 0)]  # drives the bubble (synced to the voice)
    SHOW = [(T[1], 50), (4.0, 40), (8.0, 25), (t_di, 0)]  # v3: counter shows 3 values before 15 s, uT (illustrative)
    t_end = T[6] - 0.1  # v3: 0 uT stays readable until just before the question

    def bsm(t):  # smooth field strength, drives the bubble
        v = 50.0
        for (t0, a), (_, b) in zip(STEPS[1:], STEPS):
            if t >= t0:
                v = lerp(b, a, ease((t - t0) / 0.35))
        return v

    def pan(t):  # 0 = Earth in view, 1 = Mars in view
        return ease((t - (T[5] - 0.15)) / 0.55) - ease((t - (T[6] - 0.15)) / 0.55)

    def draw(c, t, tot):
        f, p = bsm(t) / 50, pan(t)
        ex_e, ex_m = EX - 1100 * p, EX + 1100 * (1 - p)
        rb = RATM + (RMAX - RATM) * f
        planets = [(ex_e, EY, rb, RATM, f > 0.12), (ex_m, EY, RM + 12, RM + 12, False)]
        c.save()
        sh = 12 * math.exp(-(t - t_di) / 0.15) * math.sin(t * 90) if t_di <= t < t_di + 0.6 else 0  # shake at the big moment
        s = 1 + 0.05 * t / tot  # slow push-in on the whole world
        c.translate(540 + sh, 960)
        c.scale(s, s)
        c.translate(-540, -960)
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.02, 0.03, 0.1)
        g.add_color_stop_rgb(1, 0.06, 0.02, 0.12)
        c.set_source(g)
        c.paint()
        for (x, y, r, ph, sp) in STARS:
            c.set_source_rgba(1, 1, 1, 0.45 + 0.4 * math.sin(t * 2.2 + ph))
            c.arc((x - t * sp) % W, y, r, 0, 2 * math.pi)
            c.fill()
        sa = ease((t - tw) / 0.6)  # Sun glow at the right edge once the wind starts
        gl = cairo.RadialGradient(1320, EY, 40, 1320, EY, 750)
        gl.add_color_stop_rgba(0, 1, 0.75, 0.25, 0.6 * sa * (0.85 + 0.15 * math.sin(t * 3)))
        gl.add_color_stop_rgba(1, 1, 0.5, 0.1, 0)
        c.set_source(gl)
        c.paint()
        field(c, ex_e, EY, rb, f, t)
        if t_di <= t < t_di + 0.7:  # ripple as the bubble dissolves
            k = (t - t_di) / 0.7
            c.set_source_rgba(0.6, 0.85, 1, 0.8 * (1 - k))
            c.set_line_width(12)
            c.arc(ex_e, EY, RATM + 420 * k, 0, 2 * math.pi)
            c.stroke()
        earth(c, ex_e, EY, t, f)
        if p > 0:
            mars(c, ex_m, EY, t)
        wa = sa
        for dy, ph, sp, sz in WIND:
            age = (t * 0.31 * sp + ph) % 1
            pts = []
            for da in (0, 0.03):  # head, then tail of the streak
                px, py, fl = 1250 - 1500 * (age - da), EY + dy, 0.0
                for pl in planets:
                    px, py, fl2 = push(px, py, pl)
                    fl = fl or fl2
                pts.append((px, py, fl))
            (hx, hy, fl), (tx, ty, _) = pts
            if fl:
                c.set_source_rgba(1, 0.85, 0.4, fl * wa)
                c.arc(hx, hy, 8 + 26 * fl, 0, 2 * math.pi)
                c.fill()
            else:
                c.set_source_rgba(*ORG, 0.9 * wa)
                c.set_line_width(sz)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.move_to(tx, ty)
                c.line_to(hx, hy)
                c.stroke()
        c.restore()
        top_chip(c)
        if t < T[1] - 0.05:  # hook, readable from frame 0
            a = 1 - ease((t - (T[1] - 0.35)) / 0.3)
            k = 1 + 0.15 * max(0.0, 1 - t / 0.2)
            c.save()
            c.translate(540, 0)
            c.scale(k, k)
            text(c, "WHAT IF", 0, 300, 125, alpha=a, sw=18)
            text(c, "EARTH LOST", 0, 440, 135, alpha=a, sw=20)
            text(c, "ITS FIELD?", 0, 590, 150, fill=BLU, alpha=a, sw=22)
            c.restore()
        if T[1] <= t < t_end:  # counter
            a = ease((t - T[1]) / 0.2) * (1 - ease((t - (t_end - 0.25)) / 0.25))
            val, t0 = [(v, ts) for ts, v in SHOW if ts <= t][-1]
            text(c, "MAGNETIC FIELD", 540, 330, 58, fill=BLU, sw=9, alpha=a)
            big(c, f"{val} µT", 540, 500, 170, BLU if val >= 40 else YEL if val else RED, t, t0, a)
            text(c, "ILLUSTRATIVE, NOT A FORECAST", 540, 580, 46, fill=WHT, sw=7, alpha=a * 0.85)
        if T[2] - 0.05 <= t < T[3] - 0.1:
            big(c, "SOLAR WIND", 540, 1530, 110, ORG, t, T[2])
        elif wt(3, "deflects") <= t < t_wo - 0.05:
            big(c, "DEFLECTED", 540, 1530, 110, BLU, t, wt(3, "deflects"))
        elif t_wo <= t < T[5] - 0.1:
            big(c, "DIRECT HIT" if t >= t_di else "NO SHIELD", 540, 1530, 110, RED, t, t_di if t >= t_di else t_wo)
        elif T[5] + 0.05 <= t < T[6] - 0.1:
            big(c, "MARS: THIN AIR", 540, 1530, 100, ORG, t, T[5] + 0.05)
            if t >= T[5] + 1.2:
                big(c, "MARS", 540, 790, 160, YEL, t, T[5] + 1.2)
        if t >= T[6]:
            big(c, "WOULD YOU", 540, 380, 140, WHT, t, T[6])
            big(c, "NOTICE?", 540, 540, 160, YEL, t, T[6] + 0.5, ease((t - T[6] - 0.5) / 0.05))
        caps(c, chunks, t)
        if t >= T[6] + 0.9:
            k = 1 + 0.04 * math.sin(t * 6)
            c.save()
            c.translate(540, 1530)
            c.scale(k, k)
            text(c, "COMMENT BELOW", 0, 0, 100, fill=YEL, sw=14)
            c.restore()

    MUSIC = (os.path.join(HERE_MUSIC, "Space Jazz.mp3"), 0.0)
    ev = [("pop-large-in", 0.1, 0.45), ("shimmer-long-soft", 0.15, 0.55),
          ("time-clock", T[1] + 0.05, 0.5), ("whoosh-slow-hard", tw, 0.45),
          ("time-clock", t_wi, 0.5), ("bass-sub-drop-medium", t_di, 0.9),
          ("whoosh-medium-medium", T[5] - 0.1, 0.4), ("whoosh-medium-medium", T[6] - 0.1, 0.4),
          ("pop-large-in", T[6] + 0.9, 0.4)]
    print("steps", [(round(a, 2), b) for a, b in STEPS], "T", [round(x, 2) for x in T])
    return voice, draw, MUSIC, ev, total


HERE_MUSIC = os.getcwd()  # the track is downloaded in the Short's own folder
MUSIC_GAIN = "auto"  # music RMS 12 dB under the voice, measured by real_mix

if __name__ == "__main__":
    voice, draw, MUSIC, ev, total = build()
    print("total", round(total, 1))
    if "--dry" in sys.argv:
        sys.exit()
    if "--frames" in sys.argv:  # debug: PNGs at given times
        cv = Canvas()
        for tt in sys.argv[sys.argv.index("--frames") + 1].split(","):
            c = cv.c
            c.set_operator(cairo.OPERATOR_OVER)
            c.set_source_rgb(0, 0, 0)
            c.paint()
            draw(c, float(tt), total)
            cv.s.write_to_png(f"frame_{tt}.png")
        sys.exit()
    render_video(draw, total, "mag2_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "mag2_raw.wav", music_gain=MUSIC_GAIN, duck=0.6)
    finish("mag2_video.mp4", "mag2_raw.wav", "v3.mp4")
    print("done")
