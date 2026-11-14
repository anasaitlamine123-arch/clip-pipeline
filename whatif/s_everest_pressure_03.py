"""What if Everest sank to the ocean floor? Depth gauge to Challenger Deep (10,935 m), Everest 8,849 m.
Every number on screen comes from depth(t): pressure = 1 + depth/10 atm (NOAA rule).
Run from the Short's folder:  python ../../../whatif/s_everest_pressure_03.py [--dry] [--frames 1,5]"""
import sys, math, random
from engine import *
import engine

engine.TEMPO = 1.18
LINES = [
    "At the bottom of the ocean, the pressure is over 1,000 times what you feel right now.",
    "That place is Challenger Deep, about 10,935 meters down.",
    "Mount Everest is about 8,849 meters tall.",
    "Sink it there, and its peak would still be about two kilometers underwater.",
    "Pressure rises by about one atmosphere every ten meters.",
    "Go down far enough, and that adds up to over a thousand.",
    "At the surface, it's one. Down there, over a thousand.",
]
GAPS = [0.3, 0.3, 0.3, 0.35, 0.3, 0.3, 0.4]
HI = {"1,000", "10,935", "8,849", "two", "kilometers", "one", "thousand", "ten"}
DEEP, EVR = 10935.0, 8849.0
YEL, BLU = (1, 0.88, 0.15), (0.7, 0.9, 1)
Y0, Y1 = 700.0, 1330.0  # diagram: surface and floor
PPM = (Y1 - Y0) / DEEP
CAPY = 1440


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def mix(a, b, k):
    return tuple(lerp(p, q, k) for p, q in zip(a, b))


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, start=0.6, voice="en-US-BrianMultilingualNeural")
    chunks = []
    for ww in WORDS:
        chunks += phrase_chunks(ww)

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    t_bot = wt(1, "10,935") + 0.2  # reach the bottom as the voice says it
    t_fall = T[3] + 0.1
    t_land = t_fall + 1.6
    t_rew0, t_rew1 = T[3] + D[3] - 0.15, T[4] + 0.3
    t_end5 = wt(5, "thousand") + 0.3
    t_s6 = T[6]

    def depth(t):
        if t < 0.6:
            return 0.0
        if t < t_bot:
            return DEEP * ease((t - 0.6) / (t_bot - 0.6)) ** 1.15
        if t < t_rew0:
            return DEEP
        if t < t_rew1:
            return DEEP * (1 - ease((t - t_rew0) / (t_rew1 - t_rew0)))
        if t < t_end5:
            return DEEP * (t - t_rew1) / (t_end5 - t_rew1)
        return DEEP

    rng = random.Random(3)
    SNOW = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 4.5), rng.uniform(0.4, 1)) for _ in range(90)]

    def gauge(c, t, a):
        d = depth(t)
        p = 1 + d / 10
        cx, cy, r = 540, 395, 112
        c.save()
        c.set_source_rgba(0.03, 0.06, 0.14, 0.8 * a)
        c.arc(cx, cy, r + 14, 0, 2 * math.pi)
        c.fill()
        a0, sw_ = math.radians(135), math.radians(270)
        c.set_line_width(14)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(1, 1, 1, 0.2 * a)
        c.arc(cx, cy, r - 6, a0, a0 + sw_)
        c.stroke()
        f = min(1.0, p / 1100.0)
        c.set_source_rgba(*mix((0.3, 0.85, 1), (1, 0.25, 0.2), f), a)
        c.arc(cx, cy, r - 6, a0, a0 + sw_ * max(f, 0.004))
        c.stroke()
        ang = a0 + sw_ * f
        c.set_source_rgba(1, 1, 1, a)
        c.set_line_width(7)
        c.move_to(cx, cy)
        c.line_to(cx + (r - 24) * math.cos(ang), cy + (r - 24) * math.sin(ang))
        c.stroke()
        c.arc(cx, cy, 12, 0, 2 * math.pi)
        c.fill()
        c.restore()
        val = "1,000+ ATM" if p >= 1000 else f"{int(round(p)):,} ATM"
        text(c, "PRESSURE  " + val, 540, 575, 72, fill=YEL if p >= 1000 else (1, 1, 1), sw=10, alpha=a)
        text(c, f"DEPTH {int(round(d)):,} M", 540, 642, 44, fill=BLU, sw=7, alpha=a)

    def descent(c, t, a):  # scrolling water + ruler (lines 1-2)
        d = depth(t)
        k = min(1.0, d / DEEP) ** 0.6
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgba(0, *mix((0.15, 0.55, 0.9), (0.0, 0.01, 0.04), k), a)
        g.add_color_stop_rgba(1, *mix((0.05, 0.3, 0.7), (0.0, 0.0, 0.02), min(1, k * 1.2)), a)
        c.set_source(g)
        c.paint()
        v = (d - depth(t - 0.05)) / 0.05
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for (x, y, r, al) in SNOW:
            yy = (y - d * 0.35 * al) % H
            c.set_source_rgba(1, 1, 1, 0.35 * al * a)
            if v > 900:
                c.set_line_width(r)
                c.move_to(x, yy)
                c.line_to(x, yy + min(70, v / 80) * al)
                c.stroke()
            else:
                c.arc(x, yy, r, 0, 2 * math.pi)
                c.fill()
        m = int(d // 500) * 500 - 2500
        while m < d + 3500:
            y = 1010 + (m - d) * 0.3
            if 690 < y < 1335 and 0 <= m <= DEEP:
                big_ = m % 1000 == 0
                c.set_source_rgba(1, 1, 1, (0.8 if big_ else 0.4) * a)
                c.set_line_width(5 if big_ else 3)
                c.move_to(60, y)
                c.line_to(60 + (70 if big_ else 40), y)
                c.stroke()
                if big_:
                    text(c, f"{m:,} M", 235, y + 13, 36, sw=6, alpha=a, fill=BLU)
            m += 500
        c.set_source_rgba(*YEL, a)
        c.arc(540, 1010, 16, 0, 2 * math.pi)
        c.fill()
        text(c, "YOU", 630, 1022, 40, fill=YEL, sw=7, alpha=a)

    def everest(c, off):
        bx0, bx1, hh = 250.0, 770.0, EVR * PPM
        by = Y1 + off
        pts = [(bx0, by), (330, by - hh * 0.4), (400, by - hh * 0.55), (440, by - hh * 0.8), (490, by - hh * 0.93),
               (510, by - hh), (545, by - hh * 0.9), (600, by - hh * 0.62), (680, by - hh * 0.4), (bx1, by)]
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
        c.set_source_rgb(0.42, 0.38, 0.36)
        c.fill_preserve()
        c.set_source_rgb(0.9, 0.95, 1)
        c.set_line_width(5)
        c.stroke()
        c.move_to(*pts[4])  # snow cap
        c.line_to(*pts[5])
        c.line_to(*pts[6])
        c.line_to(560, by - hh * 0.8)
        c.line_to(510, by - hh * 0.84)
        c.line_to(470, by - hh * 0.8)
        c.close_path()
        c.set_source_rgb(0.95, 0.97, 1)
        c.fill()

    def diagram(c, t, a):
        c.set_source_rgba(0.02, 0.05, 0.12, a)
        c.paint()
        g = cairo.LinearGradient(0, Y0, 0, Y1)
        g.add_color_stop_rgba(0, 0.25, 0.7, 1, a)
        g.add_color_stop_rgba(1, 0.0, 0.02, 0.08, a)
        c.set_source(g)
        c.rectangle(210, Y0, 590, Y1 - Y0)
        c.fill()
        c.set_source_rgba(0.35, 0.28, 0.22, a)
        c.rectangle(210, Y1, 590, 24)
        c.fill()
        for m in (0, 2000, 4000, 6000, 8000, int(DEEP)):
            y = Y0 + m * PPM
            c.set_source_rgba(1, 1, 1, 0.6 * a)
            c.set_line_width(3)
            c.move_to(190, y)
            c.line_to(210, y)
            c.stroke()
            text(c, f"{m:,} M", 105, y + 12, 34, fill=BLU if m != int(DEEP) else YEL, sw=6, alpha=a)
        kf = max(0.0, min(1.0, (t - t_fall) / (t_land - t_fall)))
        c.save()
        c.rectangle(0, 0, W, Y1 + 24)
        c.clip()
        everest(c, -(1 - kf * kf) * (EVR * PPM + 700))
        c.restore()
        if 0 <= t - t_land < 0.5:  # impact rings
            kk = (t - t_land) / 0.5
            c.set_source_rgba(1, 1, 1, 0.8 * (1 - kk))
            c.set_line_width(8)
            for sgn in (-1, 1):
                c.move_to(510 + sgn * (270 + 120 * kk), Y1 + 6)
                c.line_to(510 + sgn * (270 + 200 * kk), Y1 + 6)
                c.stroke()
        if t >= t_land and t < t_rew0 + 0.2:
            text(c, "EVEREST 8,849 M", 510, Y1 - 60, 40, sw=7, alpha=a * (1 - ease((t - t_rew0) / 0.3)))
        tb = wt(3, "two") - 0.1
        if tb <= t < t_rew0 + 0.3:
            b = ease((t - tb) / 0.15) * (1 - ease((t - t_rew0) / 0.3))
            pk = Y1 - EVR * PPM
            c.set_source_rgba(*YEL, b)
            c.set_line_width(6)
            c.set_dash([14, 10])
            c.move_to(510, Y0)
            c.line_to(510, pk)
            c.stroke()
            c.set_dash([])
            c.move_to(490, Y0)
            c.line_to(530, Y0)
            c.stroke()
            text(c, "ABOUT 2 KM", 330, (Y0 + pk) / 2 + 14, 48, fill=YEL, sw=8, alpha=b)
            text(c, "STILL UNDERWATER", 330, (Y0 + pk) / 2 + 62, 34, sw=6, alpha=b * 0.9)
        if T[4] <= t < t_s6:  # depth marker, lines 5-6
            ym = Y0 + depth(t) * PPM
            ma = ease((t - T[4] - 0.3) / 0.2) * (1 - ease((t - t_s6 + 0.3) / 0.3))
            c.set_source_rgba(*YEL, 0.9 * ma)
            c.set_line_width(5)
            c.move_to(210, ym)
            c.line_to(800, ym)
            c.stroke()
            c.arc(250, ym, 16, 0, 2 * math.pi)
            c.fill()
        w1 = wt(4, "one")
        if w1 - 0.1 <= t < T[5]:
            b = ease((t - w1 + 0.1) / 0.1) * (1 - ease((t - T[5] + 0.3) / 0.3))
            pop = 1 + 0.2 * max(0.0, 1 - (t - w1) / 0.18)
            c.save()
            c.translate(540, 960)
            c.scale(pop, pop)
            text(c, "+1 ATM", 0, 0, 150, fill=YEL, sw=20, alpha=b)
            text(c, "EVERY 10 M", 0, 85, 70, sw=11, alpha=b)
            c.restore()

    def final(c, t):
        a = ease((t - T[6] + 0.1) / 0.25)
        c.set_source_rgba(0.0, 0.01, 0.05, a)
        c.paint()
        for (x0, label, num, when, col, big_) in ((60, "SURFACE", "1", wt(6, "surface"), (1, 1, 1), False),
                                                  (500, "BOTTOM", "1,000+", wt(6, "over"), YEL, True)):
            if t < when - 0.05:
                continue
            k = ease((t - when + 0.05) / 0.12)
            pop = 1 + 0.25 * max(0.0, 1 - (t - when) / 0.2)
            c.save()
            c.translate(x0 + 200, 880)
            c.scale(pop, pop)
            rounded_rect(c, -200, -230, 400, 400, 40)
            c.set_source_rgba(0.06, 0.12, 0.25, 0.9 * k)
            c.fill()
            text(c, label, 0, -150, 56, fill=BLU, sw=8, alpha=k)
            text(c, num, 0, 0, 120 if big_ else 170, fill=col, sw=16, alpha=k)
            text(c, "ATM", 0, 110, 80, fill=col, sw=12, alpha=k)
            c.restore()

    def draw(c, t, tot):
        sh = 0.0
        if 0 <= t - t_land < 0.3:
            sh = 14 * (1 - (t - t_land) / 0.3)
        w = wt(6, "over")
        if 0 <= t - w < 0.3:
            sh = max(sh, 16 * (1 - (t - w) / 0.3))
        c.save()
        c.translate(sh * math.sin(t * 90), sh * math.cos(t * 70))
        if t < T[2] + 0.25:
            descent(c, t, 1.0)
        if t >= T[2]:
            diagram(c, t, ease((t - T[2]) / 0.25))
        if t >= t_s6 - 0.4:
            final(c, t)
        c.restore()
        ga = 1 - ease((t - t_s6 + 0.1) / 0.25)
        if ga > 0:
            gauge(c, t, ga)
        top_chip(c)
        text(c, "DEEPEST OCEAN PRESSURE", 640, 130, 50, fill=(1, 1, 1), sw=9)
        if t < 2.3:
            a = ease(t / 0.1) * (1 - ease((t - 1.9) / 0.4))
            text(c, "1,000x", 540, 880, 230, fill=YEL, sw=28, alpha=a)
        draw_caption2(c, chunks, t, hi=HI, y=CAPY)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 8)
        c.fill()

    MUSIC = (os.path.join(os.getcwd(), "Dark Fog.mp3"), 0.0)
    ev = [("bass-rumble-long", 0.3, 0.5), ("tone-ding-high", wt(1, "10,935"), 0.5),
          ("whoosh-medium-medium", T[2] - 0.05, 0.45), ("faller-2s-strong", t_fall, 0.6),
          ("impact-heavy-hard", t_land, 0.8), ("whoosh-slow-hard", t_rew0, 0.35),
          ("cinematic-slam-big", wt(6, "over"), 0.8)]
    return voice, draw, MUSIC, ev, total


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total = build()
    print("total", round(total, 1))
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
    render_video(draw, total, "ev_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "ev_raw.wav", music_gain=0.4, duck=0.55)
    finish("ev_video.mp4", "ev_raw.wav", "everest_pressure.mp4")
    print("done")
