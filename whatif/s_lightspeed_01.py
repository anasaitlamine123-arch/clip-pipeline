"""How slow is the speed of light? A white dot (light) crosses a log-scale time line:
Moon 1.3 s, Sun 8:20, Neptune ~4 h 10 min, 1 light-day (Voyager 1, Nov 18 2026), Proxima 4.24 ly.
Every counter comes from one function, ls(t) = log10(light travel time in seconds).
Run: python s_lightspeed_01.py [--dry] [--frames 1,5,...]   (run from the Short's working folder)"""
import sys, math, os
from engine import *
import engine

engine.TEMPO = 1.22
LINES = [
    "Light is the fastest thing there is.",
    "It crosses the distance to the Moon in 1.3 seconds.",
    "Sunlight takes about eight minutes and twenty seconds to reach Earth.",
    "To reach Neptune, it needs about four hours.",
    "Now meet Voyager 1, launched in 1977.",
    "After nearly fifty years, it will reach one light-day from Earth on November 18, 2026.",
    "One day for light. Nearly fifty years for Voyager.",
    "The nearest star, Proxima Centauri, is about four point two four light-years away.",
    "At Voyager's speed, that trip would take over 73,000 years.",
]
GAPS = [0.25, 0.2, 0.2, 0.2, 0.15, 0.2, 0.2, 0.2, 0.1]
HI = {"1.3", "seconds", "eight", "minutes", "twenty", "four", "hours", "1977", "fifty", "light-day", "day", "years",
      "73,000", "point", "two", "light-years", "november"}
YEL, WHT, BLU, GRY = (1, 0.88, 0.15), (1, 1, 1), (0.7, 0.9, 1), (0.55, 0.6, 0.7)
LO, HIV = -0.6, 8.3  # log10(seconds) range of the axis
X0, X1, YL = 110, 900, 740  # main line


def ease(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def lerp(a, b, k):
    return a + (b - a) * k


def ax(L):
    return X0 + (X1 - X0) * (L - LO) / (HIV - LO)


S_MOON, S_SUN, S_NEP, S_DAY, S_PROX = 1.3, 500.0, 14800.0, 86400.0, 4.24 * 3.156e7
MARK = [("MOON", S_MOON, 1), ("SUN", S_SUN, -1), ("NEPTUNE", S_NEP, 1), ("1 LIGHT-DAY", S_DAY, -1), ("PROXIMA", S_PROX, 1)]


def fmt(s):  # light travel time -> counter text (derived from seconds only)
    if s < 60:
        return f"{s:.1f} S"
    if s < 3600:
        return f"{int(s // 60)}:{int(round(s % 60)):02d}"
    if s < 86400 * 0.95:
        h = int(s // 3600)
        m = int(round((s - h * 3600) / 600)) * 10
        return f"{h} HR {m} MIN" if m else f"{h} HR"
    if s < 3.156e7:
        return f"{s / 86400:.0f} DAY" + ("S" if round(s / 86400) != 1 else "")
    return f"{s / 3.156e7:.2f} LIGHT-YEARS"


def probe(c, x, y, s):  # Voyager-like probe: body, dish, boom
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.set_source_rgb(0.85, 0.88, 0.95)
    c.rectangle(-18, -12, 36, 24)
    c.fill()
    c.arc(-6, -22, 26, math.pi * 0.05, math.pi * 0.95)  # dish (cap facing down-left)
    c.set_source_rgb(0.95, 0.95, 1)
    c.fill()
    c.set_source_rgb(0.7, 0.75, 0.85)
    c.set_line_width(4)
    c.move_to(18, 0)
    c.line_to(70, 8)
    c.move_to(-18, 0)
    c.line_to(-62, -6)
    c.stroke()
    c.set_source_rgb(1, 0.85, 0.2)
    c.arc(70, 8, 6, 0, 2 * math.pi)
    c.fill()
    c.restore()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, start=0.5)
    chunks = []
    for ww in WORDS:
        chunks += phrase_chunks(ww)
    T, D, WORDS = [0] + T, [0] + D, [[]] + WORDS  # 1-based, as in the brief

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    L = math.log10
    # line numbers follow the brief: 1 hook, 2 Moon, 3 Sun, 4 Neptune, 5 launch, 6 light-day, 7 compare, 8 Proxima, 9 73,000
    r_moon, r_sun, r_nep = wt(2, "1.3"), wt(3, "eight"), wt(4, "four")  # a number shows only when the voice says it
    r_day, r_prox = wt(6, "light-day"), wt(8, "four")
    tmoon, ts, tn = r_moon + 0.1, r_sun + 0.3, r_nep + 0.3
    td = r_day + 0.05
    tp = r_prox + 0.4
    STAGES = [(r_moon, T[3], "1.3 S"), (r_sun, T[4], "8:20"), (r_nep, T[5], "4 HR 10 MIN"),
              (r_day, T[8], "1 DAY"), (r_prox, T[9], "4.24 LIGHT-YEARS")]
    t73 = wt(9, "73,000")
    KF = [(0.0, L(0.3)), (T[2], L(0.3)), (tmoon, L(S_MOON)), (T[3] - 0.05, L(S_MOON)), (ts, L(S_SUN)),
          (T[4] - 0.05, L(S_SUN)), (tn, L(S_NEP)), (T[5] - 0.05, L(S_NEP)), (td, L(S_DAY)), (T[8] - 0.05, L(S_DAY)),
          (tp, L(S_PROX)), (total + 5, L(S_PROX))]

    def ls(t):
        for (ta, la), (tb, lb) in zip(KF, KF[1:]):
            if t < tb:
                return lerp(la, lb, ease((t - ta) / (tb - ta))) if tb > ta else lb
        return KF[-1][1]

    ts9 = T[9] + 0.15  # final counter: 73,000 years rolls up, lands on the word
    tprobe0, tprobe1 = wt(6, "nearly"), wt(6, "2026")  # Voyager crawls from 1977 to 2026 (1 light-day)
    bursts = [T[2], T[3], T[4], T[5], T[8]]  # scale changes (whoosh + zoom pulse)
    LX0, LX1 = 150, 850

    def draw(c, t, tot):
        pulse = 0.0
        for b in bursts:
            if 0 <= t - b < 0.35:
                pulse = max(pulse, math.sin(math.pi * (t - b) / 0.35))
        shake = 0.0
        if 0 <= t - t73 < 0.3:
            shake = 12 * (1 - (t - t73) / 0.3)
        z = 1 + 0.05 * pulse
        c.save()
        c.translate(W / 2 + shake * math.sin(t * 95), 960 + shake * math.cos(t * 80))
        c.scale(z, z)
        c.translate(-W / 2, -960)
        # axis
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(1, 1, 1, 0.25)
        c.set_line_width(8)
        c.move_to(X0, YL)
        c.line_to(X1, YL)
        c.stroke()
        cur = ls(t)
        c.set_source_rgba(0.5, 0.85, 1, 0.9)  # lit part of the line
        c.set_line_width(8)
        c.move_to(X0, YL)
        c.line_to(ax(cur), YL)
        c.stroke()
        for name, s_, side in MARK:
            x = ax(L(s_))
            lit = cur >= L(s_) - 0.02
            col = YEL if lit else GRY
            c.set_source_rgba(*col, 1 if lit else 0.5)
            c.set_line_width(5)
            c.move_to(x, YL - 22)
            c.line_to(x, YL + 22)
            c.stroke()
            lx = min(max(x, 190), 890)
            text(c, name, lx, YL - 48 if side > 0 else YL + 78, 40, fill=col, sw=7, alpha=1 if lit else 0.5)
        # light dot with trail
        for k in range(14, 0, -1):
            xx = ax(ls(max(0.0, t - k * 0.03)))
            c.set_source_rgba(0.6, 0.9, 1, 0.5 * (1 - k / 14))
            c.arc(xx, YL, 22 * (1 - k / 18), 0, 2 * math.pi)
            c.fill()
        dx = ax(cur)
        glow_circle(c, dx, YL, 18 + 4 * math.sin(t * 14), (1, 1, 1), 1.0, 2.8)
        # counter
        if t >= t73 - 0.1:
            a = ease((t - (t73 - 0.1)) / 0.1)
            v = min(1.0, ease((t - (t73 - 0.05)) / 0.45))
            n = int(round(73000 * v))
            pop = 1 + 0.18 * max(0.0, 1 - (t - t73) / 0.18) if t >= t73 else 1
            c.save()
            c.translate(540, 520)
            c.scale(pop, pop)
            text(c, "OVER", 0, -130, 56, fill=WHT, sw=10, alpha=a)
            text(c, f"{n:,}", 0, 20, 140, fill=YEL, sw=24, alpha=a)
            text(c, "YEARS", 0, 125, 100, fill=WHT, sw=18, alpha=a)
            c.restore()
        else:
            for r0, r1, label in STAGES:
                if r0 <= t < r1:
                    a = ease((t - r0) / 0.1)
                    hold = 1 + 0.15 * max(0.0, 1 - (t - r0) / 0.2)
                    c.save()
                    c.translate(540, 470)
                    c.scale(hold, hold)
                    text(c, "LIGHT TRAVEL TIME", 0, -150, 44, fill=BLU, sw=8, alpha=a)
                    text(c, label, 0, 20, 170 if len(label) < 11 else 130, fill=YEL, sw=22, alpha=a)
                    c.restore()
        # Voyager lanes
        la = ease((t - (T[5] - 0.1)) / 0.3) * (1 - ease((t - (T[8] - 0.2)) / 0.3)) if t >= T[5] - 0.1 else 0
        if la > 0:
            yp = 1230
            c.set_source_rgba(1, 1, 1, 0.22 * la)
            c.set_line_width(6)
            c.move_to(LX0, yp)
            c.line_to(LX1, yp)
            c.stroke()
            text(c, "EARTH", LX0, yp + 62, 38, fill=BLU, sw=7, alpha=la)
            text(c, "1 LIGHT-DAY", LX1 - 40, yp + 62, 38, fill=YEL, sw=7, alpha=la * ease((t - r_day) / 0.15))
            pp = ease((t - tprobe0) / (tprobe1 - tprobe0)) if t < tprobe1 else 1.0  # year frozen at 1977 until the voice talks about the trip
            pp = min(1.0, max(0.0, pp))
            c.save()
            c.push_group()
            probe(c, lerp(LX0, LX1 - 40, pp), yp - 40, 1.0)
            c.pop_group_to_source()
            c.paint_with_alpha(la)
            c.restore()
            yr = 1977 + int(round(49 * pp))
            text(c, "VOYAGER: 49 YEARS" if t >= wt(7, "fifty") else "VOYAGER 1", 540, yp - 150, 56, fill=YEL if t >= wt(7, "fifty") else WHT, sw=10, alpha=la)
            if t >= wt(5, "1977"):
                text(c, str(yr), 540, yp - 70, 72, fill=YEL, sw=12, alpha=la)
            if t >= T[7] - 0.05:  # light zips along a second lane: one day
                kq = (t - (T[7] - 0.05)) / 0.45
                y2 = 930
                c.set_source_rgba(1, 1, 1, 0.22 * la)
                c.move_to(LX0, y2)
                c.line_to(LX1, y2)
                c.stroke()
                xx = lerp(LX0, LX1, ease(kq))
                glow_circle(c, xx, y2, 14, (1, 1, 1), la, 2.6)
                text(c, "LIGHT: 1 DAY", 540, y2 - 36, 52, fill=BLU, sw=9, alpha=la)
        # date banner at 1 light-day
        tb0 = r_day - 0.05
        if tb0 <= t < T[7]:
            a = ease((t - tb0) / 0.12) * (1 - ease((t - (T[7] - 0.2)) / 0.2))
            pop = 1 + 0.15 * max(0.0, 1 - (t - tb0) / 0.18)
            c.save()
            c.translate(540, 925)
            c.scale(pop, pop)
            rounded_rect(c, -400, -100, 800, 200, 28)
            c.set_source_rgba(0.04, 0.06, 0.16, 0.85 * a)
            c.fill()
            text(c, "WILL REACH", 0, -55, 40, fill=BLU, sw=8, alpha=a)
            text(c, "1 LIGHT-DAY", 0, 15, 80, fill=YEL, sw=14, alpha=a)
            text(c, "NOV 18, 2026", 0, 78, 56, fill=WHT, sw=10, alpha=a * ease((t - wt(6, "november")) / 0.1))
            c.restore()
        c.restore()
        # fixed header
        top_chip(c)
        rounded_rect(c, 40, 176, 1000, 84, 24)
        c.set_source_rgba(0.05, 0.08, 0.2, 0.7)
        c.fill()
        text(c, "HOW SLOW IS LIGHT?", 540, 240, 66, fill=WHT, sw=9)
        draw_caption2(c, chunks, t, hi=HI, cx=540)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 8)
        c.fill()

    MUSIC = ("Mesmerizing Galaxy Loop.mp3", 0.0)
    ev = [("whoosh-fast-hard", T[2] + 0.05, 0.4), ("time-stopwatch", r_moon, 0.45),
          ("whoosh-fast-hard", T[3], 0.4), ("tone-ding-high", r_sun, 0.4),
          ("whoosh-fast-hard", T[4], 0.4), ("whoosh-fast-hard", T[5], 0.45),
          ("tone-ding-high", wt(6, "light-day"), 0.45), ("whoosh-fast-hard", T[8], 0.4),
          ("impact-deep-hard", t73 + 0.05, 0.85), ("shimmer-long-soft", total - 1.1, 0.45)]
    return voice, draw, MUSIC, ev, total, D, WORDS


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total, D, WORDS = build()
    nw = sum(len(l.split()) for l in LINES)
    vd = sum(D)
    print("total", round(total, 1), "words", nw, "wpm(voice only)", round(nw / vd * 60))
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
    GAIN = float(os.environ.get("MGAIN", "0.3"))
    render_video(draw, total, "ls_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "ls_raw.wav", music_gain=GAIN, duck=0.55)
    finish("ls_video.mp4", "ls_raw.wav", "lightspeed_01.mp4")
    print("done")
