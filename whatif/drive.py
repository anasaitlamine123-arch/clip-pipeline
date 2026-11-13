"""What if you could drive to the Moon? (narrated, code-rendered)"""
import sys, math, random
from engine import *

LINES = [
    "What if you could drive to the Moon?",
    "At highway speed, one hundred kilometers per hour, it takes one hundred sixty days.",
    "That is more than five months, nonstop, without a single red light.",
    "You would reach space, one hundred kilometers up, in just one hour.",
    "And a normal car would burn about twenty seven thousand liters of fuel.",
    "Would you take the road trip?",
]
GAPS = [0.3, 0.3, 0.3, 0.35, 0.35, 0.4]

rng = random.Random(11)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.4), rng.uniform(0.3, 1)) for _ in range(220)]
EARTH = (120, 1180, 190)
MOON = (830, 640, 120)
A, B = (235, 1090), (735, 735)  # road start and end
DAYS, FUEL = 160, 26900


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def draw_space(c, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.02, 0.02, 0.09)
    g.add_color_stop_rgb(1, 0.10, 0.03, 0.18)
    c.set_source(g)
    c.paint()
    for (x, y, r, a) in STARS:
        c.set_source_rgba(1, 1, 1, a * (0.7 + 0.3 * math.sin(t * 2 + x)))
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()


def ball(c, x, y, r, c0, c1, glow):
    gl = cairo.RadialGradient(x, y, r, x, y, r * 1.35)
    gl.add_color_stop_rgba(0, *glow, 0.35)
    gl.add_color_stop_rgba(1, *glow, 0)
    c.set_source(gl)
    c.arc(x, y, r * 1.35, 0, 2 * math.pi)
    c.fill()
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.35, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, *c0)
    g.add_color_stop_rgb(1, *c1)
    c.set_source(g)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS)
    chunks = []
    for ww in WORDS:
        chunks += chunk_words(ww)
    t0, t_arr = T[1], T[5] - 0.3
    hist = []

    def draw(c, t, tot):
        draw_space(c, t)
        ball(c, *EARTH, (0.4, 0.7, 1.0), (0.05, 0.2, 0.5), (0.4, 0.7, 1))
        ball(c, *MOON, (0.9, 0.9, 0.85), (0.45, 0.45, 0.5), (0.9, 0.9, 1))
        c.set_source_rgba(1, 1, 1, 0.45)
        c.set_dash([22, 18])
        c.set_line_width(7)
        c.move_to(*A)
        c.line_to(*B)
        c.stroke()
        c.set_dash([])
        p = min(1.0, max(0.0, (t - t0) / (t_arr - t0)))
        x, y = lerp(A[0], B[0], p), lerp(A[1], B[1], p)
        hist.append((x, y))
        for i, (hx, hy) in enumerate(hist[-14:]):
            c.set_source_rgba(1, 0.88, 0.15, (i + 1) / 14 * 0.4)
            c.arc(hx, hy, 6 + 6 * i / 14, 0, 2 * math.pi)
            c.fill()
        g = cairo.RadialGradient(x, y, 4, x, y, 40)
        g.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.9)
        g.add_color_stop_rgba(1, 1, 0.88, 0.15, 0)
        c.set_source(g)
        c.arc(x, y, 40, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgb(1, 0.88, 0.15)
        c.arc(x, y, 14, 0, 2 * math.pi)
        c.fill()
        top_chip(c)
        if t < T[1]:
            a = 1 - ease((t - T[0] - 0.8) / 0.4)
            text(c, "DRIVE TO", 540, 290, 118, alpha=a, sw=18)
            text(c, "THE MOON?", 540, 420, 150, fill=(1, 0.88, 0.15), alpha=a, sw=20)
        else:
            a = ease((t - T[1]) / 0.4)
            text(c, "DAY", 540, 250, 56, fill=(0.7, 0.9, 1), sw=8, alpha=a)
            text(c, f"{int(DAYS * p)}", 540, 400, 150, fill=(1, 0.88, 0.15), sw=16, alpha=a)
            text(c, "FUEL USED", 780, 1130, 44, fill=(0.7, 0.9, 1), sw=7, alpha=a)
            text(c, f"{int(FUEL * p):,} L", 780, 1230, 80, fill=(1, 0.45, 0.2), sw=12, alpha=a)
            if T[3] - 0.1 <= t < T[4]:
                text(c, "100 KM = SPACE", 400, 560, 70, fill=(1, 0.88, 0.15), sw=11,
                     alpha=ease((t - T[3] + 0.1) / 0.3))
            if t >= t_arr:
                text(c, "ARRIVED!", 400, 560, 110, fill=(0.5, 1, 0.5), sw=14, alpha=ease((t - t_arr) / 0.3))
        draw_caption(c, chunks, t, y=1480)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 10)
        c.fill()

    MUSIC = (os.path.join(AUDIO, "music", "Impact Moderato.mp3"), 2.0)
    ev = [("whoosh-medium-medium", T[0], 0.5),
          ("riser-4s-strong", t_arr, 0.55),
          ("whoosh-fast-hard", T[3] - 0.05, 0.5),
          ("pop-large-in", T[3] + 0.05, 0.5),
          ("impact-heavy-hard", t_arr, 0.8),
          ("tone-ding-high", t_arr, 0.5),
          ("shimmer-medium-bright", t_arr + 0.1, 0.6),
          ("sting-minimal-short", total - 1.9, 0.7)]
    tk = t0 + 0.3
    while tk < t_arr - 4:
        ev.append(("time-clock", tk, 0.15))
        tk += 1.5
    return voice, draw, MUSIC, ev, total


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total = build()
    print("total", round(total, 1))
    if "--dry" in sys.argv:
        sys.exit()
    render_video(draw, total, "drive_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "drive_audio.wav")
    mux("drive_video.mp4", "drive_audio.wav", "whatif_drive_final.mp4")
    print("done")
