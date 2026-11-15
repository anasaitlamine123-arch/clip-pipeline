"""WHAT IF the Earth stopped spinning? Equator speed ~1,670 km/h (secondary sources: WorldAtlas, Universe Today).
Hypothetical consequences use could/might. Run from jobs/<job>/short-NN/:
python ../../../whatif/s_earth_stop_01_v2.py [--dry] [--frames 0.2,5,9]"""
import sys, math, os, random
from engine import *
import engine

engine.TEMPO = 1.16  # brief says 1.08 but target 25 s: 1.08 gives 28.1 s
V0 = 1670  # km/h at the equator
LINES = [
    "What if the Earth stopped spinning right now?",
    "You would feel nothing at first, because you move with the ground.",
    "But at the equator, the ground moves at about 1,670 kilometres an hour.",
    "A gauge on the globe drops from that speed to zero.",
    "Anything not held down might keep moving east at that speed.",
    "Cities at the equator could be thrown off.",
    "Speed falls toward the poles, and is zero at the pole.",
    "Would you hold on, or fly? Comment below.",
]
GAPS = [0.2, 0.2, 0.2, 0.25, 0.2, 0.2, 0.2, 0.3]
HI = {"stopped", "spinning", "nothing", "1,670", "zero", "east", "thrown", "pole", "fly", "hold"}
YEL, WHT, BLU, RED = (1, 0.88, 0.15), (1, 1, 1), (0.7, 0.9, 1), (1, 0.3, 0.3)
CX, CY, R = 520, 845, 265  # globe
DX, DY, DR = 520, 1295, 150  # gauge
rng = random.Random(5)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.2), rng.uniform(0, 6)) for _ in range(120)]
BLOBS = [(20, 5, 28, 30), (-60, -15, 14, 28), (85, 50, 55, 22), (-100, 45, 30, 20), (135, -25, 14, 10)]  # lon, lat, half-sizes
LAND = [(b[0] + rng.uniform(-1, 1) * b[2], b[1] + rng.uniform(-1, 1) * b[3]) for b in BLOBS for _ in range(70)]
CITY_LON = [-78, -50, 9, 33, 73, 102, 117]
DEBRIS = [(rng.uniform(-.8, .8), rng.uniform(-.8, .8), rng.uniform(0, 2.2), rng.uniform(7, 14), rng.uniform(0, 3)) for _ in range(55)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def proj(lon, lat, th):  # orthographic, vertical axis; returns screen x, y, depth
    lo, la = math.radians(lon) + th, math.radians(lat)
    return CX + R * math.cos(la) * math.sin(lo), CY - R * math.sin(la), math.cos(la) * math.cos(lo)


def polyline(c, pts):  # draw only the visible runs of (x, y, z)
    pen = False
    for x, y, z in pts:
        if z > 0:
            (c.line_to if pen else c.move_to)(x, y)
            pen = True
        else:
            pen = False


def fit(c, s, size, maxw=900):
    return min(size, size * maxw / text_width(c, s, size))


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, start=0.2)
    chunks = []
    for ww in WORDS:
        chunks += phrase_chunks(ww)

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    t_d0 = wt(3, "drops") - 0.05  # gauge starts to fall
    t_zero = T[3] + D[3] - 0.05   # ...and reaches zero as the voice says "zero"
    dd = t_zero - t_d0
    W0 = 0.16  # revolutions per second while spinning (visual only)

    def frac(t):  # spin speed / V0 and its integral
        x = min(1.0, max(0.0, (t - t_d0) / dd))
        return (1.0 if t < t_d0 else 1 - ease(x)), W0 * (min(t, t_d0) + (dd * (x - (x ** 3 - x ** 4 / 2)) if t > t_d0 else 0))

    th_end = 2 * math.pi * frac(t_zero)[1]
    cities = [(lon, proj(lon, 0, th_end)) for lon in CITY_LON]
    cities = [(p[0], p[1]) for lon, p in cities if p[2] > 0.25]
    t6 = T[5] + 0.15
    t5 = T[4] + 0.1

    def head(c, t, t0, t1, l1, l2, s1=100, s2=112, col2=YEL):
        if not (t0 <= t < t1):
            return
        a = ease((t - t0) / 0.1) * (1 - ease((t - (t1 - 0.2)) / 0.2))
        pop = 1 + 0.2 * max(0.0, 1 - (t - t0) / 0.18)
        c.save()
        c.translate(520, 0)
        c.scale(pop, pop)
        text(c, l1, 0, 340, fit(c, l1, s1), alpha=a, sw=16)
        text(c, l2, 0, 470, fit(c, l2, s2), fill=col2, alpha=a, sw=18)
        c.restore()

    def globe(c, t, th):
        g = cairo.RadialGradient(CX - R * 0.35, CY - R * 0.35, R * 0.1, CX, CY, R)
        g.add_color_stop_rgb(0, 0.25, 0.5, 0.95)
        g.add_color_stop_rgb(1, 0.03, 0.12, 0.4)
        c.set_source_rgba(0.4, 0.7, 1, 0.18)
        c.arc(CX, CY, R * 1.12, 0, 2 * math.pi)
        c.fill()
        c.set_source(g)
        c.arc(CX, CY, R, 0, 2 * math.pi)
        c.fill()
        c.save()
        c.arc(CX, CY, R, 0, 2 * math.pi)
        c.clip()
        for lon, lat in LAND:
            x, y, z = proj(lon, lat, th)
            if z > 0:
                c.set_source_rgba(0.25, 0.7, 0.35, 0.85 * min(1, z * 3))
                c.arc(x, y, 12 * (0.4 + 0.6 * z), 0, 2 * math.pi)
                c.fill()
        c.set_source_rgba(1, 1, 1, 0.22)
        c.set_line_width(2)
        for lat in (-60, -30, 30, 60):
            polyline(c, [proj(l, lat, th) for l in range(0, 361, 6)])
            c.stroke()
        for lon in range(0, 360, 30):
            polyline(c, [proj(lon, la, th) for la in range(-90, 91, 6)])
            c.stroke()
        sh = cairo.RadialGradient(CX, CY, R * 0.7, CX, CY, R * 1.02)  # limb darkening
        sh.add_color_stop_rgba(0, 0, 0, 0.1, 0)
        sh.add_color_stop_rgba(1, 0, 0, 0.1, 0.65)
        c.set_source(sh)
        c.paint()
        c.restore()
        c.set_source_rgba(*YEL, 0.9)  # equator
        c.set_line_width(5)
        c.move_to(CX - R, CY)
        c.line_to(CX + R, CY)
        c.stroke()

    def arrow(c, x0, y0, ln, w, col, a):
        c.set_source_rgba(0.05, 0.03, 0.1, a)
        c.set_line_width(w + 8)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x0, y0)
        c.line_to(x0 + ln, y0)
        c.stroke()
        c.set_source_rgba(*col, a)
        c.set_line_width(w)
        c.move_to(x0, y0)
        c.line_to(x0 + ln, y0)
        c.stroke()
        c.move_to(x0 + ln - 2, y0)
        c.rel_line_to(-w * 1.4, -w * 1.2)
        c.rel_line_to(0, w * 2.4)
        c.close_path()
        c.fill()

    def dial(c, t, v, a):
        c.save()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(0.05, 0.08, 0.2, 0.7 * a)
        c.set_line_width(34)
        c.arc(DX, DY, DR, math.pi, 2 * math.pi)
        c.stroke()
        k = v / V0
        c.set_source_rgba(1, 0.88 - 0.58 * (1 - k), 0.15 + 0.15 * (1 - k), a)
        c.set_line_width(22)
        c.arc(DX, DY, DR, math.pi, math.pi + math.pi * max(k, 0.004))
        c.stroke()
        c.set_source_rgba(1, 1, 1, 0.7 * a)
        c.set_line_width(3)
        for i in range(11):
            an = math.pi + math.pi * i / 10
            c.move_to(DX + (DR - 30) * math.cos(an), DY + (DR - 30) * math.sin(an))
            c.line_to(DX + (DR - 46) * math.cos(an), DY + (DR - 46) * math.sin(an))
            c.stroke()
        an = math.pi + math.pi * k
        c.set_source_rgba(1, 1, 1, a)
        c.set_line_width(9)
        c.move_to(DX, DY)
        c.line_to(DX + (DR - 22) * math.cos(an), DY + (DR - 22) * math.sin(an))
        c.stroke()
        c.arc(DX, DY, 14, 0, 2 * math.pi)
        c.fill()
        text(c, "0", DX - DR + 30, DY - 52, 34, fill=BLU, sw=5, alpha=a)
        text(c, "1,670", DX + DR - 40, DY - 52, 34, fill=BLU, sw=5, alpha=a)
        c.restore()

    def draw(c, t, tot):
        c.set_source_rgb(0.01, 0.015, 0.06)
        c.paint()
        for (x, y, r, ph) in STARS:
            c.set_source_rgba(1, 1, 1, 0.35 + 0.35 * math.sin(t * 2 + ph))
            c.arc(x, y, r, 0, 2 * math.pi)
            c.fill()
        sp, turns = frac(t)
        v = V0 * sp
        th = 2 * math.pi * turns + math.radians(30) * ease((t - T[7]) / (tot - T[7]))  # v2: globe turns 30 deg during the CTA
        z = 1 + 0.06 * t / tot  # slow push-in: no frame is ever still
        s = 9 * max(0.0, 1 - (t - t_zero) / 0.35) if 0 <= t - t_zero < 0.35 else 0
        c.save()
        c.translate(540 + s * math.sin(t * 90), 900 + s * math.cos(t * 70))
        c.scale(z, z)
        c.translate(-540, -900)
        globe(c, t, th)
        a_d = ease((t - wt(2, "equator") + 0.2) / 0.3)
        if a_d > 0:
            dial(c, t, v, a_d)
        if T[4] <= t < T[6]:  # eastward arrow at the equator
            a = ease((t - t5) / 0.15)
            arrow(c, CX + R + 10, CY, 100 + 12 * math.sin(t * 9), 16, YEL, a)
            text(c, "EAST", CX + R + 65, CY - 40, 40, fill=YEL, sw=6, alpha=a)
        for (ux, uy, d0, sz, rot) in DEBRIS:  # loose things fly east after the stop
            dt = t - (t5 + d0 * 0.35)
            if 0 <= dt < 1.6:
                x0, y0 = CX + ux * R * 0.8, CY + uy * R * 0.8
                for k in (0.0, 0.04, 0.08):
                    d_ = max(0.0, dt - k)
                    x, y = x0 + 350 * d_ + 1100 * d_ * d_, y0 - 70 * d_
                    c.save()
                    c.translate(x, y)
                    c.rotate(rot + d_ * 6)
                    c.set_source_rgba(1, 1, 1, 0.9 - 0.3 * k * 12)
                    c.rectangle(-sz / 2, -sz / 2, sz, sz)
                    c.fill()
                    c.restore()
        for i, (x0, y0) in enumerate(cities):  # equator cities launch
            dt = t - (t6 + i * 0.28)
            if dt < 0:
                if t > t_zero:
                    c.set_source_rgba(1, 0.6, 0.15, 1)
                    c.arc(x0, y0, 9, 0, 2 * math.pi)
                    c.fill()
                continue
            if dt < 1.3:
                for k in range(8):
                    d_ = max(0.0, dt - k * 0.03)
                    x, y = x0 + 300 * d_ + 1000 * d_ * d_, y0 - 50 * d_
                    c.set_source_rgba(1, 0.65, 0.2, 0.9 * (1 - k / 8))
                    c.arc(x, y, 11 - k, 0, 2 * math.pi)
                    c.fill()
        if T[6] <= t < T[7]:  # eastward speed shrinks toward the poles (arrow length ~ cos(lat))
            for j, u in enumerate((-0.75, -0.38, 0.0, 0.38, 0.75)):
                a = ease((t - T[6] - 0.15 * j) / 0.2) * (1 - ease((t - T[7] + 0.25) / 0.25))
                k = ease((t - T[6] - 0.5) / max(0.5, D[6] - 0.9))  # v2: all arrows start equator-long, shrink to cos(lat)
                ln = 2 * R * 0.78 * (1 - k * (1 - math.sqrt(1 - u * u))) * (0.94 + 0.06 * math.sin(t * 8 + j))
                arrow(c, CX - ln / 2, CY + u * R, ln, 12, YEL if u == 0 else WHT, a)
            text(c, "EQUATOR", CX, CY - 28, 36, fill=YEL, sw=6, alpha=ease((t - T[6]) / 0.2))
            text(c, "POLE: 0", CX, CY - R - 15, 40, fill=BLU, sw=6, alpha=ease((t - T[6] - 0.5) / 0.2))
        c.restore()
        top_chip(c)
        # headlines (the hook is full strength from frame 0)
        head(c, t, -0.2, T[1] - 0.05, "WHAT IF THE EARTH", "STOPPED SPINNING?", 92, 104)
        head(c, t, T[1] - 0.05, T[2] - 0.05, "YOU FEEL NOTHING", "AT FIRST", 100, 120)
        if T[2] - 0.05 <= t < T[4] - 0.05:  # one big moment: the speed number falling to zero
            a = ease((t - T[2] + 0.05) / 0.1) * (1 - ease((t - T[4] + 0.25) / 0.2))
            pop = 1 + 0.2 * max(0.0, 1 - (t - T[2] + 0.05) / 0.18) + 0.12 * max(0.0, 1 - (t - t_zero) / 0.25) * (t >= t_zero)
            col = RED if t >= t_zero - 0.1 else YEL
            c.save()
            c.translate(520, 0)
            c.scale(pop, pop)
            text(c, "SPEED AT THE EQUATOR", 0, 262, 46, fill=BLU, sw=8, alpha=a)
            text(c, f"{int(round(v)):,}", 0, 430, 170, fill=col, sw=22, alpha=a)
            text(c, "KM/H", 0, 508, 64, fill=WHT, sw=10, alpha=a)
            c.restore()
        head(c, t, T[4] - 0.05, T[5] - 0.05, "LOOSE THINGS MIGHT", "KEEP GOING EAST", 92, 104)
        head(c, t, T[5] - 0.05, T[6] - 0.05, "CITIES COULD", "BE THROWN OFF", 108, 112, col2=RED)
        head(c, t, T[6] - 0.05, T[7] - 0.05, "SLOWER TOWARD", "THE POLES", 100, 120)
        head(c, t, T[7] - 0.05, tot + 1, "HOLD ON, OR FLY?", "COMMENT BELOW", 96, 112)
        draw_caption2(c, chunks, t, hi=HI)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 8)
        c.fill()

    MUSIC = (os.path.join(os.getcwd(), "music.mp3"), 2.0)  # Dark Fog: silent first 2 s, no drop: placed at 0, thunder carries the moment
    ev = [("cinematic-thunder-big", t_zero, 0.8), ("whoosh-fast-hard", t5, 0.55)]
    return voice, draw, MUSIC, ev, total, T


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total, T = build()
    print("total", round(total, 1), "T", [round(x, 2) for x in T])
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
    render_video(draw, total, "es2_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "es2_raw.wav", music_gain="auto", duck=0.55)  # auto = 12 dB under voice RMS
    finish("es2_video.mp4", "es2_raw.wav", "earth_stop_v2_final.mp4")
    print("done")
