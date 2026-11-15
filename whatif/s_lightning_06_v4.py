"""What if you touched a lightning bolt? (narrated, code-rendered). Run from jobs/<job>/short-06/:
python ../../../whatif/s_lightning_06_v4.py [--dry] [--frames 0,3,...]
Numbers: ~30,000 K lightning channel (NOAA SciJinks, Vaisala), Sun surface ~5,800 K (so about five times)."""
import sys, math, random
from engine import *
import engine

engine.TEMPO = 1.12  # brief 1.18 gave 21.0 s vs the 22 s target; the target prevails
VOICE_ = "en-US-BrianMultilingualNeural"
LINES = [
    "What if you touched a lightning bolt?",
    "The air inside its channel heats up in a flash.",
    "It reaches about 30,000 kelvin, in a channel only a few centimeters wide.",
    "That is about five times the surface of the Sun.",
    "The air blasts outward so fast it makes thunder.",
    "But the heat lasts only a fraction of a second.",
    "Would you dare? Comment below.",
]
GAPS = [0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.1]
HI = {"30,000", "kelvin", "five", "times", "dare"}
YEL, WHT, BLU, ORG, RED = (1, 0.88, 0.15), (1, 1, 1), (0.6, 0.8, 1), (1, 0.6, 0.15), (1, 0.3, 0.2)
BX, GY = 760, 1245  # bolt axis, ground line
rng = random.Random(6)
CLOUDS = [(rng.uniform(-100, 1200), rng.uniform(40, 330), rng.uniform(1.3, 2.4), rng.uniform(10, 30)) for _ in range(9)]
RAIN = [(rng.uniform(-100, 1180), rng.uniform(0, 2100), rng.uniform(1300, 2000), rng.uniform(30, 60)) for _ in range(130)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def mix(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def bolt(x0, y0, x1, y1, d, r, n=5):  # midpoint displacement
    pts = [(x0, y0), (x1, y1)]
    for _ in range(n):
        new = []
        for a, b in zip(pts, pts[1:]):
            new += [a, ((a[0] + b[0]) / 2 + r.uniform(-d, d), (a[1] + b[1]) / 2)]
        pts = new + [pts[-1]]
        d /= 1.9
    return pts


br = random.Random(11)
MAIN = bolt(BX - 30, 40, BX + 12, 1040, 90, br)
BRANCH = [bolt(*MAIN[i], MAIN[i][0] + s * 170, MAIN[i][1] + 260, 40, br, 3) for i, s in ((10, -1), (17, 1), (24, -1))]
FAR = bolt(190, 60, 150, 760, 50, br, 4)


def big(c, s, x, y, size, fill, t, t0, a=1.0):  # text with a pop at t0
    k = 1 + 0.2 * max(0.0, 1 - (t - t0) / 0.18)
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    text(c, s, 0, 0, size, fill=fill, sw=size * 0.14, alpha=a)
    c.restore()


def poly(c, pts, u=1.0):
    k = int(u * (len(pts) - 1))
    c.move_to(*pts[0])
    for p in pts[1:k + 1]:
        c.line_to(*p)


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

    T1, T3, T4, T5, T6 = T[1], T[3], T[4], T[5], T[6]
    TS = T1 - 0.25  # bolt strikes before "The air inside" so the screen is never empty at 2 s
    t_fr = wt(5, "fraction")
    CUTS = [4.2, wt(2, "30,000"), wt(2, "centimeters"), 11.5, t_fr]  # hard changes of shot (flash frame + new framing)
    CUES = [(TS + 0.05, 300), (3.5, 5800), (4.6, 15000), (wt(2, "reaches"), 30000)]  # each value stays >= 0.8 s (1.2, 1.1, 1.05 s)
    t_cm, t_sun, t_x5, t_bl, t_th = wt(2, "centimeters"), wt(3, "five"), wt(3, "times"), wt(4, "blasts"), wt(4, "thunder")
    FLASH = [(0.9, 0.18), (1.15, 0.12), (TS, 0.85), (t_bl, 0.4)] + [(T6 + d, 0.3) for d in (0.3, 0.9, 1.5)]

    def val(t):
        pv, v, tc = 0, 0, -9
        for ta, va in CUES:
            if t >= ta:
                v = pv + (va - pv) * (1 if pv == 0 else ease((t - ta) / 0.1))
                tc = ta
            else:
                break
            pv = va
        return v, tc

    def draw(c, t, tot):
        v, tc = val(t)
        heat = min(1.0, v / 30000) ** 0.6
        fl = sum(a * max(0.0, 1 - (t - tf) / 0.3) for tf, a in FLASH if t >= tf)
        shot = sum(t >= x for x in CUTS)
        zoom = (1 + 0.05 * t / tot + 0.28 * ease((t - TS) / 0.8) * (1 - ease((t - T5 + 0.1) / 0.8))) * (1, 1.2, 1.4, 0.82, 1.15, 1.3)[shot]
        pv_y = (700, 600, 420, 900, 500, 700)[shot]
        sh = 16 * math.sin(t * 75) * max(0.0, 1 - (t - t_bl) / 0.5) if t >= t_bl else 0
        c.save()
        c.translate(BX + sh, pv_y)
        c.scale(zoom, zoom)
        c.translate(-BX, -pv_y)
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, *mix((0.04, 0.05, 0.1), (0.8, 0.85, 1), min(1, fl)))
        g.add_color_stop_rgb(1, *mix((0.17, 0.2, 0.3), (0.9, 0.92, 1), min(1, fl)))
        c.set_source(g)
        c.rectangle(-300, -300, W + 600, H + 900)
        c.fill()
        for (x0, y0, sz, sp) in CLOUDS:
            cx = (x0 + t * sp) % 1500 - 200
            c.set_source_rgba(*mix((0.08, 0.09, 0.14), (0.7, 0.72, 0.85), min(1, fl)), 0.95)
            for dx, dy, rr in ((0, 0, 70), (70, 15, 55), (-70, 20, 50), (30, -30, 55)):
                c.arc(cx + dx * sz, y0 + dy * sz, rr * sz, 0, 2 * math.pi)
                c.fill()
        c.set_line_width(3)
        for lay, (dx_, spd) in enumerate(((0, 1.0), (47, 1.25))):  # second, denser layer of rain in the ending
            al = 0.22 if lay == 0 else 0.3 * ease((t - T6) / 0.4)
            if al <= 0:
                continue
            c.set_source_rgba(0.7, 0.8, 1, al)
            for (x, y0, sp, ln) in RAIN:
                y = (y0 + t * sp * spd) % 2200 - 150
                c.move_to(x + dx_, y)
                c.line_to(x + dx_ - ln * 0.25, y + ln)
                c.stroke()
        c.set_source_rgb(0.03, 0.04, 0.06)  # hill + figure
        c.move_to(-300, GY + 40)
        c.curve_to(250, GY - 70, 520, GY + 20, 1400, GY - 30)
        c.line_to(1400, H + 900)
        c.line_to(-300, H + 900)
        c.fill()
        c.set_line_width(14)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(BX, GY - 170, 24, 0, 2 * math.pi)
        c.fill()
        for a, b in (((BX, GY - 142), (BX, GY - 62)), ((BX, GY - 62), (BX - 22, GY)), ((BX, GY - 62), (BX + 22, GY)),
                     ((BX, GY - 128), (BX - 30, GY - 85)), ((BX, GY - 128), (BX + 12, GY - 205))):
            c.move_to(*a)
            c.line_to(*b)
            c.stroke()
        for k_ in range(8):  # rain ripples on the wet ground
            ph = (t * 1.3 + k_ * 0.37) % 1
            c.set_source_rgba(0.7, 0.8, 1, 0.35 * (1 - ph))
            c.set_line_width(4)
            c.save()
            c.translate((k_ * 197 + 60) % 1000 + 40, GY + 120 + (k_ * 131) % 480)
            c.scale(1, 0.3)
            c.arc(0, 0, 10 + 60 * ph, 0, 2 * math.pi)
            c.stroke()
            c.restore()
        ph0 = (t - 0.9) % 0.9 if t < 1.5 or t >= T6 + 0.3 else 9  # distant flicker in the hook and the ending
        if ph0 < 0.3:
            c.set_source_rgba(0.9, 0.95, 1, 0.9 * (1 - ph0 / 0.3) * (0.6 + 0.4 * math.sin(t * 50)))
            c.set_line_width(7)
            poly(c, FAR)
            c.stroke()
        u = ease((t - TS) / 0.2)
        ba = (1 - ease((t - (T6 - 0.4)) / 0.5)) * (0.88 + 0.12 * math.sin(t * 45))
        if u > 0 and ba > 0:
            gcol = mix((0.45, 0.55, 1), (1, 0.85, 0.55), heat)
            for pts, wm in [(MAIN, 1.0)] + [(b_, 0.5) for b_ in BRANCH]:
                for wd, al, col in ((36 + 70 * heat, 0.08 + 0.14 * heat, gcol), (16 + 10 * heat, 0.3, gcol),
                                    (4 + 20 * heat, 1.0, mix((0.7, 0.8, 1), (1, 1, 1), heat))):
                    c.set_source_rgba(*col, al * ba)
                    c.set_line_width(wd * wm)
                    poly(c, pts, u)
                    c.stroke()
            c.save()  # reflection in the wet ground
            c.rectangle(-300, GY + 10, W + 600, 900)
            c.clip()
            c.translate(0, 2 * GY + 10)
            c.scale(1, -1)
            c.set_source_rgba(*gcol, 0.22 * ba)
            c.set_line_width(12 + 20 * heat)
            poly(c, MAIN, u)
            c.stroke()
            c.restore()
        if t >= t_bl:  # thunder: shock rings leaving the channel
            for j in range(4):
                age = t - t_bl - 0.2 * j
                if 0 < age < 1.4:
                    c.set_source_rgba(0.8, 0.9, 1, 0.8 * (1 - age / 1.4))
                    c.set_line_width(22 - 14 * age / 1.4)
                    c.arc(BX, 640, age * 800, 0, 2 * math.pi)
                    c.stroke()
        c.restore()
        # overlays (not under the camera)
        if t < TS + 0.2:  # hook, readable from frame 0
            a = 1 - ease((t - TS) / 0.15)
            k = 1 + 0.06 * max(0.0, 1 - t / 0.2)  # small pop: keeps x <= 940 on frame 0
            c.save()
            c.translate(540, 480)
            c.scale(k, k)
            text(c, "WHAT IF YOU", 0, -130, 140, alpha=a, sw=20)
            text(c, "TOUCHED", 0, 30, 165, alpha=a, sw=22)
            text(c, "LIGHTNING?", 0, 200, 140, fill=YEL, alpha=a, sw=20)
            c.restore()
        if TS + 0.1 <= t < T3 - 0.1:
            a = ease((t - TS - 0.1) / 0.15) * (1 - ease((t - (T3 - 0.3)) / 0.2))
            text(c, "AIR IN THE CHANNEL", 520, 400, 58, fill=BLU, sw=9, alpha=a)
            col = BLU if v < 1000 else WHT if v < 10000 else ORG if v < 25000 else YEL
            if v >= 29999:
                col = YEL
            big(c, f"{int(round(v / 100) * 100):,} K", 520, 570, 170, col, t, tc, a)
            if t >= t_cm:
                aw = ease((t - t_cm) / 0.15) * (1 - ease((t - (T3 - 0.3)) / 0.2))
                big(c, "A FEW CM WIDE", 430, 820, 70, WHT, t, t_cm, aw)
                c.set_source_rgba(1, 1, 1, aw)
                c.set_line_width(6)
                for dx in (-70, 70):
                    c.move_to(BX + dx + 10, 790)
                    c.line_to(BX + dx + 10, 850)
                c.move_to(BX - 60, 820)
                c.line_to(BX + 80, 820)
                c.stroke()
        pa = ease((t - (T3 - 0.1)) / 0.2) * (1 - ease((t - (T4 - 0.15)) / 0.2))  # panel 1: two discs
        pe = ease((t - (T5 - 0.1)) / 0.2) * (1 - ease((t - (T6 - 0.1)) / 0.2))  # panel 2: clock
        for pn in (pa, pe):
            if pn > 0:
                c.set_source_rgba(0.02, 0.02, 0.05, 0.9 * pn)
                c.paint()
        if pa > 0:
            pz = 1 + 0.05 * (t - T3) / (T4 - T3)
            c.save()
            c.translate(540, 800)
            c.scale(pz, pz)
            c.translate(-540, -800)
            pl = 1 + 0.04 * math.sin(t * 7)
            for cx, r0, gl_col, core, ta0, lab, num in ((300, 130, (1, 0.7, 0.2), (1, 0.93, 0.5), t_sun, "SUN SURFACE", "5,800 K"),
                                                         (730, 130, (0.5, 0.65, 1), (1, 1, 1), T3 + 0.1, "LIGHTNING", "30,000 K")):
                if t < ta0:
                    continue
                s_ = ease((t - ta0) / 0.2)
                gl = cairo.RadialGradient(cx, 780, r0 * 0.6, cx, 780, r0 * (2.4 if cx > 500 else 1.8))
                gl.add_color_stop_rgba(0, *gl_col, 0.8 * pa)
                gl.add_color_stop_rgba(1, *gl_col, 0)
                c.set_source(gl)
                c.arc(cx, 780, r0 * 2.4 * pl, 0, 2 * math.pi)
                c.fill()
                c.set_source_rgba(*core, pa * s_)
                c.arc(cx, 780, r0 * s_ * pl, 0, 2 * math.pi)
                c.fill()
                text(c, lab, cx, 1010, 54, fill=WHT, sw=8, alpha=pa * s_)
                big(c, num, cx, 1110, 90, YEL if cx > 500 else ORG, t, ta0, pa * s_)
            if t >= t_x5:
                big(c, "5X HOTTER", 520, 470, 150, YEL, t, t_x5, pa * ease((t - t_x5) / 0.05))
            c.restore()
        if pe > 0:
            k = (t - T5) / (T6 - T5)
            c.save()
            c.translate(540, 840)
            sc_ = (1 + 0.05 * k) * (1.25 if t >= t_fr else 1)  # shot change on the clock
            c.scale(sc_, sc_)
            c.set_source_rgba(1, 1, 1, 0.12 * pe)
            c.arc(0, 0, 200, 0, 2 * math.pi)
            c.fill()
            c.set_source_rgba(1, 1, 1, 0.8 * pe)
            c.set_line_width(14)
            c.arc(0, 0, 200, 0, 2 * math.pi)
            c.stroke()
            c.set_line_width(6)
            for i in range(12):
                a_ = i * math.pi / 6
                c.move_to(160 * math.cos(a_), 160 * math.sin(a_))
                c.line_to(185 * math.cos(a_), 185 * math.sin(a_))
            c.stroke()
            sw_ = ease((t - T5 - 0.3) / 1.0) * 0.9  # the heat covers a small slice of one second
            a0 = -math.pi / 2
            cool = ease((t - (T6 - 1.0)) / 0.6)
            c.set_source_rgba(*mix(RED, (0.5, 0.5, 0.55), cool), (0.55 + 0.25 * math.sin(t * 9)) * pe)
            c.move_to(0, 0)
            c.arc(0, 0, 196, a0, a0 + min(sw_, 0.6))  # red slice stays small: a fraction of a second
            c.close_path()
            c.fill()
            c.set_source_rgba(1, 1, 1, pe)
            c.set_line_width(10)
            c.move_to(0, 0)
            c.line_to(180 * math.cos(a0 + sw_), 180 * math.sin(a0 + sw_))
            c.stroke()
            c.restore()
            text(c, "ONLY A FRACTION", 540, 410, 90, fill=WHT, sw=13, alpha=pe)
            big(c, "OF A SECOND", 540, 1160, 125, YEL, t, T5 + 0.1, pe)
        if t_bl <= t < T5 - 0.1:
            a = 1 - ease((t - (T5 - 0.4)) / 0.3)
            if t < t_th:
                big(c, "BLASTS OUT", 540, 380, 100, WHT, t, t_bl, a)
            else:
                big(c, "THUNDER", 520, 440, 190, YEL, t, t_th, a)
        if t >= T6:
            big(c, "WOULD YOU", 540, 420, 130, WHT, t, T6)
            big(c, "DARE?", 540, 600, 190, YEL, t, T6 + 0.3, ease((t - T6 - 0.3) / 0.05))
        for tc_ in CUTS:  # impact frames on the shot changes
            if tc_ <= t < tc_ + 0.07:
                c.set_source_rgba(1, 1, 1, 0.85 * (1 - (t - tc_) / 0.07))
                c.paint()
        top_chip(c)
        draw_caption2(c, chunks, t, hi=HI)
        if t >= T6 + 0.9:
            k = 1 + 0.04 * math.sin(t * 6)
            c.save()
            c.translate(540, 1530)
            c.scale(k, k)
            text(c, "COMMENT BELOW", 0, 0, 100, fill=YEL, sw=14)
            c.restore()

    MUSIC = (os.path.join(os.getcwd(), "Rising Tide.mp3"), 2.0)  # track starts silent; sound begins at 2.0 s (music_probe)
    ev = [("pop-large-in", 0.1, 0.45), ("cinematic-thunder-big", TS + 0.15, 0.75), ("time-clock", T1 + 0.4, 0.3),
          ("tone-ding-high", wt(2, "30,000") + 0.25, 0.5), ("pop-large-in", t_x5, 0.4),
          ("whoosh-medium-hard", t_bl, 0.55), ("pop-large-in", T6, 0.4)]
    return voice, draw, MUSIC, ev, total, WORDS, T


MUSIC_GAIN = "auto"  # music RMS 12 dB under the voice, measured by real_mix

if __name__ == "__main__":
    voice, draw, MUSIC, ev, total, WORDS, T = build()
    nw = sum(len(w) for w in WORDS)
    vd = (T[-1] + (WORDS[-1][-1][2] - WORDS[-1][0][1])) - T[0]
    print("total", round(total, 1), "words", nw, "voice s", round(vd, 1), "wpm", round(nw / (vd / 60)), "T", [round(x, 1) for x in T])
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
    render_video(draw, total, "lightning4_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "lightning4_raw.wav", music_gain=MUSIC_GAIN, duck=0.6)
    finish("lightning4_video.mp4", "lightning4_raw.wav", "v4.mp4")
    print("done")
