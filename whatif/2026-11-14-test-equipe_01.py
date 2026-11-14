"""What if the Earth suddenly stopped spinning? Gauge 1,670 -> 0 km/h, ground scene, ocean surge.
Claims: 1,670 km/h = equator circumference ~40,070 km / 24 h (Space.com). Consequences are "could/might" on screen (tag POSSIBLE).
Run from jobs/<job>/short-01/ :  python ../../../whatif/2026-11-14-test-equipe_01.py [--dry] [--frames 1,9,...]"""
import sys, math, random, os
from engine import *
import engine

engine.TEMPO = float(os.environ.get("TEMPO", "1.08"))
LINES = [
    "At the equator, you're moving 1,670 kilometers per hour right now.",
    "Now imagine the Earth stopped spinning.",
    "The ground would stop. Everything on top of it might not.",
    "Anything not fixed down could keep moving east at that speed.",
    "The oceans might surge across the land.",
    "Luckily, nothing we know of could stop it that fast.",
]
GAPS = [0.3, 0.55, 0.35, 0.4, 0.4, 1.5]
HI = {"1,670", "stopped", "east", "oceans", "luckily"}
YEL, WHT, BLU, RED = (1, 0.88, 0.15), (1, 1, 1), (0.7, 0.9, 1), (1, 0.3, 0.3)
V0 = 1670.0
GC, GR = (540, 1010), 290  # dial centre and radius
EC, ER = (540, 580), 170  # globe centre and radius
GY = 1060  # ground line of the ground scene
rng = random.Random(5)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.2), rng.uniform(0, 6)) for _ in range(120)]
LAND = [(-1.2, 0.5, 0.5), (-0.6, 0.1, 0.45), (0.2, 0.3, 0.55), (0.9, -0.25, 0.4), (1.7, 0.45, 0.4),
        (2.5, 0.0, 0.5), (3.3, 0.35, 0.45), (4.1, -0.4, 0.35), (5.0, 0.2, 0.5)]  # (lon, lat, size)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def dial(c, v, t):
    cx, cy = GC
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_source_rgba(1, 1, 1, 0.14)
    c.set_line_width(44)
    c.arc(cx, cy, GR, math.pi, 2 * math.pi)
    c.stroke()
    a = math.pi + math.pi * min(v, 2000) / 2000
    nd = a + (0.012 * math.sin(t * 40) if v >= V0 - 1 else 0.0)  # needle trembles, the number stays 1,670
    if v > 1:
        g = cairo.LinearGradient(cx - GR, 0, cx + GR, 0)
        g.add_color_stop_rgb(0, 0.2, 0.9, 0.7)
        g.add_color_stop_rgb(0.6, 1, 0.88, 0.15)
        g.add_color_stop_rgb(1, 1, 0.35, 0.25)
        c.set_source(g)
        c.arc(cx, cy, GR, math.pi, a)
        c.stroke()
    for k in range(0, 2001, 250):
        ang = math.pi + math.pi * k / 2000
        c.set_source_rgba(1, 1, 1, 0.8)
        c.set_line_width(4)
        c.move_to(cx + (GR - 36) * math.cos(ang), cy + (GR - 36) * math.sin(ang))
        c.line_to(cx + (GR - 56) * math.cos(ang), cy + (GR - 56) * math.sin(ang))
        c.stroke()
    for k in (0, 1000, 2000):
        ang = math.pi + math.pi * k / 2000
        text(c, str(k), cx + (GR - 92) * math.cos(ang), cy + (GR - 92) * math.sin(ang) + 12, 34,
             fill=BLU, sw=5)
    c.set_source_rgb(1, 0.25, 0.25)
    c.set_line_width(10)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(cx, cy)
    c.line_to(cx + (GR - 20) * math.cos(nd), cy + (GR - 20) * math.sin(nd))
    c.stroke()
    c.set_source_rgb(1, 1, 1)
    c.arc(cx, cy, 20, 0, 2 * math.pi)
    c.fill()
    n = f"{int(round(v)):,}"
    text(c, n, 540, 1190, 170, fill=YEL if v > 800 else RED, sw=22)
    text(c, "KM/H", 540, 1250, 52, fill=BLU, sw=8)


def globe(c, th):
    cx, cy = EC
    gl = cairo.RadialGradient(cx, cy, ER, cx, cy, ER * 1.35)
    gl.add_color_stop_rgba(0, 0.4, 0.7, 1, 0.4)
    gl.add_color_stop_rgba(1, 0.4, 0.7, 1, 0)
    c.set_source(gl)
    c.arc(cx, cy, ER * 1.35, 0, 2 * math.pi)
    c.fill()
    g = cairo.RadialGradient(cx - ER * 0.35, cy - ER * 0.35, ER * 0.1, cx, cy, ER)
    g.add_color_stop_rgb(0, 0.3, 0.6, 0.95)
    g.add_color_stop_rgb(1, 0.03, 0.15, 0.45)
    c.set_source(g)
    c.arc(cx, cy, ER, 0, 2 * math.pi)
    c.fill()
    c.save()
    c.arc(cx, cy, ER, 0, 2 * math.pi)
    c.clip()
    for lon, lat, sz in LAND:
        ph = lon + th
        cz = math.cos(ph)
        cz = math.cos(ph % (2 * math.pi))
        if cz <= 0.05:
            continue
        x = cx + ER * math.cos(lat) * math.sin(ph)
        y = cy - ER * math.sin(lat)
        c.save()
        c.translate(x, y)
        c.scale(cz, 1)
        c.set_source_rgba(0.3, 0.75, 0.35, 0.95)
        c.arc(0, 0, ER * 0.3 * sz, 0, 2 * math.pi)
        c.fill()
        c.restore()
    sh = cairo.RadialGradient(cx - ER * 0.3, cy - ER * 0.3, ER * 0.5, cx, cy, ER * 1.05)
    sh.add_color_stop_rgba(0, 0, 0, 0, 0)
    sh.add_color_stop_rgba(1, 0, 0, 0.1, 0.55)
    c.set_source(sh)
    c.paint()
    c.restore()
    c.set_source_rgba(*YEL, 0.9)  # equator
    c.set_line_width(5)
    c.save()
    c.translate(cx, cy)
    c.scale(1, 0.08)
    c.arc(0, 0, ER, 0, 2 * math.pi)
    c.restore()
    c.stroke()
    text(c, "EQUATOR", 150, 590, 34, fill=YEL, sw=5)
    c.set_source_rgba(*YEL, 0.8)
    c.set_line_width(3)
    c.move_to(235, 580)
    c.line_to(cx - ER, 580)
    c.stroke()


def sky(c, t, ground):
    g = cairo.LinearGradient(0, 0, 0, GY)
    g.add_color_stop_rgb(0, 0.04, 0.05, 0.2)
    g.add_color_stop_rgb(1, 0.55, 0.35, 0.5)
    c.set_source(g)
    c.paint()
    for (x, y, r, ph) in STARS[:60]:
        if y < GY - 200:
            c.set_source_rgba(1, 1, 1, 0.4 + 0.4 * math.sin(t * 2 + ph))
            c.arc(x, y * 0.5, r, 0, 2 * math.pi)
            c.fill()
    if ground:
        c.set_source_rgb(0.12, 0.2, 0.15)
        c.rectangle(0, GY, W, H - GY)
        c.fill()
        c.set_source_rgb(0.25, 0.4, 0.28)
        c.rectangle(0, GY, W, 14)
        c.fill()
        c.set_source_rgba(1, 1, 1, 0.5)  # still road dashes: the ground is stopped
        for x in range(30, W, 140):
            c.rectangle(x, GY + 110, 70, 10)
            c.fill()


def house(c, x):
    c.set_source_rgb(0.85, 0.8, 0.7)
    c.rectangle(x - 80, GY - 110, 160, 110)
    c.fill()
    c.set_source_rgb(0.7, 0.2, 0.2)
    c.move_to(x - 100, GY - 110)
    c.line_to(x, GY - 190)
    c.line_to(x + 100, GY - 110)
    c.fill()
    c.set_source_rgb(0.3, 0.2, 0.15)
    c.rectangle(x - 18, GY - 65, 36, 65)
    c.fill()


def car(c, x):
    c.set_source_rgb(0.9, 0.2, 0.25)
    rounded_rect(c, x - 90, GY - 62, 180, 46, 14)
    c.fill()
    rounded_rect(c, x - 52, GY - 100, 100, 46, 14)
    c.fill()
    c.set_source_rgb(0.7, 0.9, 1)
    c.rectangle(x - 40, GY - 92, 36, 30)
    c.rectangle(x + 4, GY - 92, 36, 30)
    c.fill()
    c.set_source_rgb(0.05, 0.05, 0.08)
    for dx in (-55, 55):
        c.arc(x + dx, GY - 14, 22, 0, 2 * math.pi)
        c.fill()


def person(c, x):
    c.set_source_rgb(1, 0.85, 0.3)
    c.arc(x, GY - 118, 16, 0, 2 * math.pi)
    c.fill()
    c.set_line_width(10)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for (x1, y1, x2, y2) in [(0, -100, 0, -45), (0, -45, -16, 0), (0, -45, 16, 0), (0, -85, -22, -55), (0, -85, 22, -55)]:
        c.move_to(x + x1, GY + y1)
        c.line_to(x + x2, GY + y2)
    c.stroke()


def crates(c, x):
    for (dx, dy, s) in [(-30, 0, 60), (30, 0, 60), (0, -60, 60)]:
        c.set_source_rgb(0.75, 0.5, 0.2)
        c.rectangle(x + dx - s / 2, GY - s + dy, s, s)
        c.fill()
        c.set_source_rgb(0.4, 0.25, 0.1)
        c.set_line_width(4)
        c.rectangle(x + dx - s / 2, GY - s + dy, s, s)
        c.stroke()


MOVERS = [(person, 420, 0.00), (car, 640, 0.10), (crates, 850, 0.20)]


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, start=0.5)
    chunks = []
    for ww in WORDS:
        chunks += phrase_chunks(ww)

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    tf0 = wt(1, "stopped") - 0.1  # needle starts to fall
    tz = T[1] + D[1] + 0.2  # needle hits zero (inside the pause)
    tB, tC, tD = T[2], T[4], T[5]
    tmove = wt(2, "everything")
    tret = tD + 0.2

    def speed(t):  # km/h, single source for dial and globe
        if t < tf0:
            return V0
        if t < tz:
            return V0 * (1 - ease((t - tf0) / (tz - tf0)) ** 0.8)
        if t < tret:
            return 0.0
        return V0 * ease((t - tret) / 1.3)

    N = int((total + 1) * FPS) + 2
    TH, th = [], 0.0
    for i in range(N):
        TH.append(th)
        th += speed(i / FPS) / V0 * 1.5 / FPS

    def flash(c, t0, t):  # short fade-in from black at a plan change
        a = 1 - ease((t - t0) / 0.18)
        if 0 < a <= 1 and t >= t0:
            c.set_source_rgba(0, 0, 0, a * 0.8)
            c.paint()

    def draw(c, t, tot):
        v = speed(t)
        sh = 0.0
        if 0 <= t - tz < 0.35:
            sh = 12 * (1 - (t - tz) / 0.35)
        c.save()
        c.translate(sh * math.sin(t * 90), sh * math.cos(t * 70))
        if t < tB or t >= tD:  # plans A and D: globe + dial
            g = cairo.LinearGradient(0, 0, 0, H)
            g.add_color_stop_rgb(0, 0.01, 0.02, 0.09)
            g.add_color_stop_rgb(1, 0.02, 0.03, 0.14)
            c.set_source(g)
            c.paint()
            for (x, y, r, ph) in STARS:
                c.set_source_rgba(1, 1, 1, 0.3 + 0.5 * (0.5 + 0.5 * math.sin(t * 2 + ph)))
                c.arc(x, y, r, 0, 2 * math.pi)
                c.fill()
            globe(c, TH[min(int(t * FPS), N - 1)])
            dial(c, v, t)
            if t >= tz and t < tB:
                text(c, "STOPPED", 540, 900, 80, fill=RED, sw=14, alpha=ease((t - tz) / 0.1))
        elif t < tC:  # plan B: loose things keep going east
            sky(c, t, True)
            house(c, 230)
            text(c, "FIXED", 230, GY + 70, 34, fill=BLU, sw=5)
            dt = t - tmove
            for fn, x0, dl in MOVERS:
                x = x0 + (0.5 * 900 * max(0.0, dt - dl) ** 2 if dt > dl else 0.0)
                if x < W + 200:
                    if dt - dl > 0:
                        c.set_source_rgba(1, 1, 1, 0.3)
                        c.set_line_width(5)
                        c.move_to(x - 260, GY - 50)
                        c.line_to(x - 40, GY - 50)
                        c.stroke()
                    fn(c, x)
            if t > T[3]:
                for k in range(14):
                    sx = (k * 197 + t * 2200) % (W + 400) - 200
                    sy = 420 + (k * 137) % 560
                    c.set_source_rgba(1, 1, 1, 0.25)
                    c.set_line_width(4)
                    c.move_to(sx, sy)
                    c.line_to(sx - 160, sy)
                    c.stroke()
                a = ease((t - T[3]) / 0.12)
                text(c, "EAST  >>>", 540, 560, 150, fill=YEL, sw=20, alpha=a)
                text(c, "1,670 KM/H", 540, 690, 80, fill=WHT, sw=12, alpha=a)
            text(c, "WHAT COULD HAPPEN", 540, 1480, 40, fill=BLU, sw=6)
        elif t < tD:  # plan C: ocean surge
            sky(c, t, True)
            house(c, 230)
            front = lerp(-300, 1500, ease((t - tC - 0.1) / (tD - tC - 0.3)))
            c.move_to(-50, H)
            for x in range(-50, W + 60, 20):
                back = max(0.0, front - x)
                if back <= 0:
                    c.line_to(x, H)
                    continue
                h = 420 * min(1.0, back / 420) ** 0.6 + 140 * math.exp(-back / 90)
                y = GY + 20 - h + 14 * math.sin(x * 0.03 + t * 8) * min(1.0, back / 100)
                c.line_to(x, y)
            c.line_to(W + 60, H)
            c.close_path()
            c.set_source_rgba(0.1, 0.45, 0.85, 0.85)
            c.fill_preserve()
            c.set_source_rgba(1, 1, 1, 0.5)
            c.set_line_width(5)
            c.stroke()
            text(c, "OCEAN  >>>", 540, 560, 140, fill=(0.7, 0.9, 1), sw=20, alpha=ease((t - tC) / 0.15))
            text(c, "WHAT COULD HAPPEN", 540, 1480, 40, fill=BLU, sw=6)
        flash(c, tB, t)
        flash(c, tC, t)
        flash(c, tD, t)
        c.restore()
        top_chip(c)
        text(c, "WHAT IF EARTH", 540, 250, 80, sw=14)
        text(c, "STOPPED SPINNING?", 540, 340, 88, fill=YEL, sw=15)
        draw_caption2(c, chunks, t, hi=HI)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 8)
        c.fill()

    MUSIC = (os.path.join(HERE_JOB, "Mesmerizing Galaxy Loop.mp3"), max(0.0, 31.0 - tz))
    ev = [("tone-ding-high", wt(0, "1,670"), 0.6),
          ("bass-sub-drop-medium", tz, 0.9),
          ("whoosh-medium-medium", tB, 0.5),
          ("whoosh-medium-medium", tC, 0.5),
          ("whoosh-medium-medium", tD, 0.5)]
    return voice, draw, MUSIC, ev, total, D, WORDS, tz


HERE_JOB = os.getcwd()

if __name__ == "__main__":
    voice, draw, MUSIC, ev, total, D, WORDS, tz = build()
    nw = sum(len(l.split()) for l in LINES)
    vd = sum(D)
    print("TEMPO", engine.TEMPO, "total", round(total, 2), "words", nw, "voice_s", round(vd, 2),
          "wpm_voice", round(nw / vd * 60), "wpm_overall", round(nw / total * 60), "tz", round(tz, 2),
          "music_start", round(MUSIC[1], 2))
    if "--dry" in sys.argv:
        sys.exit()
    if "--frames" in sys.argv:
        cv = Canvas()
        for tt in sys.argv[sys.argv.index("--frames") + 1].split(","):
            c = cv.c
            c.set_operator(cairo.OPERATOR_OVER)
            c.set_source_rgb(0, 0, 0)
            c.paint()
            draw(c, float(tt), total)
            cv.s.write_to_png(f"frame_{tt}.png")
        sys.exit()
    render_video(draw, total, "s01_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "s01_raw.wav", music_gain=0.3, duck=0.6)
    finish("s01_video.mp4", "s01_raw.wav", "whatif_earth_stopped_01.mp4")
    print("done")
