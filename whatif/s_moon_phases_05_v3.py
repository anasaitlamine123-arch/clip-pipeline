"""WHAT IF the Moon never changed shape? Lunar cycle 29.5 d (NASA), Islamic year 354/355 d (Britannica); 12 x 29.5 = 354.
Fiction: a Moon frozen in one phase. Run from jobs/<job>/short-NN/:
python ../../../whatif/s_moon_phases_05_v3.py [--dry] [--frames 1,4,8]"""
import sys, math, os, random
import numpy as np
from engine import *
import engine

engine.TEMPO = float(os.environ.get("MP_TEMPO", "1.18"))
LINES = [
    "What if the Moon never changed shape?",
    "It can't, not with its orbit. But imagine it could.",
    "Right now, the Moon cycles from new to full about every 29.5 days.",
    "Half of it is always lit by the Sun. We only see the changing part.",
    "Many calendars keep count with that cycle.",
    "The Islamic calendar uses 12 moon months, so its year is only 354 or 355 days.",
    "No changing shape means no monthly clock in the sky.",
    "Would you still know what month it is, just by looking up?",
]
GAPS = [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3]
HI = {"never", "shape", "29.5", "half", "calendar", "calendars", "354"}
YEL, WHT, BLU = (1, 0.88, 0.15), (1, 1, 1), (0.6, 0.8, 1)
MX, MY, MR = 520, 800, 210  # big moon
SX, SY, SR = 540, 330, 100  # small moon (calendar part)
CRATERS = [(-.3, -.35, .18), (.35, -.1, .14), (-.1, .4, .2), (.4, .45, .1), (-.55, .1, .1), (.1, -.1, .08)]
rng = random.Random(11)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.4), rng.uniform(0, 6)) for _ in range(140)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def spin(ts, t0, dur, rate):
    """Phase q (0.5 = full) cycling at ~rate cycles/s from ts, braking to land on a full moon at t0+dur."""
    n = max(1, round(rate * (t0 - ts + dur / 2)))
    r = n / (t0 - ts + dur / 2)
    d = r * dur / 2

    def q(t):
        if t < t0:
            return 0.5 + r * (t - ts)
        return 0.5 + r * (t0 - ts) + d * (1 - (1 - min(1.0, (t - t0) / dur)) ** 2)
    return q


def moon(c, x, y, r, q, a=1.0):
    """q in cycles: 0 new, 0.25 first quarter (right lit), 0.5 full, 0.75 last quarter (left lit)."""
    q %= 1.0
    k = math.cos(2 * math.pi * q)
    k = math.copysign(max(abs(k), 0.002), k)
    c.save()
    c.set_source_rgba(0.1, 0.12, 0.24, a)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()
    c.save()  # lit part = half disc on the lit side + terminator ellipse (cut when k>0, added when k<0)
    c.translate(x, y)
    if q > 0.5:
        c.scale(-1, 1)
    c.arc(0, 0, r, -math.pi / 2, math.pi / 2)
    c.save()
    c.scale(k, 1)
    c.arc_negative(0, 0, r, math.pi / 2, -math.pi / 2)
    c.restore()
    c.close_path()
    c.restore()
    c.clip()
    c.set_source_rgba(0.97, 0.95, 0.86, a)
    c.paint()
    c.set_source_rgba(0.55, 0.52, 0.5, 0.35 * a)
    for fx, fy, fr in CRATERS:
        c.arc(x + fx * r, y + fy * r, fr * r, 0, 2 * math.pi)
        c.fill()
    c.restore()
    c.set_source_rgba(0.6, 0.7, 1, 0.35 * a)
    c.set_line_width(max(2, r * 0.02))
    c.arc(x, y, r, 0, 2 * math.pi)
    c.stroke()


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

    t_f = wt(1, "imagine")  # the freeze: the one big moment
    t_29 = wt(2, "29.5")
    t_we = wt(3, "we")
    t_12, t_354 = wt(5, "12"), wt(5, "354")
    q1 = spin(0, t_f - 0.5, 0.5, 0.55)  # first landing is a full moon at t_f
    q2 = spin(T[4], T[6] - 0.2, 0.5, 0.5)  # second freeze on "No changing shape"
    t_cnt0 = T[2] + 0.1

    def big_q(t):
        if t < T[2]:
            return q1(t)
        u = ease((t - t_cnt0) / (t_29 + 0.2 - t_cnt0))
        if t < T[3]:
            return 0.5 + u
        h = 1.5 + 0.25 * ease((t - T[3]) / 0.5)
        return h if t < t_we else h + 0.6 * ease((t - t_we) / (T[4] - t_we))

    def label(c, s, x, y, size, col=WHT, a=1.0):
        text(c, s, x, y, size, fill=col, sw=size * 0.14, alpha=a)

    def pop(t, t0):
        return 1 + 0.2 * max(0.0, 1 - (t - t0) / 0.18)

    def draw(c, t, tot):
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.02, 0.03, 0.10)
        g.add_color_stop_rgb(1, 0.05, 0.05, 0.16)
        c.set_source(g)
        c.paint()
        for px, py, pr, ph in STARS:
            c.set_source_rgba(1, 1, 1, 0.3 + 0.3 * math.sin(t * 1.6 + ph))
            c.arc(px, py, pr, 0, 2 * math.pi)
            c.fill()
        sh = 9 * max(0.0, 1 - (t - t_f) / 0.3) if t >= t_f else 0
        c.save()
        c.translate(sh * math.sin(t * 90), sh * math.cos(t * 70))
        # big moon morphs into the small one at the start of line 4 (calendar part)
        k = ease((t - (T[4] - 0.1)) / 0.5)
        mx, my, mr = lerp(MX, SX, k), lerp(MY, SY, k), lerp(MR, SR, k)
        mq = lerp(big_q(min(t, T[4])), q2(t), k)
        # sun + beam: only while the moon shows its lit half (line 4)
        sa = ease((t - T[3] + 0.1) / 0.3) * (1 - ease((t - T[4] + 0.3) / 0.3))
        if sa > 0:
            gl = cairo.RadialGradient(-40, MY, 20, -40, MY, 460)
            gl.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.9 * sa)
            gl.add_color_stop_rgba(1, 1, 0.7, 0.2, 0)
            c.set_source(gl)
            c.arc(-40, MY, 460, 0, 2 * math.pi)
            c.fill()
            c.set_source_rgba(1, 0.95, 0.7, sa)
            c.arc(-40, MY, 130, 0, 2 * math.pi)
            c.fill()
            bm = cairo.LinearGradient(100, 0, MX - MR, 0)
            bm.add_color_stop_rgba(0, 1, 0.9, 0.4, 0.28 * sa)
            bm.add_color_stop_rgba(1, 1, 0.9, 0.4, 0.05 * sa)
            c.set_source(bm)
            c.move_to(100, MY - 90)
            c.line_to(MX - MR, MY - MR)
            c.line_to(MX - MR, MY + MR)
            c.line_to(100, MY + 90)
            c.close_path()
            c.fill()
        halo = 0.22 * (1 - math.cos(2 * math.pi * mq)) / 2  # brighter halo near full moon
        glow_a = halo * (1 + 0.5 * max(0.0, 1 - (t - t_f) / 0.4) * (t >= t_f))
        gr = cairo.RadialGradient(mx, my, mr, mx, my, mr * 1.9)
        gr.add_color_stop_rgba(0, 0.8, 0.85, 1, glow_a)
        gr.add_color_stop_rgba(1, 0.8, 0.85, 1, 0)
        c.set_source(gr)
        c.arc(mx, my, mr * 1.9, 0, 2 * math.pi)
        c.fill()
        moon(c, mx, my, mr, mq)
        c.restore()
        # shock ring at the freeze
        if 0 <= t - t_f < 0.6:
            f = (t - t_f) / 0.6
            c.set_source_rgba(*YEL, 0.8 * (1 - f))
            c.set_line_width(14 * (1 - f) + 2)
            c.arc(MX, MY, MR * (1.05 + 0.7 * f), 0, 2 * math.pi)
            c.stroke()
        # hook (line 1)
        if t < T[1] + 0.2:
            a = 1 - ease((t - T[1] + 0.1) / 0.3)  # v3: visible from frame 0
            s = 1.15 - 0.15 * ease(t / 0.25)
            c.save()
            c.translate(520, 0)
            c.scale(s, s)
            label(c, "WHAT IF THE MOON", 0, 300, 96, WHT, a)
            label(c, "NEVER CHANGED", 0, 425, 126, YEL, a)
            label(c, "SHAPE?", 0, 550, 126, YEL, a)
            c.restore()
        # freeze text (line 2)
        if t_f <= t < T[2] - 0.05:
            a = ease((t - t_f) / 0.1) * (1 - ease((t - (T[2] - 0.3)) / 0.25))
            p = pop(t, t_f)
            c.save()
            c.translate(520, 1160)
            c.scale(p, p)
            label(c, "FROZEN", 0, 0, 140, YEL, a)
            c.restore()
            label(c, "ONE SHAPE, FOREVER", 520, 1230, 52, BLU, a)
        # counter (line 3)
        if T[2] <= t < T[3] - 0.05:
            u = ease((t - t_cnt0) / (t_29 + 0.2 - t_cnt0))
            a = ease((t - T[2]) / 0.2) * (1 - ease((t - (T[3] - 0.3)) / 0.25))
            done = u >= 1
            p = pop(t, t_29 + 0.2) if done else 1
            c.save()
            c.translate(520, 1160)
            c.scale(p, p)
            label(c, f"{29.5 * u:.1f} DAYS", 0, 0, 130, YEL if done else WHT, a)
            c.restore()
            label(c, "ONE FULL CYCLE", 520, 1230, 52, BLU, a)
        if T[3] - 0.05 <= t < T[4] - 0.1:
            a = ease((t - T[3]) / 0.2) * (1 - ease((t - (T[4] - 0.4)) / 0.25))
            if t < t_we:
                label(c, "ALWAYS HALF LIT", 520, 1160, 112, YEL, a)
            else:
                label(c, "WE SEE ONLY PART", 520, 1160, 100, WHT, a * ease((t - t_we) / 0.15))
        # calendar grid (lines 4-7)
        if t >= T[4]:
            ga = ease((t - T[4] - 0.1) / 0.4)
            lit = int(12 * ease((t - t_12) / max(0.1, t_354 - t_12))) if t >= t_12 else 0
            lit = min(12, lit + (t >= t_354) * 12)
            head = "MOON CALENDAR" if t < T[5] else ("ISLAMIC CALENDAR" if t < T[6] else "NO MOON, NO MONTHS")
            label(c, head, 520, 505, 54, BLU, ga)
            for i in range(12):
                gx, gy = 110 + (i % 4) * 210, 560 + (i // 4) * 170
                on = i < lit and t < T[7] and (t < T[6] or i >= 1 + int(t - T[6]))  # v3: one cell off per second in 0:25-0:28
                rounded_rect(c, gx, gy, 190, 150, 22)
                c.set_source_rgba(1, 0.88, 0.15, 0.2 * ga) if on else c.set_source_rgba(0.1, 0.14, 0.3, 0.85 * ga)
                c.fill_preserve()
                c.set_source_rgba(*(YEL if on else (0.4, 0.5, 0.8)), ga * (0.9 if on else 0.5))
                c.set_line_width(4)
                c.stroke()
                moon(c, gx + 95, gy + 62, 38, q2(t), ga)
                label(c, "?" if t >= T[7] else str(i + 1), gx + 95, gy + 140, 38, YEL if t >= T[7] else WHT, ga)
            if T[5] <= t < T[6]:
                a = ease((t - T[5]) / 0.2)
                if t >= t_354:
                    p = pop(t, t_354)
                    c.save()
                    c.translate(520, 1190)
                    c.scale(p, p)
                    label(c, "354 OR 355 DAYS", 0, 0, 124, YEL, ease((t - t_354) / 0.1))
                    c.restore()
                    label(c, "12 x 29.5 = 354", 520, 1260, 50, BLU, ease((t - t_354 - 0.2) / 0.2))
                else:
                    label(c, "12 MOON MONTHS", 520, 1190, 100, WHT, a)
            elif T[6] <= t < T[7]:
                label(c, "NO MONTHLY CLOCK", 520, 1190, 106, BLU, ease((t - T[6]) / 0.2))
            elif t >= T[7]:
                a = ease((t - T[7]) / 0.2)
                p = pop(t, T[7])
                c.save()
                c.translate(520, 1190)
                c.scale(p, p)
                label(c, "WHAT MONTH IS IT?", 0, 0, 100, YEL, a)
                c.restore()
                label(c, "COMMENT YOUR MONTH BELOW", 520, 1300, 68, WHT,ease((t - T[7] - 0.4) / 0.3))
        top_chip(c)
        draw_caption2(c, chunks, t, hi=HI)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 8)
        c.fill()

    ev = [("whoosh-medium-medium", 0.1, 0.5), ("impact-deep-hard", t_f, 0.8),
          ("time-clock", t_cnt0, 0.5), ("shimmer-long-soft", T[7], 0.5)]
    MUSIC = (os.path.join(os.getcwd(), "music.mp3"), 0.0)  # starts from silence-free but flat: no drop, placed at 0
    return voice, draw, MUSIC, ev, total, T, WORDS


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total, T, WORDS = build()
    nw = sum(len(l.split()) for l in LINES)
    vdur = WORDS[-1][-1][2] - WORDS[0][0][1]
    print("total", round(total, 1), "words", nw, "wpm", round(nw / vdur * 60), "T", [round(x, 1) for x in T])
    gain = float(os.environ.get("MP_GAIN", "0.16"))
    if "--dry" in sys.argv:
        m = engine._load_audio(MUSIC[0])[:int(total * SR)]
        vr = float(np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2)))
        mr = float(np.sqrt(np.mean(m ** 2)))
        print("voice rms dB", round(20 * math.log10(vr), 1), "music rms dB", round(20 * math.log10(mr), 1),
              "gain for -12 dB (before duck)", round(vr * 10 ** (-12 / 20) / mr, 2))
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
    render_video(draw, total, "mp_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "mp_raw.wav", music_gain=gain, duck=0.55)
    out = os.environ.get("MP_OUT", r"C:\Users\Anas Ait Lamine\clip-pipeline\renders\whatif_moon_phases_05_v3_final_14LUFS.mp4")
    finish("mp_video.mp4", "mp_raw.wav", out)
    print("done", out)
