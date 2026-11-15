"""v4: small cyan "10 M" label T[4]..T[4]+.48 under BILLIONS (10 METERS no longer on screen then). v3 (= v2, "10 METERS" cyan 11.29-12.37 s checked; output v3.mp4). v2 (revision): zoom 1.00->1.08 on Earth+ring 3-5 s, LOOK UP from T[6], big() pop on COMMENT BELOW.
What if Earth had rings like Saturn? (narrated, code-rendered). Run from jobs/<job>/short-02/:
python ../../../whatif/s_saturn_rings_02_v4.py [--dry] [--frames 0,3,...]
21 Earths = 270,000 km / 12,742 km (a calculation, not a sourced figure). The ring around Earth is imaginary;
the hairline and its magnified bar are not to scale (10 m would be far thinner than a pixel)."""
import sys, math, random
from engine import *
import engine

engine.TEMPO = 1.07  # brief 1.18 gave 20.1 s vs the 22 s target; the target prevails
VOICE_ = "en-US-EmmaMultilingualNeural"
LINES = [
    "What if Earth had rings like Saturn?",
    "Saturn's rings stretch about 270,000 kilometers across.",
    "That is roughly 21 Earths side by side.",
    "But they are only about 10 meters thick.",
    "They are made of billions of chunks of ice.",
    "Some chunks are grain-sized, some are mountain-sized.",
    "Would you look up, or hide? Comment below.",
]
GAPS = [0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.1]
HI = {"21", "earths", "10", "meters"}
WHT, CY, YEL = (1, 1, 1), (0.35, 0.9, 1.0), (1, 0.88, 0.15)
_text = engine.text  # draw_caption2 paints key words yellow; the brief wants cyan
engine.text = lambda c, s, x, y, size, fill=(1, 1, 1), **k: _text(c, s, x, y, size, fill=CY if fill == YEL else fill, **k)

EX, EY, ER, A_RING = 540, 980, 190, 400  # Earth and ring half-width (ring spans x 140..940)
ROW_Y, DISC_R, N_ROW, ZOOM0 = 900, 380, 21, 5  # ZOOM0: start of the pull-back zoom  # face-on ring: 21 Earths across its diameter
DX = 2 * DISC_R / N_ROW
TAU = 2 * math.pi
rng = random.Random(7)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.6), rng.uniform(0, 6)) for _ in range(160)]
RING = [(rng.uniform(0, TAU), rng.uniform(0.6, 1.0), rng.uniform(1.5, 4.0)) for _ in range(420)]
LAND = [(rng.random(), rng.uniform(-0.6, 0.6), rng.uniform(0.25, 0.5)) for _ in range(5)]
DISC = [(rng.uniform(0, TAU), rng.random(), rng.uniform(1.5, 4.0)) for _ in range(600)]
CHUNKS = [(rng.random(), rng.random(), rng.uniform(5, 26), rng.uniform(0, TAU), rng.uniform(-2, 2)) for _ in range(150)]
SHAPE = [(i * TAU / 8, rng.uniform(0.65, 1.0)) for i in range(8)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def big(c, s, x, y, size, fill, t, t0, a=1.0):  # text with a pop at t0
    k = 1 + 0.2 * max(0.0, 1 - (t - t0) / 0.18)
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    text(c, s, 0, 0, size, fill=fill, sw=size * 0.14, alpha=a)
    c.restore()


def earth(c, x, y, r, t, a=1.0):
    g = cairo.RadialGradient(x - r * .35, y - r * .35, r * .1, x, y, r)
    g.add_color_stop_rgba(0, .35, .7, 1, a)
    g.add_color_stop_rgba(1, .04, .15, .45, a)
    c.save()
    c.arc(x, y, r, 0, TAU)
    c.clip_preserve()
    c.set_source(g)
    c.fill()
    c.set_source_rgba(.2, .6, .3, .9 * a)
    for bx, by, bs in LAND:
        c.save()
        c.translate(x + (((bx + t * .05) % 1) - .5) * 2.6 * r, y + by * r)
        c.scale(1.5, .8)
        c.arc(0, 0, r * bs * .5, 0, TAU)
        c.fill()
        c.restore()
    c.restore()
    c.set_source_rgba(.5, .8, 1, .5 * a)
    c.set_line_width(max(1.5, r * .05))
    c.arc(x, y, r, 0, TAU)
    c.stroke()


def ring_half(c, t, grow, front, a):  # ring drawn outward as `grow` goes 0 -> 1; back half sits behind the planet
    if grow <= 0 or a <= 0:
        return
    c.save()
    c.rectangle(0, EY if front else 0, W, (H - EY) if front else EY)
    c.clip()
    rc = A_RING * (.55 + .45 * grow)
    c.save()
    c.translate(EX, EY)
    c.scale(1, .27)
    for i in range(7):
        r = A_RING * (.62 + .055 * i)
        k = max(0, min(1, (rc - r) / (A_RING * .05)))
        c.set_source_rgba(.75, .9, 1, (.18 + .07 * (i % 3)) * k * a)
        c.set_line_width(A_RING * .058)
        c.arc(0, 0, r, 0, TAU)
        c.stroke()
    c.restore()
    for th0, f, s in RING:
        r = A_RING * f
        th = th0 + t * .5 * f ** -1.5
        if r > rc or (math.sin(th) > 0) != front:
            continue
        c.set_source_rgba(.9, .97, 1, .85 * a)
        c.arc(EX + r * math.cos(th), EY + .27 * r * math.sin(th), s, 0, TAU)
        c.fill()
    c.restore()


def poly(c, x, y, r, rot, a=1.0):  # one ice chunk
    pts = [(x + r * f * math.cos(an + rot), y + r * f * math.sin(an + rot)) for an, f in SHAPE]
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgba(.82, .93, 1, a)
    c.fill_preserve()
    c.set_source_rgba(1, 1, 1, .9 * a)
    c.set_line_width(max(1, r * .05))
    c.stroke()
    if r > 40:  # shaded facet on big chunks
        c.move_to(x, y)
        for p in pts[3:7]:
            c.line_to(*p)
        c.close_path()
        c.set_source_rgba(.3, .5, .8, .45 * a)
        c.fill()


def field(c, t, ya, yb, k, n, a):  # drifting ice chunks in a horizontal band
    if a <= 0:
        return
    for fx, fy, s, rot, rs in CHUNKS[:n]:
        sp = s * k
        x = (fx * (W + 160) - t * (30 + 6 * sp)) % (W + 160) - 80
        poly(c, x, ya + (yb - ya) * fy, sp, rot + rs * t, a)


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

    t_ring, t_270, t_row, t21 = 0.3, wt(1, "270,000"), wt(1, "kilometers"), wt(2, "21")
    c0 = t_row + 0.4  # counter starts at 1
    t5 = c0 + (t21 - c0) * 0.35
    tg, tm = wt(5, "grain-sized"), wt(5, "mountain-sized")
    t_cta = wt(6, "comment")

    def count(t):  # Earths across the ring, growing outward from Earth: 1 -> 5 -> 21 (odd values)
        if t < c0:
            return 1
        if t < t5:
            return 1 + 2 * int(2 * (t - c0) / (t5 - c0))
        if t < t5 + 0.2:
            return 5
        if t < t21:
            return 5 + 2 * int(8 * (t - t5 - 0.2) / (t21 - t5 - 0.2))
        return 21

    def cn(t):  # smooth version of count(), drives the ring radius and the pull-back zoom
        if t < c0:
            return 1.0
        if t < t5:
            return lerp(1, 5, (t - c0) / (t5 - c0))
        if t < t5 + 0.2:
            return 5.0
        return lerp(5, 21, min(1.0, (t - t5 - 0.2) / (t21 - t5 - 0.2)))

    TK = [next(g / 100 for g in range(3000) if (count(g / 100) - 1) // 2 >= k) for k in range(11)]

    def draw(c, t, tot):
        c.save()
        s = 1 + 0.05 * t / tot  # slow push-in on the whole world
        c.translate(540, 960)
        c.scale(s, s)
        c.translate(-540, -960)
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, .02, .02, .09)
        g.add_color_stop_rgb(1, .06, .03, .15)
        c.set_source(g)
        c.paint()
        for x, y, r, ph in STARS:
            c.set_source_rgba(1, 1, 1, .45 + .45 * math.sin(t * 2.2 + ph))
            c.arc((x - t * 4 * r) % W, y, r, 0, TAU)
            c.fill()
        # Earth + ring (hook, "270,000 km", and the closing question)
        if t < t_row + .5 or t >= T[6]:
            k = ease((t - t_row) / .5) if t < T[6] else 0
            zr = 1 + .08 * ease((t - 3) / 2) * (1 - k) if t < T[6] else 1  # push-in 3-5 s, released as Earth shrinks
            c.save()
            c.translate(EX, EY)
            c.scale(zr, zr)
            c.translate(-EX, -EY)
            ra = 1 - k if t < T[6] else ease((t - T[6]) / .4)
            grow = ease((t - t_ring) / .9) if t < T[6] else 1
            ring_half(c, t, grow, False, ra)
            earth(c, EX, lerp(EY, ROW_Y, k), lerp(ER, (DX / 2 - 1.5) * ZOOM0, k), t, 1 if t < T[6] else ra)
            ring_half(c, t, grow, True, ra)
            da = ease((t - t_270) / .4)
            if t_270 <= t < t_row + .5 and da > 0:  # "270,000 km" dimension line under the ring
                c.set_source_rgba(1, 1, 1, ra)
                c.set_line_width(8)
                for sx in (-1, 1):
                    c.move_to(540, 1170)
                    c.line_to(540 + sx * A_RING * da, 1170)
                    c.move_to(540 + sx * A_RING * da, 1145)
                    c.line_to(540 + sx * A_RING * da, 1195)
                c.stroke()
            c.restore()
        # face-on ring grows outward with the Earth count, then tips edge-on (the cross-section cut) at T[3]
        if t_row <= t < T[4] + .6:
            n = count(t)
            cut = ease((t - T[3]) / .3)
            sy = lerp(1, .004, cut)
            rd = DISC_R if t >= T[3] else DX * cn(t) / 2
            zs = 1 if t >= T[3] else max(1, min(ZOOM0, 21 / cn(t)))
            da = ease((t - t_row - .5) / .3)  # after the big Earth has landed in the middle
            c.save()  # pull-back: the ring starts zoomed in on one Earth
            c.translate(EX, ROW_Y)
            c.scale(zs, zs)
            c.translate(-EX, -ROW_Y)
            c.save()
            c.translate(EX, ROW_Y)
            c.scale(1, sy)
            c.arc(0, 0, rd, 0, TAU)
            c.set_source_rgba(.6, .85, 1, .22 * (1 - cut) * da)
            c.fill_preserve()
            c.restore()
            c.set_source_rgba(.85, .95, 1, .9 * da)
            c.set_line_width(lerp(4, 3, cut))
            c.stroke()
            for th0, u, s_ in DISC:
                th = th0 + t * .6 * (1.2 - u)
                c.set_source_rgba(.9, .97, 1, .8 * (1 - cut) * da)
                c.arc(EX + rd * (.08 + .92 * u) * math.cos(th), ROW_Y + sy * rd * (.08 + .92 * u) * math.sin(th), s_ / zs ** .5, 0, TAU)
                c.fill()
            if sy > .05:
                for j in range(-((n - 1) // 2), (n - 1) // 2 + 1):
                    if j or t >= t_row + .5:
                        c.save()
                        c.translate(EX + j * DX, ROW_Y)
                        c.scale(1, sy)
                        earth(c, 0, 0, (DX / 2 - 1.5) * (min(1, (t - TK[abs(j)]) / .12) if j else 1), t + j, 1)
                        c.restore()
            c.restore()
        # magnifier on the hairline (T[3]) that grows into the ice field (T[4])
        f, af = ease((t - T[4]) / .5), 1 - ease((t - T[6]) / .4)
        rc = lerp(230, 1500, f) * ease((t - T[3] - .3) / .3)
        if rc > 1 and af > 0:
            c.save()
            c.arc(540, ROW_Y, rc, 0, TAU)
            c.clip_preserve()
            c.set_source_rgba(.01, .02, .07, .96 * af)
            c.fill()
            if f < 1:
                c.set_source_rgba(.6, .85, 1, .35 * (1 - f) * af)
                c.rectangle(0, ROW_Y - 30, W, 60)
                c.fill()
                field(c, t, ROW_Y - 30, ROW_Y + 30, .9, 40, (1 - f) * af)
            field(c, t, 640, 1260, 1.0, 150, f * af)
            c.restore()
            if f < 1:
                c.set_source_rgba(*CY, af * (1 - f))
                c.set_line_width(8)
                c.arc(540, ROW_Y, rc, 0, TAU)
                c.stroke()
                c.set_line_width(7)  # bracket: this bar is the 10 m
                for x0, y0, x1, y1 in ((700, -30, 700, 30), (686, -30, 714, -30), (686, 30, 714, 30)):
                    c.move_to(x0, ROW_Y + y0)
                    c.line_to(x1, ROW_Y + y1)
                c.stroke()
        if T[5] <= t < T[6]:  # one chunk: grain-sized, then mountain-sized
            ha = ease((t - (tg - .3)) / .2) * (1 - ease((t - T[6] + .3) / .3))
            hr = 8 if t < tm else lerp(8, 340, ease((t - tm) / .7))
            poly(c, 540, 940, hr, t * .8, ha)
            if t < tm:
                c.set_source_rgba(*YEL, ha)
                c.set_line_width(6)
                c.arc(540, 940, 36 + 6 * math.sin(t * 8), 0, TAU)
                c.stroke()
        c.restore()
        top_chip(c)
        # one big text per shot, top slot
        if t < T[1] - .05:  # hook, readable from frame 0
            a = 1 - ease((t - (T[1] - .35)) / .3)
            k = 1 + .06 * max(0.0, 1 - t / .2)
            c.save()
            c.translate(540, 480)
            c.scale(k, k)
            text(c, "WHAT IF EARTH", 0, -90, 120, alpha=a, sw=19)
            text(c, "HAD RINGS?", 0, 100, 165, fill=YEL, alpha=a, sw=26)
            c.restore()
        elif t < t_270 - .05:
            big(c, "SATURN'S RINGS", 540, 450, 120, WHT, t, T[1] + .05, ease((t - T[1]) / .1))
        elif t < t_row + .3:
            big(c, "270,000 KM", 540, 450, 150, WHT, t, t_270, 1 - ease((t - t_row) / .3))
        elif c0 <= t < T[3] - .02:
            n = count(t)
            big(c, f"{n} × EARTH", 540, 450, 150, CY if n == 21 else WHT, t, t21 if n == 21 else (t5 if n == 5 else -9))
        elif T[3] <= t < T[4] - .05:
            big(c, "ONLY", 540, 330, 90, WHT, t, T[3] + .2, ease((t - T[3] - .2) / .1))
            if t >= wt(3, "10"):
                big(c, "10 METERS", 540, 490, 170, CY, t, wt(3, "10"))
        elif T[4] <= t < T[5] - .05:
            big(c, "BILLIONS", 540, 430, 170, WHT, t, T[4] + .15, ease((t - T[4] - .15) / .05))
            if t < T[4] + .5:  # keeps the 10 m fact on screen until 12.9 s
                big(c, "10 M", 540, 560, 90, CY, t, T[4])
            if t >= T[4] + .6:
                big(c, "OF ICE CHUNKS", 540, 560, 100, CY, t, T[4] + .6)
        elif T[5] <= t < T[6] - .05:
            if t < tm - .05:
                big(c, "GRAIN-SIZED", 540, 450, 130, WHT, t, tg - .3, ease((t - tg + .3) / .05))
            else:
                big(c, "MOUNTAIN-SIZED", 540, 450, 110, YEL, t, tm - .05, ease((t - tm + .05) / .05))
        elif t >= T[6]:
            big(c, "LOOK UP", 540, 400, 150, WHT, t, T[6])  # from the start of the line: no empty 0:18 gap
            if t >= wt(6, "hide") - .25:
                big(c, "OR HIDE?", 540, 570, 150, YEL, t, wt(6, "hide") - .25)
        draw_caption2(c, chunks, t, hi=HI)
        if t >= t_cta:
            k = 1 + .04 * math.sin(t * 6)
            c.save()
            c.translate(540, 1530)
            c.scale(k, k)
            big(c, "COMMENT BELOW", 0, 0, 100, YEL, t, t_cta)
            c.restore()

    MUSIC = (os.path.join(HERE_MUSIC, "Mesmerizing Galaxy Loop.mp3"), MUSIC_START)
    ev = [("shimmer-medium-bright", t_ring + .1, .5), ("time-stopwatch", c0, .5),
          ("tone-ding-high", t5, .5), ("tone-ding-high", t21, .6), ("whoosh-medium-hard", T[3], .55)]
    return voice, draw, MUSIC, ev, total


HERE_MUSIC = os.getcwd()  # the track is downloaded in the Short's own folder
MUSIC_START = 0.5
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
    render_video(draw, total, "rings_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "rings_raw.wav", music_gain=MUSIC_GAIN, duck=0.6)
    finish("rings_video.mp4", "rings_raw.wav", "v4.mp4")
    print("done")
