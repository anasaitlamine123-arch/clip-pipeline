"""WHAT IF a city had no night? Tromso (69.65 N) at the June solstice and the December one.
Sun path = own calculation: elevation = asin(sin(lat)sin(dec) + cos(lat)cos(dec)cos(H)), dec = +/-23.44 deg
(midnight sun ~68 days, sun-below-horizon ~49 days, upper limb -0.83 deg; stated as "about two months" / "about seven weeks").
Run from jobs/<job>/short-NN/: python ../../../whatif/s_city_no_night_04.py [--dry] [--frames 3,9]"""
import sys, math, os
import numpy as np
from engine import *
import engine

engine.TEMPO = float(os.environ.get("CN_TEMPO", "1.18"))
LINES = [
    "What if a city never had a night?",
    "In Tromso, Norway, it nearly does.",
    "From May to July, the sun does not set for about two months.",
    "At midnight, it still hangs above the horizon.",
    "Then winter flips the switch.",
    "For about seven weeks, the sun never rises.",
    "Your body clock might struggle with both.",
    "So endless day is real, but only for part of the year.",
]
GAPS = [0.3, 0.25, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3]
HI = {"night", "tromso", "two", "months", "midnight", "flips", "seven", "weeks", "never", "part"}
YEL, WHT, BLU = (1, 0.88, 0.15), (1, 1, 1), (0.5, 0.75, 1)
LAT, DEC, HOR, K = math.radians(69.65), math.radians(23.44), 1050, 16  # K px per degree of elevation


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def mix(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


def sun_pos(h):  # solstice sun (summer) at clock hour h -> x, y, elevation deg
    H = math.radians(15 * (h - 12))
    e = math.degrees(math.asin(math.sin(LAT) * math.sin(DEC) + math.cos(LAT) * math.cos(DEC) * math.cos(H)))
    return 540 + 380 * math.sin(H), HOR - 30 - e * K, e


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

    t_mid, t_months = wt(3, "midnight"), wt(2, "months")
    t_flip, t_weeks, t_bar = T[4], wt(5, "weeks"), T[6]
    KEYS = [(0, 12), (T[2], 12), (t_mid - 0.6, 22.5), (t_mid, 24), (t_mid + 0.9, 24.4), (T[4], 36)]
    kt, kh = zip(*KEYS)
    rng = random.Random(5)
    STARS = [(rng.uniform(0, W), rng.uniform(0, HOR - 80), rng.uniform(0.8, 2.4), rng.uniform(0, 6)) for _ in range(110)]
    BLD, x = [], -20
    while x < W + 20:  # skyline: low in the middle so the midnight sun stays visible
        bw = rng.uniform(55, 110)
        mid = 1 - abs(x + bw / 2 - 540) / 540
        BLD.append((x, bw, 10 + (1 - mid) ** 1.5 * rng.uniform(80, 230) * 0.9 + rng.uniform(0, 25), rng.random()))
        x += bw + rng.uniform(0, 6)

    def label(c, s, x, y, size, col=WHT, a=1.0):
        text(c, s, x, y, size, fill=col, sw=size * 0.14, alpha=a)

    def pop_of(t, t0):
        return 1 + 0.2 * max(0.0, 1 - (t - t0) / 0.18)

    def draw(c, t, tot):
        h = float(np.interp(t, kt, kh))
        sx, sy, e = sun_pos(h + 0.15 * math.sin(t * 2) * (t < T[2]))
        w = ease((t - t_flip) / 0.7)  # 0 = summer, 1 = winter dark
        g = max(0.0, min(1.0, e / 25))
        top = mix(mix((0.2, 0.25, 0.5), (0.25, 0.55, 0.95), g), (0.02, 0.03, 0.10), w)
        bot = mix(mix((1.0, 0.6, 0.3), (0.7, 0.88, 1.0), g), (0.16, 0.22, 0.42), w)
        gr = cairo.LinearGradient(0, 0, 0, HOR)
        gr.add_color_stop_rgb(0, *top)
        gr.add_color_stop_rgb(1, *bot)
        c.set_source(gr)
        c.paint()
        for px, py, pr, ph in STARS:
            c.set_source_rgba(1, 1, 1, w * (0.3 + 0.3 * math.sin(t * 1.6 + ph)))
            c.arc(px, py, pr, 0, 2 * math.pi)
            c.fill()
        # sun path: faint full loop, bright trail up to the current hour
        if T[2] - 0.4 < t < t_flip + 0.3 and w < 1:
            a = ease((t - T[2] + 0.4) / 0.4) * (1 - w)
            c.set_line_width(6)
            c.set_dash([4, 20])
            c.set_source_rgba(1, 1, 1, 0.35 * a)
            for i, hh in enumerate(np.linspace(12, 36, 90)):
                px, py, _ = sun_pos(hh)
                (c.move_to if i == 0 else c.line_to)(px, py)
            c.stroke()
            c.set_dash([])
            c.set_source_rgba(*YEL, 0.85 * a)
            c.set_line_width(9)
            for i, hh in enumerate(np.linspace(12, max(12.01, min(h, 36)), 70)):
                px, py, _ = sun_pos(hh)
                (c.move_to if i == 0 else c.line_to)(px, py)
            c.stroke()
        if w < 1:  # the sun, always above the horizon line in summer
            sc = 1 + 0.15 * max(0.0, 1 - (t - t_mid) / 0.3) * (t >= t_mid)
            glow_circle(c, sx, sy, 52 * sc, mix((1, 0.8, 0.25), (1, 0.55, 0.15), 1 - g), 1 - w, glow=2.6)
        elif t < t_bar + 0.3:  # winter: the sun stays just below the horizon (ghost)
            a = ease((t - t_flip - 0.5) / 0.5) * (1 - ease((t - t_bar) / 0.3)) * 0.55
            sc2 = 1 + 0.06 * math.sin(t * 3)
            c.set_source_rgba(1, 0.75, 0.3, a * 0.5)
            c.arc(540, HOR - 8, 52 * sc2, 0, 2 * math.pi)
            c.set_line_width(5)
            c.set_dash([10, 12])
            c.stroke()
            c.set_dash([])
        # ground + city
        c.set_source_rgb(0.04, 0.05, 0.09)
        c.rectangle(0, HOR, W, H - HOR)
        c.fill()
        dark = 0.06 + 0.9 * w  # windows light up only when it is dark
        for bx, bw, bh, r in BLD:
            c.set_source_rgb(0.05 + 0.03 * r, 0.06 + 0.03 * r, 0.11 + 0.04 * r)
            c.rectangle(bx, HOR - bh, bw, bh + 2)
            c.fill()
            c.set_source_rgba(1, 0.85, 0.45, dark * 0.9)
            for wy in range(int(HOR - bh + 12), HOR - 8, 22):
                for wx in range(int(bx + 8), int(bx + bw - 12), 17):
                    if (wx * 7 + wy * 3) % 5 < 3:
                        c.rectangle(wx, wy, 8, 11)
            c.fill()
        # labels
        a1 = ease((t - T[1]) / 0.4)
        label(c, "TROMSO, NORWAY", 540, 1135, 60, WHT, a1)
        label(c, "69.6\u00b0 NORTH, INSIDE THE ARCTIC CIRCLE", 540, 1200, 36, BLU, a1)
        # clock
        if T[2] - 0.1 <= t < t_flip:
            a = ease((t - T[2] + 0.1) / 0.3) * (1 - ease((t - t_flip + 0.3) / 0.3))
            hh = h % 24
            s = f"{int(hh):02d}:{int(hh % 1 * 60):02d}"
            big = t_mid <= t < t_mid + 1.2
            pp = pop_of(t, t_mid) if big else 1
            sz = 190 if big else 120
            c.save()
            c.translate(540, 700)
            c.scale(pp, pp)
            label(c, s, 0, 0, sz, YEL if big else WHT, a)
            c.restore()
            if big and t - t_mid > 0.25:
                label(c, "SUN STILL UP", 540, 800, 64, WHT, a * ease((t - t_mid - 0.25) / 0.2))
            if t >= t_months and t < t_mid:
                label(c, "MAY - JULY: ABOUT 2 MONTHS", 540, 820, 50, WHT, a * ease((t - t_months) / 0.2))
        # winter text
        if t_flip <= t < t_bar + 0.3:
            a = ease((t - t_flip - 0.3) / 0.4) * (1 - ease((t - t_bar) / 0.3))
            label(c, "WINTER", 540, 560, 90, BLU, a)
            if t >= t_weeks:
                pp = pop_of(t, t_weeks)
                c.save()
                c.translate(540, 760)
                c.scale(pp, pp)
                label(c, "~7 WEEKS", 0, 0, 120, BLU, a)
                c.restore()
                label(c, "NO SUNRISE", 540, 850, 56, WHT, a * ease((t - t_weeks) / 0.2))
        # year bar
        if t >= t_bar:
            a = ease((t - t_bar) / 0.4)
            gx, gw, gy = 100, 880, 520
            c.set_source_rgba(1, 1, 1, 0.22 * a)
            rounded_rect(c, gx, gy, gw, 70, 20)
            c.fill()
            k = ease((t - t_bar - 0.2) / 0.6)
            for d0, d1, col in ((138, 205, YEL), (0, 14, BLU), (331, 365, BLU)):
                c.set_source_rgba(*col, a)
                c.rectangle(gx + gw * d0 / 365, gy, gw * (d1 - d0) / 365 * k, 70)
                c.fill()
            for i, m in enumerate("JFMAMJJASOND"):
                label(c, m, gx + gw * (i + 0.5) / 12, gy + 120, 40, WHT, a * 0.9)
            label(c, "ONE YEAR IN TROMSO", 540, gy - 40, 50, WHT, a)
            ya = a * ease((t - T[7]) / 0.3)
            label(c, "SUN NEVER SETS: ABOUT 2 MONTHS", 540, gy + 230, 46, YEL, ya)
            label(c, "SUN NEVER RISES: ABOUT 7 WEEKS", 540, gy + 295, 46, BLU, ya)
        top_chip(c)
        label(c, "A CITY WITH NO NIGHT?", 540, 235, 52, WHT)
        draw_caption2(c, chunks, t, hi=HI)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 8)
        c.fill()

    ev = [("whoosh-medium-medium", 0.55, 0.45), ("pop-large-in", T[1] + 0.3, 0.4),
          ("time-clock", T[2] + 0.2, 0.5), ("tone-ding-high", t_months, 0.4),
          ("impact-deep-hard", t_mid, 0.75), ("shimmer-medium-bright", t_mid + 0.2, 0.4),
          ("whoosh-slow-hard", t_flip, 0.5), ("bass-sub-drop-medium", t_flip + 0.1, 0.6),
          ("pop-large-in", t_weeks, 0.4), ("pop-large-in", t_bar + 0.2, 0.4),
          ("shimmer-long-soft", T[7], 0.5)]
    MUSIC = (os.path.join(os.getcwd(), "frozen.mp3"), 0.0)  # starts from silence: no usable drop, placed at 0
    return voice, draw, MUSIC, ev, total, T, WORDS


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total, T, WORDS = build()
    nw = sum(len(l.split()) for l in LINES)
    vdur = WORDS[-1][-1][2] - WORDS[0][0][1]
    print("total", round(total, 1), "words", nw, "wpm", round(nw / vdur * 60), "T", [round(x, 1) for x in T])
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
    gain = float(os.environ.get("CN_GAIN", "2.5"))
    render_video(draw, total, "cn_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "cn_raw.wav", music_gain=gain, duck=0.5)
    out = os.environ.get("CN_OUT", r"C:\Users\Anas Ait Lamine\clip-pipeline\renders\whatif_city_no_night_04_final_14LUFS.mp4")
    finish("cn_video.mp4", "cn_raw.wav", out)
    print("done", out)
