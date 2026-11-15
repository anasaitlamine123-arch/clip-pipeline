"""What if you could run at the speed of sound? v8 (narrated, code-rendered). Run from jobs/<job>/short-05/:
python ../../../whatif/s_sound_speed_05_v8.py [--dry] [--frames 0,3,...]
Facts: sound ~343 m/s in air at 20 C (not measured here); 343 x 3.6 = 1,235 km/h and 1,235 / 1.609 = 767 mph are calculations."""
import sys, math, random
from engine import *
import engine

engine.TEMPO = 1.35  # 1.18 gave 24.9 s; 22 s target prevails (~180 wpm)
VOICE_ = "en-US-JennyNeural"
LINES = [
    "What if you could run at the speed of sound?",
    "Sound travels about 343 meters every second in air.",
    "At 20 degrees Celsius, that is about 1,235 kilometers per hour.",
    "That is about 767 miles per hour.",
    "Every clap you hear travels at this speed.",
    "Your own voice moves that fast too.",
    "Could you outrun your own voice? Comment below.",
]
GAPS = [0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.1]
HI = {"343", "meters", "1,235", "kilometers"}
YEL, WHT, GRN, CYA = (1, 0.88, 0.15), (1, 1, 1), (0.3, 1, 0.5), (0.35, 0.85, 1)
_text = engine.text  # captions: the engine's highlight colour is yellow, the brief wants green
engine.text = lambda *a, **k: _text(*a, **{**k, "fill": GRN if k.get("fill") == YEL else k.get("fill", WHT)})
GX, GY, GR = 540, 740, 230  # gauge centre / radius
GROUND, RX, EX, EY = 1250, 640, 690, 1035  # track y, runner x, ring tangent point (runner's front, chest height)
RING_V, RING_LIFE = 420, 2.4
rng = random.Random(7)
LINES_SP = [(rng.uniform(0, 1600), rng.uniform(540, 1230), rng.uniform(0.6, 1.4), rng.uniform(0.15, 0.4)) for _ in range(26)]
STARS = [(rng.uniform(0, W), rng.uniform(0, 600), rng.uniform(0.8, 2.4), rng.uniform(0, 6)) for _ in range(60)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def mix(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def limb(c, p, a1, l1, a2, l2):  # two-segment limb; angles from straight down, forward = +x
    k = (p[0] + l1 * math.sin(a1), p[1] + l1 * math.cos(a1))
    c.move_to(*p)
    c.line_to(*k)
    c.line_to(k[0] + l2 * math.sin(a2), k[1] + l2 * math.cos(a2))
    c.stroke()


def runner(c, x, ph):
    bob = 7 * abs(math.sin(ph))
    hip, sh = (x, GROUND - 150 - bob), (x + 24, GROUND - 255 - bob)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_width(30)
    c.set_source_rgb(*YEL)
    for q in (math.pi, 0):  # back leg first
        th = 0.9 * math.sin(ph + q)
        limb(c, hip, th, 78, th - 0.5 - 0.9 * max(0.0, math.sin(ph + q + 1.3)), 78)
    c.move_to(*hip)
    c.line_to(*sh)
    c.stroke()
    c.arc(sh[0] + 14, sh[1] - 40, 27, 0, 2 * math.pi)
    c.fill()
    c.set_line_width(22)
    for q in (math.pi, 0):
        th = -0.95 * math.sin(ph + q)
        limb(c, (sh[0], sh[1] + 8), th, 60, th + 1.5, 58)


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, voice=VOICE_)
    chunks = []
    for i, ww in enumerate(WORDS):
        if i < 5:  # the last line stays on screen as big text instead of a caption
            chunks += phrase_chunks(ww)
    chunks[[ch[0][0] for ch in chunks].index("That")] = [(w, max(t0, 11.93), t1) for w, t0, t1 in chunks[[ch[0][0] for ch in chunks].index("That")]]  # "THAT IS ABOUT 767 MILES" appears when the voice says 767 (11.91 s)

    ksw = [ch for ch in chunks if ch[0][0] == "kilometers"][0]  # caption says km/h only until the screen switches to MPH (10.4 s)
    ksw[-1] = (ksw[-1][0], ksw[-1][1], 10.28)

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    tc = wt(2, "1,235") + 0.24  # counter lands inside the spoken "1,235" (8.71-9.13 s); holds 1.45 s at most before the 10.4 s switch
    SW = 10.4  # unit switch
    CUTS = [T[1], 4.0, T[2], tc, SW, T[4], T[5], T[6]]  # hard cuts (flash + new framing): no gap between two cuts exceeds 4 s
    ta, tb = T[1] - 0.15, T[2] - 0.1
    KF = [(0.15, 0), (ta, 100), (tb, 500), (tc, 1235)]  # no plateau: the counter never stalls

    def kmh(t):
        if t >= tc:
            return 1235.0
        for (t0, v0), (t1, v1) in zip(KF, KF[1:]):
            if t < t1:
                return lerp(v0, v1, max(0.0, (t - t0) / (t1 - t0)))
        return 0.0

    N = int(total / 0.01) + 2  # integrate speed once: scroll distance and leg phase
    SCR, PH = [0.0], [0.0]
    for i in range(1, N):
        v = kmh(i * 0.01)
        SCR.append(SCR[-1] + (250 + 1.1 * v) * 0.01)
        PH.append(PH[-1] + (8 + 0.008 * v) * 0.01)
    t767 = wt(3, "767")  # the counter lands on 767 as the voice says it
    TR = wt(2, "kilometers")  # rings start on "kilometers per hour", so the screen moves after the counter lands
    n_rings = int((total - TR - 0.3) / 0.9) + 1
    RINGS = [TR + 0.15 + 0.9 * i for i in range(n_rings)]

    def big(t):  # (value, unit, gauge fraction): km/h ramp to 1,235, then at the cut MPH counts up to 767 and stays
        if t < SW:
            return kmh(t), "KM/H", kmh(t) / 1235
        k = ease((t - SW) / (t767 - SW))
        return 767 * k, "MPH", k

    DM = t767 - SW

    def dist(t):  # metres run since the unit switch, integrating the MPH shown (767 mph = 343 m/s)
        x = (t - SW) / DM
        return 343 * DM * (x ** 3 - x ** 4 / 2) if x < 1 else 343 * (DM / 2 + t - t767)

    def label(c, t, t0, t1, rows, a_out=0.15):
        if not t0 - 0.02 <= t < t1:
            return
        a = (1.0 if t0 == 0 else ease((t - t0) / 0.08)) * (1 - ease((t - (t1 - a_out)) / a_out))
        k = 1 + 0.08 * max(0.0, 1 - (t - t0) / 0.18)
        c.save()
        c.translate(540, 330)
        c.scale(k, k)
        for s, y, size, fill in rows:
            text(c, s, 0, y - 330, size, fill=fill, sw=size * 0.15, alpha=a)
        c.restore()

    def draw(c, t, tot):
        v = kmh(t)
        val, unit, frac = big(t)
        n = sum(t >= x for x in CUTS)
        i = min(N - 1, int(t / 0.01))
        shake = 12 * math.sin(t * 90) * max(0.0, 1 - (t - tc) / 0.4) if t >= tc else 0
        c.save()
        s = 1 + 0.05 * t / tot + 0.05 * max([max(0.0, 1 - (t - ts) / 0.25) if t >= ts else 0 for ts in T[1:6]])  # push-in + punch at each cut
        s *= 1.1 if n % 2 else 1.0  # new framing after each cut
        c.translate(540 + shake + (-30 if n % 2 else 0), 960 + shake * 0.6)
        c.scale(s, s)
        c.translate(-540, -960)
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.03, 0.04, 0.14)
        g.add_color_stop_rgb(0.7, 0.1, 0.12, 0.3)
        g.add_color_stop_rgb(1, 0.05, 0.05, 0.12)
        c.set_source(g)
        c.paint()
        for (x, y, r, ph) in STARS:
            c.set_source_rgba(1, 1, 1, 0.3 + 0.3 * math.sin(t * 2 + ph))
            c.arc(x, y, r, 0, 2 * math.pi)
            c.fill()
        c.set_line_width(5)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for (x0, y, sp, al) in LINES_SP:  # speed streaks, longer the faster
            ln = 40 + 0.4 * v
            x = 1300 - (x0 + SCR[i] * sp) % 1700
            c.set_source_rgba(1, 1, 1, al * min(1.0, v / 250))
            c.move_to(x, y)
            c.line_to(x + ln, y)
            c.stroke()
        # gauge
        c.set_line_width(36)
        c.set_source_rgba(1, 1, 1, 0.14)
        c.arc(GX, GY, GR, math.pi, 2 * math.pi)
        c.stroke()
        col = GRN if frac >= 1 else mix(CYA, YEL, frac)
        if frac >= 1:  # glow pulses once the number is reached
            c.set_source_rgba(*col, 0.22 + 0.12 * math.sin(t * 7))
            c.set_line_width(64)
            c.arc(GX, GY, GR, math.pi, 2 * math.pi)
            c.stroke()
        c.set_source_rgb(*col)
        c.set_line_width(36)
        c.arc(GX, GY, GR, math.pi, math.pi + math.pi * frac)
        c.stroke()
        text(c, f"{int(round(val)):,}", GX, GY + 20, 170, fill=GRN if frac >= 1 else WHT, sw=24)
        text(c, unit, GX, GY + 100, 62, fill=CYA, sw=10)
        if t >= tc:  # odometer: matches the speed shown; restarts from 0 at the switch to MPH
            d, e = (343 * (t - tc), t - tc) if t < SW else (dist(t), t - SW)
            text(c, f"{int(d):,} M IN {e:.1f} S", 330, GY + 185, 60, fill=CYA, sw=8)  # left of the runner's head
        # rings at the speed of sound: every ring's front stays at the runner, because the runner moves as fast as it does
        c.save()
        c.rectangle(0, 0, W, GROUND + 25)
        c.clip()
        for tr in RINGS:
            age = t - tr
            if 0 <= age < RING_LIFE:
                r = RING_V * age + 6
                c.set_source_rgba(*CYA, 0.75 * (1 - age / RING_LIFE))
                c.set_line_width(14)
                c.arc(EX - RING_V * age, EY, r, 0, 2 * math.pi)
                c.stroke()
        c.restore()
        # track
        c.set_source_rgb(0.55, 0.17, 0.16)
        c.rectangle(0, GROUND + 25, W, H)
        c.fill()
        c.set_source_rgba(1, 1, 1, 0.8)
        for yy in (GROUND + 25, 1470, 1650, 1830):
            c.rectangle(0, yy, W, 8)
            c.fill()
        c.set_source_rgba(1, 1, 1, 0.35)
        for k in range(-1, 9):  # sleeper marks scrolling left
            x = k * 170 - SCR[i] % 170
            c.rectangle(x, 1495, 70, 26)
            c.rectangle(x + 85, 1675, 70, 26)
            c.fill()
        c.save()
        c.translate(RX, GROUND)
        c.scale(1.15, 1.15)
        c.translate(-RX, -GROUND)
        runner(c, RX, PH[i])
        c.restore()
        c.restore()
        top_chip(c)
        # one big label per shot, top slot
        ov = 0.2  # each title ends 0.2 s after the next starts: no empty top slot
        label(c, t, 0, T[1] + ov, [("RUN AT THE", 300, 125, WHT), ("SPEED OF SOUND?", 440, 108, YEL)])
        label(c, t, T[1], T[2] + ov, [("343 M/S", 380, 160, GRN)])
        label(c, t, tc, SW, [("1,235 KM/H", 380, 135, GRN)])
        label(c, t, SW, t767, [("IN MPH", 380, 150, GRN)])  # title follows the gauge unit until the voice says 767
        label(c, t, t767, T[4] + ov, [("= 767 MPH", 380, 150, GRN)])
        label(c, t, T[4], T[5] + 0.05, [("EVERY CLAP", 300, 125, WHT), ("SAME SPEED", 440, 125, CYA)])
        label(c, t, T[5], T[6] + 0.05, [("YOUR VOICE", 262, 112, WHT), ("MOVES THAT FAST", 362, 100, CYA)])
        if t >= T[6]:  # ending question, up to the last frame
            k = 1 + 0.1 * max(0.0, 1 - (t - T[6]) / 0.18)  # smaller pop: stays x <= 940
            c.save()
            c.translate(540, 330)
            c.scale(k, k)
            text(c, "COULD YOU OUTRUN", 0, 262 - 330, 84, sw=14)
            text(c, "YOUR OWN VOICE?", 0, 362 - 330, 90, fill=YEL, sw=14)
            c.restore()
            k = 1 + 0.04 * math.sin(t * 6)
            c.save()
            c.translate(540, 1530)
            c.scale(k, k)
            text(c, "COMMENT BELOW", 0, 0, 100, fill=YEL, sw=14)
            c.restore()
        draw_caption2(c, chunks, t, hi=HI)
        if 0 <= t - tc < 0.15:
            c.set_source_rgba(1, 1, 1, 0.5 * (1 - (t - tc) / 0.15))
            c.paint()
        for ct in CUTS:
            if 0 <= t - ct < 0.12:
                c.set_source_rgba(1, 1, 1, 0.7 * (1 - (t - ct) / 0.12))
                c.paint()

    MUSIC = (os.path.join(HERE_MUSIC, "Chase.mp3"), 0.0)
    ev = [("time-stopwatch", 0.2, 0.35), ("whoosh-fast-hard", T[1], 0.4), ("whoosh-fast-hard", 4.0, 0.3), ("whoosh-fast-hard", T[2], 0.4),
          ("tone-ding-high", tc, 0.7), ("whoosh-fast-hard", T[3], 0.4), ("whoosh-fast-hard", T[4], 0.4),
          ("whoosh-fast-hard", T[5], 0.3), ("whoosh-fast-hard", T[6], 0.3)]
    ev += [("shimmer-medium-bright", r, 0.3) for r in RINGS]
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
    render_video(draw, total, "sound_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "sound_raw.wav", music_gain=MUSIC_GAIN, duck=0.6)
    finish("sound_video.mp4", "sound_raw.wav", "v8.mp4")
    print("done")
