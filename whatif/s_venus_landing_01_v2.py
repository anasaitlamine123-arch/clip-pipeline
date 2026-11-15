"""V2 (revision after verif+user reports) of s_venus_landing_01. What if you landed on Venus? (narrated, code-rendered). Run from jobs/<job>/short-01/:
python ../../../whatif/s_venus_landing_01.py [--dry] [--frames 0,3,...]
Numbers: ~92x Earth pressure, ~464 C surface (NASA Venus fact sheet), lead melts at 327 C."""
import sys, math, random
from engine import *
import engine

engine.TEMPO = 1.02  # brief 1.18 gave 19.1 s; the 22 s target prevails
VOICE_ = "en-US-BrianMultilingualNeural"  # brief wants Andrew, but the TTS service returns no audio for 3 of its lines (tested 15 nov.)
LINES = [
    "What if you landed on Venus?",
    "The air pressure is about 92 times Earth's.",
    "The surface reaches about 464 degrees Celsius.",
    "That is hot enough to melt lead.",
    "Lead melts at about 327 degrees.",
    "Your lander would have to survive all of that.",
    "Would you survive? Comment below.",
]
GAPS = [0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.1]
HI = {"464", "lead"}
YEL, WHT, RED = (1, 0.88, 0.15), (1, 1, 1), (1, 0.3, 0.2)
rng = random.Random(7)
MOTES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 6), rng.uniform(30, 90)) for _ in range(60)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def mix(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def big(c, s, x, y, size, fill, t, t0, a=1.0):  # text with a pop at t0
    k = 1 + 0.2 * max(0.0, min(1.0, 1 - (t - t0) / 0.18))
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    text(c, s, 0, 0, size, fill=fill, sw=size * 0.14, alpha=a)
    c.restore()


def venus(c, cx, cy, r, t):  # yellow-cloud disk, bands drift sideways
    g = cairo.RadialGradient(cx, cy, r * 0.9, cx, cy, r * 1.5)
    g.add_color_stop_rgba(0, 1, 0.7, 0.2, 0.55)
    g.add_color_stop_rgba(1, 1, 0.5, 0.1, 0)
    c.set_source(g)
    c.arc(cx, cy, r * 1.5, 0, 2 * math.pi)
    c.fill()
    c.save()
    c.arc(cx, cy, r, 0, 2 * math.pi)
    c.clip_preserve()
    g = cairo.RadialGradient(cx - r * 0.3, cy - r * 0.3, r * 0.1, cx, cy, r)
    g.add_color_stop_rgb(0, 1, 0.92, 0.6)
    g.add_color_stop_rgb(0.6, 0.92, 0.65, 0.22)
    g.add_color_stop_rgb(1, 0.4, 0.17, 0.05)
    c.set_source(g)
    c.fill()
    c.set_line_width(30)
    for i in range(11):
        by, sp = cy - r + (i + 0.3) * 2 * r / 11, 40 * (1 + i % 3)
        c.set_source_rgba(*((1, 0.95, 0.65) if i % 2 else (0.85, 0.45, 0.12)), 0.33)
        for x in range(int(cx - r), int(cx + r) + 25, 24):
            (c.move_to if x == int(cx - r) else c.line_to)(x, by + 14 * math.sin((x + t * sp) * 0.012 + i * 1.7))
        c.stroke()
    c.restore()


def lander(c, x, y, s, heat, t, shake=0.0):  # y = ground contact
    c.save()
    c.translate(x + shake * math.sin(t * 47), y + shake * 0.6 * math.sin(t * 61))
    c.scale(s, s)
    hull = mix((0.78, 0.8, 0.85), (1, 0.33, 0.06), heat)
    c.set_source_rgb(0.45, 0.45, 0.5)
    c.set_line_width(9)
    for sx in (-1, 1):
        c.move_to(sx * 45, -110)
        c.line_to(sx * 95, -4)
        c.move_to(sx * 95 - 20, -4)
        c.line_to(sx * 95 + 20, -4)
    c.move_to(0, -270)
    c.line_to(0, -325)
    c.stroke()
    c.set_source_rgb(*hull)
    c.rectangle(-70, -200, 140, 100)
    c.arc(0, -200, 70, math.pi, 2 * math.pi)
    c.fill()
    c.set_source_rgb(*mix((0.3, 0.55, 0.9), (1, 0.15, 0.05), heat))
    c.arc(0, -190, 28, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(1, 1, 0.6, 0.5 * heat)  # hull cracks glow as heat rises
    c.set_line_width(5)
    c.move_to(-60, -120)
    c.line_to(-20, -140)
    c.line_to(-10, -105)
    c.move_to(40, -250)
    c.line_to(25, -215)
    c.line_to(55, -200)
    c.stroke()
    c.restore()


def ground(c, t, glow):
    g = cairo.LinearGradient(0, 1100, 0, 1330)
    g.add_color_stop_rgb(0, *mix((0.35, 0.12, 0.04), (1, 0.45, 0.08), glow))
    g.add_color_stop_rgb(1, 0.08, 0.03, 0.02)
    c.set_source(g)
    c.rectangle(0, 1150, W, 190)
    c.fill()
    c.set_line_width(5)
    c.set_source_rgba(1, 0.75, 0.2, 0.35 + 0.2 * math.sin(t * 5))
    for i in range(5):  # glowing cracks, drifting
        x = (i * 230 + t * 30) % 1200 - 60
        c.move_to(x, 1180 + 20 * i)
        c.line_to(x + 90, 1195 + 20 * i)
        c.line_to(x + 140, 1180 + 20 * i)
    c.stroke()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, voice=VOICE_)
    chunks = []
    for i, ww in enumerate(WORDS):
        if i not in (0, 6):  # first and last lines are carried by the big hook and end card
            chunks += phrase_chunks(ww)

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    cut = [T[1] - 0.05, T[2] - 0.05, T[3] - 0.05, T[5] - 0.05, T[6] - 0.05]
    t92, t464, tm, t327w, tcom = wt(1, "92"), wt(2, "464"), wt(3, "melt"), wt(4, "327"), wt(6, "comment")
    ta, tb = T[2] + 0.2, max(t464 + 0.25, T[2] + 1.2)

    t327 = ta + 1.15  # counter 20 -> 327 (hold 0.4 s, flash) -> 464, as the brief asks
    th = t327 + 0.4

    def temp(t):
        if t < t327:
            return 20 + 307 * ease((t - ta) / (t327 - ta))
        return 327 if t < th else 327 + 137 * ease((t - th) / (tb - th))

    def pulse(t):  # heartbeat on the 464 reading: 1.00 -> 1.03 -> 1.00 over 0.5 s, every 0.8 s from 8.0 s
        return 1 + 0.03 * math.sin(math.pi * min(1.0, ((t - 8.0) % 0.8) / 0.5)) if t >= 8.0 else 1.0

    def draw(c, t, tot):
        p = sum(t >= x for x in cut)
        t0 = ([0] + cut)[p]
        t1 = (cut + [tot])[p]
        lt = t - t0
        bg_gradient(c, (0.16, 0.05, 0.02), (0.8, 0.36, 0.06))
        for (x, y, r, sp) in MOTES:  # drifting heat motes: nothing is ever still
            c.set_source_rgba(1, 0.8, 0.4, 0.25)
            c.arc((x + t * 15) % W, (y - t * sp) % H, r, 0, 2 * math.pi)
            c.fill()
        c.save()  # world: slow push-in + quick settle at each cut
        s = 1 + 0.05 * lt / (t1 - t0) + 0.08 * max(0.0, 1 - lt / 0.2)
        c.translate(540, 900)
        c.scale(s, s)
        c.translate(-540, -900)
        if p in (0, 5):
            venus(c, 540, 1020, 360 * (1 + 0.06 * max(0.0, min(1.0, (t - 19.0) / 2.8)) if p == 5 else 360), t)
        if p == 5:
            ly = lerp(820, 1010, ease(lt / 1.6))
            lander(c, 540, ly + 140, 0.8, 0.3 * ease(lt / 3), t, 2 * ease(lt - 1))
        if p == 1:  # pressure dial
            cx, cy, R = 540, 780, 290
            ang = lambda v: math.radians(135 + 2.7 * v)
            c.set_source_rgb(0.1, 0.05, 0.04)
            c.arc(cx, cy, R + 24, 0, 2 * math.pi)
            c.fill()
            c.set_source_rgb(0.95, 0.85, 0.5)
            c.set_line_width(10)
            c.arc(cx, cy, R + 24, 0, 2 * math.pi)
            c.stroke()
            c.set_source_rgba(1, 0.2, 0.1, 0.8)
            c.set_line_width(26)
            c.arc(cx, cy, R - 30, ang(70), ang(100))
            c.stroke()
            c.set_source_rgb(1, 1, 1)
            c.set_line_width(5)
            for v in range(0, 101, 10):
                c.move_to(cx + (R - 8) * math.cos(ang(v)), cy + (R - 8) * math.sin(ang(v)))
                c.line_to(cx + (R - 55) * math.cos(ang(v)), cy + (R - 55) * math.sin(ang(v)))
            c.stroke()
            k = ease((t - t92) / 0.3) if t >= t92 else 0
            v = 1 + 91 * k + (3 * math.sin(t * 38) * (1 - k) if t < t92 else 2.5 * math.sin(t * 40) * max(0.0, 1 - (t - t92) / 0.8))
            c.set_source_rgb(1, 0.9, 0.3)
            c.set_line_width(14)
            c.move_to(cx, cy)
            c.line_to(cx + (R - 70) * math.cos(ang(v)), cy + (R - 70) * math.sin(ang(v)))
            c.stroke()
            c.arc(cx, cy, 22, 0, 2 * math.pi)
            c.fill()
        if p == 2:  # thermometer
            c.save()
            c.translate(250, 810)
            c.scale(pulse(t), pulse(t))
            c.translate(-250, -810)
            T0, Y0, Y1 = temp(t), 1130, 480
            c.set_source_rgb(0.1, 0.05, 0.04)
            c.set_line_width(64)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(250, Y0)
            c.line_to(250, Y1)
            c.stroke()
            c.arc(250, 1190, 78, 0, 2 * math.pi)
            c.fill()
            c.set_source_rgb(1, 0.2 + 0.2 * (1 - T0 / 464), 0.08)
            c.set_line_width(36)
            c.move_to(250, 1190)
            c.line_to(250, Y0 - 650 * T0 / 500)
            c.stroke()
            c.arc(250, 1190, 56, 0, 2 * math.pi)
            c.fill()
            c.set_line_cap(cairo.LINE_CAP_BUTT)
            for d in range(0, 501, 100):
                text(c, str(d), 350, Y0 - 650 * d / 500 + 14, 44, sw=6)
            y327 = Y0 - 650 * 327 / 500
            fl = max(0.0, 1 - (t - t327) / 0.5) if t >= t327 else 0
            c.set_source_rgba(*YEL, 0.9)
            c.set_line_width(8 + 14 * fl)
            c.move_to(190, y327)
            c.line_to(310, y327)
            c.stroke()
            text(c, "LEAD MELTS", 120, y327 - 52, 38, fill=YEL, sw=6)
            text(c, "327°C", 120, y327 - 6, 50, fill=YEL, sw=7)
            c.restore()
        if p in (3, 4):  # lead block that melts
            gl = ease(lt / 2) if p == 3 else 1
            ground(c, t, gl)
            m = ease((t - tm) / (T[5] - 0.4 - tm))
            w, h = 320 * (1 + 0.25 * m), 250 * (1 - 0.8 * m)
            pw = 320 + 540 * m
            c.save()
            c.translate(540, 1150)
            c.set_source_rgba(*mix((0.7, 0.75, 0.85), (1, 0.6, 0.25), m), 0.95 * ease(m * 6))
            c.scale(pw / 2, 14 + 34 * m)  # molten puddle
            c.arc(0, 0, 1, 0, 2 * math.pi)
            c.fill()
            c.restore()
            g = cairo.LinearGradient(540 - w / 2, 0, 540 + w / 2, 0)
            g.add_color_stop_rgb(0, *mix((0.55, 0.6, 0.7), (1, 0.5, 0.2), m * 0.6))
            g.add_color_stop_rgb(0.5, *mix((0.85, 0.88, 0.95), (1, 0.7, 0.35), m * 0.6))
            g.add_color_stop_rgb(1, *mix((0.35, 0.4, 0.5), (0.9, 0.3, 0.1), m * 0.6))
            c.set_source(g)
            rounded_rect(c, 540 - w / 2, 1150 - h, w, h, 18 + 60 * m)
            c.fill()
            c.set_source_rgba(1, 1, 1, 0.5)
            text(c, "Pb", 540, 1150 - h / 2 + 30, 90 * (1 - m * 0.6), fill=(0.2, 0.22, 0.3), sw=0, alpha=1 - m)
            if m > 0:
                for i in range(6):  # drips
                    f = ((t * 1.3 + i * 0.37) % 1)
                    c.set_source_rgba(0.85, 0.88, 0.95, m * (1 - f))
                    c.arc(540 - w / 2 + 40 + i * (w - 80) / 5, 1150 - h + f * h, 11, 0, 2 * math.pi)
                    c.fill()
            for i in range(6):  # heat shimmer above the block
                c.set_source_rgba(1, 0.9, 0.6, 0.18)
                c.set_line_width(7)
                for j in range(14):
                    xx = 330 + i * 84 + 14 * math.sin(j * 0.9 - t * 5 + i)
                    (c.move_to if j == 0 else c.line_to)(xx, 1150 - h - 25 * j)
                c.stroke()
        if p == 4:
            lander(c, 540, 1150, 1.6, ease(lt / (t1 - t0)) * 0.9, t, 2 + 5 * ease(lt / (t1 - t0)))
        c.restore()
        top_chip(c)
        # text layer (unscaled, safe zone: x <= 940, bottom <= 1600)
        if p == 0:
            a = 1 - ease((t - (cut[0] - 0.3)) / 0.25)
            k = 1 + 0.06 * max(0.0, 1 - t / 0.2)  # smaller pop + size: right edge must stay under x = 940
            c.save()
            c.translate(520, 0)
            c.scale(k, k)
            text(c, "WHAT IF YOU", 0, 400, 138, alpha=a, sw=19)
            text(c, "LANDED ON", 0, 560, 138, alpha=a, sw=19)
            text(c, "VENUS?", 0, 740, 200, fill=YEL, alpha=a, sw=28)
            c.restore()
        if p == 1:
            text(c, "AIR PRESSURE", 540, 340, 90, fill=WHT, sw=13)
            if t < t92:
                text(c, "EARTH: 1×", 540, 1275, 120, fill=WHT, sw=17)
            else:
                big(c, "92×", 540, 1275, 220, RED, t, t92)
        if p == 2:
            text(c, "SURFACE TEMPERATURE", 540, 340, 66, fill=WHT, sw=10)
            hit = t >= t464
            c.save()
            c.translate(660, 860)
            c.scale(pulse(t), pulse(t))
            c.translate(-660, -860)
            big(c, f"{round(temp(t))}°C", 660, 860, 190 if not hit else 200, YEL if hit else WHT, t, t464 if hit else 0)
            c.restore()
        if p == 3:
            a = 1 - ease((t - (T[4] - 0.3)) / 0.25)
            if t < T[4] - 0.05:
                big(c, "HOT ENOUGH", 540, 380, 110, WHT, t, t0, a)
                big(c, "TO MELT", 540, 500, 110, WHT, t, t0 + 0.2, a)
                big(c, "LEAD", 540, 690, 190, YEL, t, tm, a * (1 if t >= tm - 0.05 else 0))
        if p == 3 and t >= T[4] - 0.05:
            big(c, "LEAD MELTS AT", 540, 420, 90, WHT, t, T[4])
            if t >= t327w - 0.05:
                big(c, "327°C", 540, 640, 200, YEL, t, t327w)
        if p == 4:
            big(c, "YOUR LANDER", 540, 380, 130, WHT, t, t0)
            big(c, "464°C + 92×", 540, 540, 110, YEL, t, t0 + 0.4, ease((t - t0 - 0.4) / 0.05))
        if p == 5:
            big(c, "WOULD YOU", 540, 400, 150, WHT, t, t0)
            big(c, "SURVIVE?", 540, 590, 200, YEL, t, t0 + 0.3, ease((t - t0 - 0.3) / 0.05))
            if t >= tcom:
                k = 1 + 0.04 * math.sin(t * 6)
                c.save()
                c.translate(540, 1530)
                c.scale(k, k)
                text(c, "COMMENT BELOW", 0, 0, 100, fill=YEL, sw=14)
                c.restore()
        cur = [ch for ch in chunks if ch[0][1] - 0.02 <= t <= ch[-1][2] + 0.12]
        # engine fades a caption in over 0.08 s (pale frames): skip the fade by asking for 0.06 s after the chunk start
        draw_caption2(c, chunks, max(t, cur[-1][0][1] + 0.06) if cur else t, hi=HI)

    MUSIC = (os.path.join(HERE_MUSIC, "Volatile Reaction.mp3"), 1.0)
    cutev = [("whoosh-fast-hard", x + 0.05, 0.4) for x in cut]
    ev = cutev + [("pop-large-in", 0.1, 0.4), ("tone-ding-high", t92, 0.5), ("time-clock", ta, 0.4),
                  ("tone-ding-high", T[2] + 0.1, 0.4), ("tone-ding-high", t327, 0.45), ("tone-ding-high", tb, 0.5),
                  ("impact-heavy-hard", tm, 0.7), ("tone-ding-high", t327w, 0.5), ("pop-large-in", tcom, 0.4)]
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
    render_video(draw, total, "venus2_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "venus2_raw.wav", music_gain=MUSIC_GAIN, duck=0.6)
    finish("venus2_video.mp4", "venus2_raw.wav", "v2.mp4")
    print("done")
