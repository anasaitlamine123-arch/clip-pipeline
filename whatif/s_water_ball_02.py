"""All of Earth's water in one ball (scale Short). Sizes are exact ratios of the stated km:
Earth 12,742 / Moon 3,474 / all water 1,385 / lake+river fresh water 56 (own calculation from USGS volumes).
Run: python s_water_ball_02.py [--dry] [--frames 0.2,5.0]"""
import sys, math, os
from engine import *
import engine

engine.TEMPO = float(os.environ.get("WB_TEMPO", "1.16"))
LINES = [
    "All of Earth's water would fit in a ball less than half as wide as the Moon.",
    "That ball is about 1,385 kilometers across.",
    "It counts the oceans, ice caps, lakes, rivers, groundwater, and even water in the air.",
    "Now take only the fresh water in lakes and rivers.",
    "That ball is about 56 kilometers across.",
    "The oceans hold about 96.5 percent of all Earth's water.",
    "Earth looks like a water world, but beside the planet itself, that water is a speck.",
]
GAPS = [0.3, 0.25, 0.3, 0.25, 0.3, 0.3, 0.3]
HI = {"1,385", "56", "96.5", "percent", "half", "moon", "speck"}
EARTH_KM, MOON_KM, WATER_KM, FRESH_KM = 12742.0, 3474.0, 1385.0, 56.0
YEL, WHT, BLU, CYN = (1, 0.88, 0.15), (1, 1, 1), (0.45, 0.75, 1), (0.3, 1, 0.85)
PARTS = [("OCEANS", (0.2, 0.5, 1)), ("ICE CAPS", (0.8, 0.95, 1)), ("LAKES", (0.3, 0.9, 0.9)),
         ("RIVERS", (0.4, 0.8, 0.5)), ("GROUNDWATER", (0.7, 0.5, 0.9)), ("VAPOR", (1, 0.75, 0.4))]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def disc(c, x, y, r, col, a=1.0, glow=0.0):
    if a <= 0 or r <= 0:
        return
    if glow:
        g = cairo.RadialGradient(x, y, r * 0.8, x, y, r * glow)
        g.add_color_stop_rgba(0, *col, 0.45 * a)
        g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g)
        c.arc(x, y, r * glow, 0, 2 * math.pi)
        c.fill()
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.35, r * 0.1, x, y, r)
    g.add_color_stop_rgba(0, min(1, col[0] + 0.35), min(1, col[1] + 0.35), min(1, col[2] + 0.2), a)
    g.add_color_stop_rgba(1, col[0] * 0.55, col[1] * 0.55, col[2] * 0.8, a)
    c.set_source(g)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, start=0.5, voice="en-US-AvaMultilingualNeural")
    chunks = []
    for ww in WORDS:
        chunks += phrase_chunks(ww)

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    S1 = 0.06  # px per km, phase 1 (Earth 764 px, water 83 px, Moon 208 px)
    t_ball = wt(0, "fit")
    t_moon = wt(0, "less") - 0.5
    t_half = wt(0, "half")
    t_b = T[1]            # phase B: zoom into the ball
    t_c = T[3]            # phase C: fresh water
    t_small = T[4] - 0.05
    t_d = T[5]            # phase D: gauge
    t_e = T[6]            # phase E: final Earth
    end = total
    rng = random.Random(3)
    STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.2), rng.uniform(0, 6)) for _ in range(90)]

    def bg(c, t):
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.02, 0.03, 0.10)
        g.add_color_stop_rgb(1, 0.0, 0.01, 0.04)
        c.set_source(g)
        c.paint()
        for sx, sy, sr, ph in STARS:
            c.set_source_rgba(1, 1, 1, 0.3 + 0.3 * math.sin(t * 1.6 + ph))
            c.arc(sx, sy, sr, 0, 2 * math.pi)
            c.fill()

    def label(c, s, x, y, size, col=WHT, a=1.0):
        text(c, s, x, y, size, fill=col, sw=size * 0.14, alpha=a)

    def pop_of(t, t0):
        return 1 + 0.2 * max(0.0, 1 - (t - t0) / 0.18)

    def draw(c, t, tot):
        bg(c, t)
        fa = ease((t - t_b) / 0.5)  # leave phase A
        # ---------- phase A: Earth, water ball, Moon (true proportions) ----------
        aA = 1 - fa
        if aA > 0:
            ex, ey = 540, 690
            er = EARTH_KM * S1 / 2
            disc(c, ex, ey, er, (0.12, 0.3, 0.55), 0.9 * aA, glow=1.25)
            label(c, "EARTH  12,742 KM", ex, ey - er - 24, 44, BLU, aA)
            mk = ease((t - t_moon) / 0.6)
            mr = MOON_KM * S1 / 2
            mx, my = lerp(1350, 735, mk), 1130
            wr = WATER_KM * S1 / 2
            if t >= t_ball:
                k = ease((t - t_ball) / 0.35)
                mv = ease((t - t_moon - 0.1) / 0.7)
                wx, wy = lerp(ex, 380, mv), lerp(ey, 1130, mv)
                disc(c, wx, wy, wr * pop_of(t, t_ball) * k, (0.25, 0.6, 1), aA, glow=2.4)
                if mv > 0.98:
                    label(c, "WATER", wx, wy + wr + 46, 40, WHT, aA)
            if mk > 0:
                disc(c, mx, my, mr, (0.62, 0.62, 0.66), aA * mk)
                label(c, "MOON  3,474 KM", mx, my - mr - 28, 40, WHT, aA * mk)
            if t >= t_half:  # 40 percent counter
                a = ease((t - t_half) / 0.15) * aA
                y0 = 1300
                c.save()
                c.translate(540, y0)
                pp = pop_of(t, t_half)
                c.scale(pp, pp)
                label(c, "40%", 0, 0, 92, YEL, a)
                c.restore()
        # ---------- phase B: zoom into the ball, legend ----------
        bA = ease((t - t_b) / 0.5) * (1 - ease((t - t_c) / 0.4))
        # phase C: big ball shrinks to 520 px, small one appears
        k_c = ease((t - t_c) / 0.9)
        k_c2 = ease((t - t_d) / 0.5)  # fades into the gauge
        if t >= t_b and t < t_d + 0.5:
            alpha = ease((t - t_b) / 0.5) * (1 - k_c2)
            D_big = lerp(lerp(120, 640, ease((t - t_b) / 0.7)), 520, k_c)
            cy = lerp(700, 640, k_c)
            cx = 540
            r = D_big / 2
            disc(c, cx, cy, r, (0.2, 0.5, 1), alpha, glow=1.18)
            # component arcs light up with the words of line 3
            if T[2] - 0.1 <= t < t_c + 0.4:
                keys = ["oceans", "ice", "lakes", "rivers", "groundwater", "air"]
                for i, ((nm, col), kk) in enumerate(zip(PARTS, keys)):
                    t0 = wt(2, kk)
                    if t < t0:
                        continue
                    on = ease((t - t0) / 0.2)
                    a0 = -math.pi / 2 + i * math.pi / 3
                    c.set_source_rgba(*col, alpha * on * (1 - k_c * 0.4))
                    c.set_line_width(26)
                    c.set_line_cap(cairo.LINE_CAP_BUTT)
                    c.arc(cx, cy, r + 20, a0 + 0.04, a0 + math.pi / 3 - 0.04)
                    c.stroke()
                    cxl, cyl = i % 2, i // 2  # chips under the ball
                    chx, chy = 300 + cxl * 440, 1090 + cyl * 78 - 0 * on
                    pp = 1 + 0.2 * max(0, 1 - (t - t0) / 0.2)
                    c.save()
                    c.translate(chx, chy)
                    c.scale(pp, pp)
                    disc(c, -150, -14, 14, col, alpha * on)
                    label(c, nm, 25, 0, 50, WHT, alpha * on * (1 - k_c))
                    c.restore()
            if T[1] <= t < t_c:  # 1,385 km measure line across the ball
                a = ease((t - wt(1, "1,385")) / 0.15) * (1 - ease((t - t_c) / 0.3)) * alpha
                if a > 0:
                    c.set_source_rgba(*YEL, a)
                    c.set_line_width(7)
                    c.move_to(cx - r, cy)
                    c.line_to(cx + r, cy)
                    c.stroke()
                    for sx in (-r, r):
                        c.move_to(cx + sx, cy - 24)
                        c.line_to(cx + sx, cy + 24)
                        c.stroke()
                    pp = pop_of(t, wt(1, "1,385"))
                    c.save()
                    c.translate(cx, cy - 20)
                    c.scale(pp, pp)
                    label(c, "1,385 KM", 0, 0, 130, YEL, a)
                    c.restore()
            if t >= t_c:  # tiny fresh-water ball at the same scale
                ks = ease((t - t_small) / 0.3)
                sr = FRESH_KM / WATER_KM * D_big / 2
                sx_, sy_ = 880, cy - r * 0.2
                if ks > 0:
                    disc(c, sx_, sy_ - 0, max(sr, 1) * (1 + 0.8 * max(0, 1 - (t - t_small) / 0.3)), CYN, ks * alpha, glow=5)
                    c.set_source_rgba(*CYN, ks * alpha * 0.8)
                    c.set_line_width(4)
                    c.arc(sx_, sy_, sr + 22, 0, 2 * math.pi)
                    c.stroke()
                    t56 = wt(4, "56")
                    pp = pop_of(t, t56)
                    c.save()
                    c.translate(540, 1130)
                    c.scale(pp, pp)
                    label(c, "56 KM", 0, 0, 150, CYN, ks * alpha)
                    c.restore()
                    label(c, "LAKES + RIVERS", 540, 1215, 46, WHT, ks * alpha)
                    label(c, "FRESH WATER", sx_ - 20, sy_ + 70, 36, CYN, ks * alpha)
        # ---------- phase D: 96.5 percent gauge ----------
        if t_d <= t < t_e + 0.3:
            a = ease((t - t_d - 0.2) / 0.3) * (1 - ease((t - (t_e - 0.1)) / 0.35))
            gx, gw, gy = 100, 880, 800
            fk = ease((t - wt(5, "about")) / 0.9) * 0.965
            c.set_source_rgba(1, 1, 1, 0.2 * a)
            rounded_rect(c, gx, gy, gw, 90, 30)
            c.fill()
            c.set_source_rgba(0.2, 0.5, 1, a)
            if fk > 0.01:
                rounded_rect(c, gx, gy, gw * fk, 90, 30)
                c.fill()
            label(c, "OCEANS", gx + 140, gy + 68, 50, WHT, a)
            pp = pop_of(t, wt(5, "96.5"))
            c.save()
            c.translate(540, 700)
            c.scale(pp, pp)
            label(c, "96.5%", 0, 0, 160, YEL, a)
            c.restore()
            label(c, "OF ALL EARTH'S WATER", 540, 960, 56, WHT, a)
        # ---------- phase E: final Earth, speck of water ----------
        if t >= t_e:
            a = ease((t - t_e) / 0.4)
            s2 = 700 / EARTH_KM  # Earth 700 px
            ex, ey = 540, 760
            disc(c, ex, ey, EARTH_KM * s2 / 2, (0.12, 0.3, 0.55), 0.9 * a, glow=1.2)
            wr = WATER_KM * s2 / 2
            kk = ease((t - t_e - 0.3) / 0.3)
            wr2 = WATER_KM * s2 / 2 * 1
            disc(c, ex, ey, wr2 * kk * pop_of(t, t_e + 0.3), (0.25, 0.6, 1), a, glow=2.4)
            fr = FRESH_KM * s2 / 2
            label(c, "EARTH", ex, ey - 350 - 26, 44, BLU, a)
            label(c, "ALL ITS WATER", ex + 150, ey + 195, 40, WHT, a * kk)
            c.set_source_rgba(1, 1, 1, 0.8 * a * kk)
            c.set_line_width(3)
            c.move_to(ex + 40, ey + 40)
            c.line_to(ex + 120, ey + 160)
            c.stroke()
        top_chip(c)
        label(c, "ALL EARTH'S WATER, ONE BALL", 540, 235, 52, WHT)
        draw_caption2(c, chunks, t, hi=HI)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 8)
        c.fill()

    ev = [("pop-large-in", t_ball, 0.5), ("whoosh-medium-medium", t_moon + 0.2, 0.5),
          ("bass-808-medium", wt(0, "less"), 0.6), ("pop-large-in", wt(1, "1,385"), 0.4),
          ("pop-large-in", T[2], 0.3), ("whoosh-medium-medium", t_small, 0.5),
          ("tone-ding-high", wt(4, "56"), 0.5), ("pop-large-in", wt(5, "96.5"), 0.4),
          ("shimmer-medium-bright", t_e, 0.55)]
    MUSIC_START = float(os.environ.get("WB_MUSIC", "3.9"))
    MUSIC = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jobs", "2026-11-14-shorts-en",
                          "short-02", "wallpaper.mp3"), MUSIC_START)
    return voice, draw, MUSIC, ev, total, T, WORDS


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total, T, WORDS = build()
    nw = sum(len(l.split()) for l in LINES)
    vd = (T[-1] + 0 - T[0])
    print("total", round(total, 1), "words", nw, "T", [round(x, 1) for x in T])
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
    gain = float(os.environ.get("WB_GAIN", "0.36"))
    render_video(draw, total, "wb_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "wb_raw.wav", music_gain=gain, duck=0.6)
    finish("wb_video.mp4", "wb_raw.wav", "water_ball_02.mp4")
    print("done")
