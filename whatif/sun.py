"""What if the Sun disappeared right now? (narrated, code-rendered)"""
import sys, math, random
from engine import *

LINES = [
    "What if the Sun disappeared right now?",
    "For eight minutes, you would not notice a thing.",
    "Sunlight takes that long to reach Earth, so the sky looks normal.",
    "Then the light stops. The sky goes black in one second.",
    "Earth keeps moving in a straight line, out of orbit, into the dark.",
    "Would you look up for the last eight minutes?",
]
GAPS = [0.3, 0.3, 0.3, 0.35, 0.35, 0.4]

rng = random.Random(7)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.4), rng.uniform(0.3, 1)) for _ in range(200)]
CX, CY, R = 540, 1000, 300
SUN = (160, 760, 110)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def draw_space(c, t, dark):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, lerp(0.35, 0.01, dark), lerp(0.6, 0.01, dark), lerp(0.95, 0.04, dark))
    g.add_color_stop_rgb(1, lerp(0.75, 0.02, dark), lerp(0.85, 0.02, dark), lerp(1.0, 0.06, dark))
    c.set_source(g)
    c.paint()
    for (x, y, r, a) in STARS:
        c.set_source_rgba(1, 1, 1, a * dark * (0.7 + 0.3 * math.sin(t * 2 + x)))
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()


def draw_sun(c, k):
    sx, sy, sr = SUN
    g = cairo.RadialGradient(sx, sy, sr * 0.3, sx, sy, sr * 2.6)
    g.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.9 * k)
    g.add_color_stop_rgba(1, 1, 0.7, 0.2, 0)
    c.set_source(g)
    c.arc(sx, sy, sr * 2.6, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(1, 0.95, 0.7, k)
    c.arc(sx, sy, sr, 0, 2 * math.pi)
    c.fill()


def draw_earth(c, x, y, dark):
    gl = cairo.RadialGradient(x, y, R, x, y, R * 1.3)
    gl.add_color_stop_rgba(0, 0.4, 0.7, 1, 0.35 * (1 - dark))
    gl.add_color_stop_rgba(1, 0.4, 0.7, 1, 0)
    c.set_source(gl)
    c.arc(x, y, R * 1.3, 0, 2 * math.pi)
    c.fill()
    k = 1 - 0.85 * dark
    g = cairo.RadialGradient(x - R * 0.35, y - R * 0.35, R * 0.1, x, y, R)
    g.add_color_stop_rgb(0, 0.35 * k + 0.05, 0.6 * k + 0.05, 0.9 * k + 0.05)
    g.add_color_stop_rgb(1, 0.05 * k, 0.2 * k, 0.45 * k)
    c.set_source(g)
    c.arc(x, y, R, 0, 2 * math.pi)
    c.fill()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS)
    chunks = []
    for ww in WORDS:
        chunks += chunk_words(ww)
    t_cut = T[3] - 0.1

    def draw(c, t, tot):
        dark = ease((t - t_cut) / 0.8)
        draw_space(c, t, dark)
        if t < t_cut + 0.3:
            k = 1.0 if t < t_cut else max(0.0, 1 - (t - t_cut) / 0.3)
            if k > 0:
                draw_sun(c, k)
        dt_ = max(0.0, t - t_cut)
        draw_earth(c, CX + dt_ * 70, CY + dt_ * 25, dark)
        top_chip(c)
        if t < T[1]:
            a = 1 - ease((t - T[0] - 0.8) / 0.4)
            text(c, "WHAT IF THE", 540, 290, 118, alpha=a, sw=18)
            text(c, "SUN VANISHED?", 540, 420, 130, fill=(1, 0.88, 0.15), alpha=a, sw=20)
        else:
            frac = min(1.0, max(0.0, (t - T[1]) / (t_cut - T[1])))
            rem = int(500 * (1 - frac))
            a = ease((t - T[1]) / 0.4) if t < t_cut + 1.5 else 1 - ease((t - t_cut - 1.5) / 0.5)
            if t < t_cut + 1.5:
                text(c, "LIGHT ARRIVING IN", 540, 240, 60, fill=(0.7, 0.9, 1), sw=8, alpha=a)
                text(c, f"{rem // 60:02d}:{rem % 60:02d}", 540, 420, 150,
                     fill=(1, 0.88, 0.15) if frac < 1 else (1, 0.3, 0.3), sw=16, alpha=a)
                text(c, "TIMELAPSE", 540, 480, 40, fill=(0.7, 0.9, 1), sw=6, alpha=a)
            if t >= t_cut:
                text(c, "THE SUN IS GONE", 540, 420, 110, fill=(1, 0.3, 0.3), sw=16,
                     alpha=ease((t - t_cut) / 0.4))
        draw_caption(c, chunks, t, y=1480)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 10)
        c.fill()

    MUSIC = (os.path.join(AUDIO, "music", "Dark Fog.mp3"), 20.0)
    ev = [("whoosh-medium-medium", T[0], 0.5),
          ("riser-2s-strong", T[1], 0.6)]
    tk = T[1] + 0.3
    while tk < t_cut:
        ev.append(("time-clock", tk, 0.2))
        tk += 1.0
    ev += [("bass-sub-drop-medium", t_cut, 0.8),
           ("boom-hit-strong", t_cut, 0.7),
           ("shimmer-long-soft", t_cut + 0.8, 0.4),
           ("whoosh-slow-hard", T[4], 0.5),
           ("sting-minimal-short", total - 1.9, 0.7)]
    return voice, draw, MUSIC, ev, total


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total = build()
    print("total", round(total, 1))
    if "--dry" in sys.argv:
        sys.exit()
    render_video(draw, total, "sun_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "sun_audio.wav")
    finish("sun_video.mp4", "sun_audio.wav", "whatif_sun_final.mp4")
    print("done")
