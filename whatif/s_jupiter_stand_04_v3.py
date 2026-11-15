"""What if you could stand on Jupiter? (narrated, code-rendered). Run from jobs/<job>/short-04/:
python ../../../whatif/s_jupiter_stand_04_v3.py [--dry] [--frames 0,3,...]
Numbers: 24.8 m/s2 = 2.5 g at the 1-bar cloud level (brief); 70 kg x 2.5 = about 175 kg is a calculation, not a measurement.
The weight counter is a metaphor for gravity. No photo of Jupiter: everything is drawn."""
import sys, math, random
from engine import *
import engine

engine.TEMPO = 1.05  # brief said 1.18 but gave 19.9 s vs the 22 s target; the target prevails
LINES = [
    "What if you could stand on Jupiter?",
    "There is no solid ground, only clouds.",
    "Gravity there is about two and a half times Earth's.",
    "A 70-kilogram person would feel like about 175 kilograms.",
    "The pressure keeps rising as you sink deeper.",
    "Every move would take a lot more effort.",
    "Would you float, or sink? Comment below.",
]
GAPS = [0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.1]
HI, HI3 = {"175", "kilograms", "float", "sink", "below"}, {"two", "and", "a", "half"}
YEL, WHT, BLU, RED = (1, 0.88, 0.15), (1, 1, 1), (0.6, 0.85, 1), (1, 0.3, 0.3)
CREAM, ORG, BRN, WHI, RUST = (0.93, 0.84, 0.68), (0.78, 0.45, 0.24), (0.55, 0.28, 0.18), (0.96, 0.9, 0.8), (0.7, 0.38, 0.2)
DEEP = (0.22, 0.05, 0.06)
COLS = [CREAM, ORG, BRN, WHI, RUST]
DISK, GY = (540, 1130), 1000  # planet disk centre; deck line = person's feet in the side view
rng = random.Random(7)
STARS = [(rng.uniform(0, W), rng.uniform(0, GY), rng.uniform(0.8, 2.4), rng.uniform(0, 6)) for _ in range(150)]
BANDS = [(COLS[i % 5], -1.0 + i * 0.21, rng.uniform(10, 26), rng.uniform(0, 6), rng.uniform(0.4, 1.3)) for i in range(11)]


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


def wave_poly(c, top, amp, ph, sp, t):  # band whose top edge is a moving wave, filled down past the screen
    c.move_to(0, H + 40)
    for x in range(0, W + 41, 40):
        c.line_to(x, top + amp * math.sin(x * 0.011 + ph + t * sp))
    c.line_to(W, H + 40)
    c.fill()


def person(c, x, fy, sx, sy, lean, arms, a=1.0):  # white-outlined dark silhouette, 310 px tall at scale 1
    c.save()
    c.translate(x, fy)
    c.scale(sx, sy)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for col, wd in (((1, 1, 1), 46), ((0.06, 0.05, 0.14), 30)):
        c.set_source_rgba(*col, a)
        c.set_line_width(wd)
        c.move_to(-28, 0)
        c.line_to(0, -130)
        c.line_to(28, 0)
        c.stroke()
        c.save()
        c.translate(0, -130)
        c.rotate(lean)
        c.move_to(0, 0)
        c.line_to(0, -100)
        for sd, ar in ((-1, arms[0]), (1, arms[1])):
            c.move_to(0, -90)
            c.line_to(sd * (50 + 12 * ar), -15 - 80 * ar)
        c.stroke()
        c.arc(0, -138, wd * 0.5 + 13, 0, 2 * math.pi)
        c.fill()
        c.restore()
    c.restore()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS)
    chunks = []
    for i, ww in enumerate(WORDS):
        cs = phrase_chunks(ww)
        if i == 6:  # the yellow card carries "COMMENT BELOW"
            cs = [ch for ch in cs if ch[0][0].lower() != "comment"]
        for ch in cs:  # a number must not show before it is spoken
            k = next((j for j, w in enumerate(ch) if w[0].strip(".,") == "175"), 0)
            chunks += [ch[:k], ch[k:]] if k else [ch]

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    cut = T[2] - 0.1  # cut to the cross-section
    t_clouds, t_g0, t_g1 = wt(1, "clouds"), T[2] + 0.1, wt(2, "half") + 0.15
    t_a, t_e = wt(3, "70-kilogram"), wt(3, "175")
    STEPS = [(t_a, 70), (lerp(t_a, t_e, 0.45), 100), (lerp(t_a, t_e, 0.75), 150), (t_e, 175)]
    t_com = wt(6, "comment")
    t_two, CUTS = wt(2, "two"), [T[1], T[5] + 1.0]  # hard cuts (flash + punch-in) inside the long beats
    p_sq = lambda t: 0.5 - 0.5 * math.cos(2 * math.pi * (t - T[5]) / 1.4)  # knee bend cycle in the effort beat

    def stage(t):  # (grav in g, kg step index or -1)
        g = lerp(1.0, 2.5, ease((t - t_g0) / (t_g1 - t_g0)))
        return g, max([i for i, (ts, _) in enumerate(STEPS) if t >= ts], default=-1)

    def disk(c, t):  # Jupiter drawn as bands clipped to a circle, diving in until it fills the screen
        u = min(1.0, t / cut)
        if t >= T[1]:
            u = 0.25 + 0.75 * u  # cut: the dive jumps closer
        r = 480 * (1 + 0.3 * u + 1.5 * u ** 4)
        cx, cy = DISK
        c.save()
        c.arc(cx, cy, r, 0, 2 * math.pi)
        c.clip()
        c.set_source_rgb(*CREAM)
        c.paint()
        for col, f, amp, ph, sp in BANDS:
            c.set_source_rgb(*col)
            wave_poly(c, cy + r * f, amp, ph, sp, t)
        c.save()  # storm
        c.translate(cx + 0.3 * r * math.sin(0.35 * t + 1), cy + 0.32 * r)
        c.scale(2, 1)
        c.set_source_rgb(0.72, 0.2, 0.14)
        c.arc(0, 0, 0.1 * r, 0, 2 * math.pi)
        c.fill()
        c.restore()
        sh = cairo.RadialGradient(cx - 0.2 * r, cy - 0.25 * r, 0.4 * r, cx, cy, r)
        sh.add_color_stop_rgba(0, 0, 0, 0, 0)
        sh.add_color_stop_rgba(1, 0, 0, 0, 0.6)
        c.set_source(sh)
        c.paint()
        c.restore()

    def strata(c, t, dep):  # side view: space above the cloud deck, layers below that darken with depth
        hz = GY - dep
        g = cairo.LinearGradient(0, 0, 0, max(hz, 1))
        g.add_color_stop_rgb(0, 0.02, 0.02, 0.09)
        g.add_color_stop_rgb(1, 0.85, 0.5, 0.28)
        c.set_source(g)
        c.paint()
        for (x, y, r, ph) in STARS:
            c.set_source_rgba(1, 1, 1, 0.8 * (0.45 + 0.45 * math.sin(t * 2.2 + ph)))
            c.arc(x, y - dep, r, 0, 2 * math.pi)
            c.fill()
        for i in range(0, 17):
            top = hz + i * 210
            if top > H + 30:
                break
            c.set_source_rgb(*mix(COLS[i % 5], DEEP, min(1.0, i / 12)))
            wave_poly(c, top, 14, i * 1.7, 0.6 + 0.25 * (i % 3), t)
        if hz > -150:  # puffy cloud top
            c.set_source_rgb(0.97, 0.92, 0.84)
            for k in range(12):
                px = (k * 130 + t * 30) % 1300 - 110
                c.arc(px, hz + 8, 55 + 14 * (k % 3), 0, 2 * math.pi)
                c.fill()
        c.set_source_rgba(0, 0, 0, 0.2 * ease(dep / 1100))
        c.paint()

    def draw(c, t, tot):
        sh = 14 * math.sin(t * 70) * max(0.0, 1 - (t - t_e) / 0.35) if t >= t_e else 0
        c.save()
        s = 1 + 0.05 * t / tot + sum(0.07 * max(0.0, 1 - (t - tc) / 0.3) for tc in CUTS if t >= tc)  # push-in + cut punch
        c.translate(540 + sh, 960)
        c.scale(s, s)
        c.translate(-540, -960)
        g, si = stage(t)
        kk = ease((g - 1) / 1.5)
        if t < cut:
            c.set_source_rgb(0.02, 0.02, 0.07)
            c.paint()
            for (x, y, r, ph) in STARS:
                c.set_source_rgba(1, 1, 1, 0.5 + 0.4 * math.sin(t * 2.2 + ph))
                c.arc(x, y, r, 0, 2 * math.pi)
                c.fill()
            disk(c, t)
            sink = 50 * ease((t - T[1] - 0.3) / 1.6)  # "no solid ground": you sink into the cloud puff
            person(c, 540, 1060 + sink, 1, 1, 0, (0.15 + 0.1 * math.sin(t * 3), 0.2))
            c.set_source_rgb(0.97, 0.92, 0.84)
            for dx, dy, rr in ((-110, 0, 55), (-50, -10, 70), (30, -5, 75), (100, 5, 60), (0, 15, 80)):
                c.arc(540 + dx + 6 * math.sin(t * 1.3 + dx), 1088 + dy, rr, 0, 2 * math.pi)
                c.fill()
        else:
            dep = 1100 * ease((t - (T[4] - 0.1)) / (T[6] - T[4] + 0.2)) + 60 * max(0.0, t - T[6])
            strata(c, t, dep)
            fy, lean, arms, sx, sy = GY, 0.04 * kk, (0.15, 0.15), 1 + 0.12 * kk, 1 - 0.13 * kk
            if T[2] <= t < T[3]:  # gravity arrows pulling down, more of them as g rises
                n = 1 + int(4 * kk)
                for col in (260, 820):
                    for j in range(n):
                        ay = 620 + ((t * 420 + j * 150) % 750)
                        c.set_source_rgba(*RED, 0.8 * ease((750 - (ay - 620)) / 150))
                        c.set_line_width(14)
                        c.move_to(col - 40, ay - 20)
                        c.line_to(col, ay + 20)
                        c.line_to(col + 40, ay - 20)
                        c.stroke()
            if T[4] <= t < T[5]:
                lean, arms = 0.15, (0.3 + 0.2 * math.sin(t * 3), 0.3 + 0.2 * math.cos(t * 3))
            elif T[5] <= t < T[6]:  # slow heavy effort
                lean = 0.28 + 0.06 * math.sin(t * 2)
                sy, sx = sy - 0.16 * p_sq(t), sx + 0.1 * p_sq(t)  # knees bend
                arms = (0.5 + 0.5 * math.sin(t * 2.4), 0.5 + 0.5 * math.sin(t * 2.4 + math.pi))
            elif t >= T[6]:  # float or sink: bobbing
                fy = GY + 70 * math.sin((t - T[6]) * 2.2)
                lean, arms = 0.05, (0.9, 0.9)
            person(c, 540, fy, sx, sy, lean, arms)
            if T[4] - 0.1 <= t < T[6] - 0.1:  # pressure gauge rising on the left
                a = ease((t - T[4] + 0.1) / 0.2) * (1 - ease((t - (T[6] - 0.4)) / 0.25))
                p = 0.1 + 0.9 * math.ceil(5 * ease((t - T[4]) / (T[6] - T[4]))) / 5  # gauge jumps one step at a time
                c.set_source_rgba(0, 0, 0, 0.5 * a)
                c.rectangle(80, 640, 70, 620)
                c.fill()
                c.set_source_rgba(*mix(YEL, RED, p), a)
                c.rectangle(86, 1254 - 608 * p, 58, 608 * p)
                c.fill()
        c.restore()
        for tc in (cut, *CUTS):  # cut flash
            if tc <= t < tc + 0.15:
                c.set_source_rgba(1, 0.95, 0.85, 0.8 * (1 - (t - tc) / 0.15))
                c.paint()
        top_chip(c)
        if t < T[1]:  # hook, readable from frame 0, sharp until 2.0 s
            a = 1 - ease((t - 2.0) / 0.08)
            k = 1 + 0.15 * max(0.0, 1 - t / 0.2)
            c.save()
            c.translate(540, 480)
            c.scale(k, k)
            text(c, "WHAT IF YOU", 0, -140, 130, alpha=a, sw=19)
            text(c, "STOOD ON", 0, 10, 160, alpha=a, sw=22)
            text(c, "JUPITER?", 0, 170, 150, fill=YEL, alpha=a, sw=24)
            c.restore()
        if T[1] <= t < cut:
            if t < t_clouds:
                big(c, "NO SOLID", 540, 400, 150, WHT, t, T[1])
                big(c, "GROUND", 540, 560, 160, YEL, t, T[1])
            else:
                big(c, "ONLY", 540, 400, 150, WHT, t, t_clouds)
                big(c, "CLOUDS", 540, 560, 160, YEL, t, t_clouds)
        if T[2] <= t < T[3]:
            a = ease((t - T[2]) / 0.12) * (1 - ease((t - (T[3] - 0.3)) / 0.2))
            text(c, "GRAVITY", 540, 310, 66, fill=BLU, sw=9, alpha=a)
            if t < t_two:
                gv = lerp(1.0, 2.5, ease((t - (t_two - 0.4)) / 0.4))  # starts at 1.0 g, climbs to 2.5 g on "two"
                text(c, f"{gv:.1f} g", 540, 520, 190, fill=YEL, sw=26, alpha=a)
            else:  # 2.5 g: pop, then a heartbeat so the number is never still
                big(c, "2.5 g", 540, 520, 190 * (1 + 0.03 * math.sin(t * 7)), RED, t, t_two, a)
        if T[3] <= t < T[4] + 0.1:
            a = ease((t - T[3]) / 0.12)
            text(c, "YOUR WEIGHT", 540, 310, 66, fill=BLU, sw=9, alpha=a)
            if si >= 0:
                big(c, f"{STEPS[si][1]} KG", 540, 520, 190, RED if si == 3 else (WHT if si == 0 else YEL), t, STEPS[si][0], a)
        if T[4] <= t < T[5]:
            big(c, "PRESSURE", 540, 470, 120, WHT, t, T[4])
            big(c, "RISING", 540, 610, 140, YEL, t, T[4] + 0.3, ease((t - T[4] - 0.3) / 0.05))
        if T[5] <= t < T[6]:
            big(c, "MORE", 540, 470, 120, WHT, t, T[5])
            big(c, "EFFORT", 540, 610, 140, YEL, t, T[5] + 0.3, ease((t - T[5] - 0.3) / 0.05))
        if t >= T[6]:
            big(c, "FLOAT", 540, 450, 160, YEL, t, T[6])
            big(c, "OR SINK?", 540, 610, 150, WHT, t, T[6] + 0.6, ease((t - T[6] - 0.6) / 0.05))
        draw_caption2(c, chunks, t, hi=HI3 if T[2] <= t < T[3] else HI)
        if t >= t_com:
            k = 1 + 0.04 * math.sin(t * 6)
            c.save()
            c.translate(540, 1530)
            c.scale(k, k)
            text(c, "COMMENT BELOW", 0, 0, 100, fill=YEL, sw=14)
            c.restore()

    MUSIC = (os.path.join(HERE_MUSIC, "Impact Moderato.mp3"), 2.0)  # track is silent until 2.0 s (music_probe)
    ev = [("pop-large-in", 0.1, 0.45), ("pop-large-in", T[1], 0.4), ("whoosh-fast-hard", cut, 0.5),
          ("time-stopwatch", t_a, 0.5), ("impact-deep-hard", t_e, 0.8),
          ("bass-rumble-medium", T[4], 0.7), ("pop-large-in", t_com, 0.4)]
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
    render_video(draw, total, "jup_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "jup_raw.wav", music_gain=MUSIC_GAIN, duck=0.6)
    finish("jup_video.mp4", "jup_raw.wav", "v3.mp4")
    print("done")
