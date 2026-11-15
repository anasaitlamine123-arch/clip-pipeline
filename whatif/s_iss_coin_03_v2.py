"""What if you dropped a coin from the ISS? Fiction-free physics: orbital speed ~7.66 km/s (theskylive.com, spacecentre.nz),
altitude ~400 km (secondary sources). View co-moves with the station; the Earth is drawn sped up and NOT to scale (stated on screen).
Run from jobs/<job>/short-03/:  python ../../../whatif/s_iss_coin_03_v2.py [--dry] [--frames 0,3,8]"""
import sys, math, os, random
from engine import *
import engine

engine.TEMPO = float(os.environ.get("ISS_TEMPO", "1.25"))
VOICE_ID = "en-US-BrianMultilingualNeural"
LINES = [
    "What if you dropped a coin from the space station?",
    "You would expect it to fall straight down to the ground.",
    "But the station moves sideways at about 7.66 kilometres a second.",
    "The coin keeps that same sideways speed.",
    "So it does not fall straight down. It stays close to the station.",
    "Air drag slowly lowers it, over a long time.",
    "The station flies about 400 kilometres up.",
    "Did you expect it to fall straight down? Comment below.",
]
GAPS = [0.3, 0.3, 0.3, 0.3, 0.35, 0.3, 0.3, 0.1]
HI = {"sideways"}
YEL, WHT, BLU, RED = (1, 0.88, 0.15), (1, 1, 1), (0.7, 0.9, 1), (1, 0.3, 0.3)
E, R_E, R_O = (540, 2540), 1300, 1780  # Earth centre, Earth radius, orbit radius (px, not to scale)
STN = (540, 760)
OMEGA = 0.06  # rad/s, sped-up scroll of the world under the station

rng = random.Random(5)
STARS = []
for _ in range(900):
    r, a = rng.uniform(1350, 2800), rng.uniform(0, 2 * math.pi)
    STARS.append((r * math.sin(a), -r * math.cos(a), rng.uniform(0.9, 2.6), rng.uniform(0, 6)))
LAND = [(i * 2 * math.pi / 16 + rng.uniform(-.1, .1), rng.uniform(260, 520), rng.uniform(40, 80)) for i in range(16)]
LAND += [(rng.uniform(0, 2 * math.pi), rng.uniform(60, 160), rng.uniform(20, 50)) for _ in range(40)]
CLOUD = [(i * 2 * math.pi / 14 + rng.uniform(-.1, .1), rng.uniform(200, 450), rng.uniform(18, 34)) for i in range(14)]
STREAK = [(rng.uniform(0, W), rng.uniform(880, 1200), rng.uniform(80, 220)) for _ in range(28)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def blob(c, ang, rad, w, h):
    c.save()
    c.rotate(ang)
    c.translate(0, -rad)
    c.scale(w / 2, h / 2)
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()


def draw_world(c, t):
    th = OMEGA * t
    c.save()
    c.translate(*E)
    c.save()
    c.rotate(-th)
    for (x, y, r, ph) in STARS:
        c.set_source_rgba(1, 1, 1, 0.45 + 0.45 * math.sin(t * 2.2 + ph))
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()
    c.restore()
    g = cairo.RadialGradient(0, 0, R_E, 0, 0, R_E + 90)  # atmosphere
    g.add_color_stop_rgba(0, 0.4, 0.7, 1, 0.55)
    g.add_color_stop_rgba(1, 0.4, 0.7, 1, 0)
    c.set_source(g)
    c.arc(0, 0, R_E + 90, 0, 2 * math.pi)
    c.fill()
    g = cairo.RadialGradient(-250, -R_E + 150, 100, 0, 0, R_E)
    g.add_color_stop_rgb(0, 0.25, 0.55, 0.95)
    g.add_color_stop_rgb(1, 0.03, 0.12, 0.35)
    c.set_source(g)
    c.arc(0, 0, R_E, 0, 2 * math.pi)
    c.fill()
    c.save()
    c.arc(0, 0, R_E, 0, 2 * math.pi)
    c.clip()
    c.rotate(-th)
    c.set_source_rgba(0.25, 0.6, 0.3, 0.9)
    for ang, w, h in LAND:
        blob(c, ang, R_E - 25, w, h)
        c.fill()
    c.set_source_rgba(1, 1, 1, 0.5)
    for ang, w, h in CLOUD:
        blob(c, ang + 0.18, R_E - 8, w, h)
        c.fill()
    c.restore()
    c.set_source_rgba(1, 1, 1, 0.22)  # orbit path, dashes slide left as the station moves right
    c.set_line_width(5)
    c.set_dash([36, 30], th * R_O)
    c.arc(0, 0, R_O, -math.pi / 2 - 0.45, -math.pi / 2 + 0.45)
    c.stroke()
    c.set_dash([])
    c.restore()


def draw_iss(c, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.set_source_rgb(0.92, 0.95, 1)
    c.rectangle(-20, -15, 40, 30)
    c.fill()
    c.set_source_rgb(0.25, 0.55, 1)
    for sx in (-92, 32):
        c.rectangle(sx, -26, 60, 52)
        c.fill()
    c.set_source_rgb(0.92, 0.95, 1)
    c.set_line_width(5)
    c.move_to(-32, 0)
    c.line_to(-20, 0)
    c.move_to(20, 0)
    c.line_to(32, 0)
    c.stroke()
    c.restore()


def draw_coin(c, x, y, t, a=1.0):
    k = max(0.18, abs(math.cos(t * 6)))
    c.save()
    c.translate(x, y)
    c.scale(k, 1)
    c.set_source_rgba(1, 0.8, 0.2, a)
    c.arc(0, 0, 38, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(0.75, 0.5, 0.05, a)
    c.set_line_width(5)
    c.arc(0, 0, 28, 0, 2 * math.pi)
    c.stroke()
    c.restore()


def arrow(c, x0, x1, y, a):
    c.set_source_rgba(*YEL, a)
    c.rectangle(x0, y - 7, x1 - x0 - 24, 14)
    c.fill()
    c.move_to(x1, y)
    c.line_to(x1 - 34, y - 24)
    c.line_to(x1 - 34, y + 24)
    c.close_path()
    c.fill()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, voice=VOICE_ID)
    chunks = []
    for ww in WORDS:
        chunks += phrase_chunks(ww)

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    tr = T[0] + D[0]  # release
    tg = T[1] + 0.3  # ghost coin starts falling

    def coin_pos(t):
        k = ease((t - tr) / 1.0) if t >= tr else 0.0
        drag = 70 * ease((t - T[5]) / (D[5] + 0.5))
        slide = 70 * ease((t - 8.0) / 2.2)  # review: coin moves during the 0:08-0:10 hold
        fall = 200 * max(0.0, min(1.0, (t - T[5]) / (total - T[5])))  # review: steady fall 0:16 to the end
        return (STN[0] + 150 * k + slide + 4 * math.sin(t * 2),
                STN[1] + 90 + 80 * k + drag + fall + 4 * math.cos(t * 1.7))

    def big(c, t, t0, t1, label, main, size, col=YEL, last=False):
        if not (t0 <= t < t1):
            return
        a = (ease((t - t0) / 0.08) if t0 > 0 else 1.0) * (1.0 if last else 1 - ease((t - (t1 - 0.2)) / 0.2))
        pop = 1 + 0.18 * max(0.0, 1 - (t - t0) / 0.18)
        size = min(size, size * 900 / text_width(c, main, size))
        c.save()
        hook = label == "DROP A COIN"
        c.translate(520, 560)  # pop scales about the text block, not the screen corner
        c.scale(pop, pop)
        text(c, label, 0, (500 if hook else 480) - 560, 108 if hook else 54, fill=WHT if hook else BLU,
             sw=17 if hook else 8, alpha=a)
        text(c, main, 0, (640 if hook else 625) - 560, size, fill=col, sw=size * 0.14, alpha=a)
        c.restore()

    def banner(c, t):
        cur = None
        for ch in chunks:
            if ch[0][1] - 0.02 <= t <= ch[-1][2] + 0.12:
                cur = ch
        if cur is None:
            return
        size, ws = 76, [w[0].upper() for w in cur]
        wd = [text_width(c, w, size) for w in ws]
        sp = size * 0.3
        tot = sum(wd) + sp * (len(ws) - 1)
        sc = min(1.0, 860 / tot)
        a = ease((t - (cur[0][1] - 0.02)) / 0.08)
        x = 520 - tot * sc / 2
        rounded_rect(c, x - 34, 240, tot * sc + 68, 120, 28)
        c.set_source_rgba(1, 1, 1, 0.96 * a)
        c.fill()
        for w, ww, wdt in zip(cur, ws, wd):
            if w[0].lower().strip(".,?!:;'\"") in HI:
                rounded_rect(c, x - 10, 262, wdt * sc + 20, 76, 14)
                c.set_source_rgba(*YEL, a)
                c.fill()
            text(c, ww, x + wdt * sc / 2, 328, size * sc, fill=(0.05, 0.05, 0.08), sw=0, alpha=a)
            x += (wdt + sp) * sc

    def draw(c, t, tot):
        c.set_source_rgb(0.01, 0.01, 0.05)
        c.paint()
        c.save()  # slow push-in on the whole scene (5 %)
        s = 1 + 0.05 * t / tot
        c.translate(540, 760)
        c.scale(s, s)
        c.translate(-540, -760)
        draw_world(c, t)
        if T[2] <= t < T[4]:  # speed streaks
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_width(3)
            for (qx, qy, ln) in STREAK:
                px = (qx - t * 1500) % (W + 300)
                c.set_source_rgba(1, 1, 1, 0.2 * ease((t - T[2]) / 0.3) * (1 - ease((t - T[4] + 0.3) / 0.3)))
                c.move_to(px, qy)
                c.line_to(px + ln, qy)
                c.stroke()
        x_end = T[5] + 0.3  # expected straight-down path, then barred
        if T[1] <= t < x_end:
            al = ease((t - T[1]) / 0.3) * (1 - ease((t - x_end + 0.3) / 0.3))
            c.set_source_rgba(1, 1, 1, 0.8 * al)
            c.set_line_width(6)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_dash([1, 18])
            c.move_to(540, STN[1] + 110)
            c.line_to(540, E[1] - R_E)
            c.stroke()
            c.set_dash([])
            if t >= wt(4, "not"):
                kx = ease((t - wt(4, "not")) / 0.15)
                c.set_source_rgba(*RED, al)
                c.set_line_width(16)
                for sg in (-1, 1):
                    c.move_to(540 - 48 * kx, 1010 - 48 * kx * sg)
                    c.line_to(540 + 48 * kx, 1010 + 48 * kx * sg)
                    c.stroke()
        if tg <= t < tg + 1.8:  # ghost: the fall you expect
            yg = STN[1] + 90 + 0.5 * 368 * (t - tg) ** 2
            if yg < E[1] - R_E:
                draw_coin(c, 540, yg, t, 0.55)
        draw_iss(c, STN[0], STN[1], 1.5)
        cx, cy = coin_pos(t)
        draw_coin(c, cx if t >= tr else STN[0], cy, t)
        if t < T[3]:
            text(c, "ISS", 290, 775, 44, fill=BLU, sw=7, alpha=0.9 * (1 - ease((t - T[2]) / 0.3)))
        if T[2] + 0.4 <= t < T[5]:  # sideways arrows (station, then coin)
            p = 1 + 0.08 * math.sin(t * 8)
            arrow(c, 720, 720 + 170 * p, STN[1], ease((t - T[2] - 0.4) / 0.2) * (1 - ease((t - T[5] + 0.2) / 0.2)))
            if t >= T[3]:
                arrow(c, cx + 62, cx + 62 + 110 * p, cy, ease((t - T[3]) / 0.2) * (1 - ease((t - T[5] + 0.2) / 0.2)))
        if t >= wt(6, "400") - 0.2:  # altitude marker
            a = ease((t - wt(6, "400") + 0.2) / 0.3)
            c.set_source_rgba(*YEL, a)
            c.set_line_width(8)
            c.move_to(190, STN[1])
            c.line_to(190, 1236)
            c.stroke()
            for yy in (STN[1], 1236):
                c.move_to(160, yy)
                c.line_to(220, yy)
                c.stroke()
            text(c, "~400 KM", 380, 1000, 64, fill=YEL, sw=9, alpha=a)
        if t >= T[2]:
            text(c, "ILLUSTRATION, NOT TO SCALE", 520, 1215, 34, fill=BLU, sw=6, alpha=0.7 * ease((t - T[2]) / 0.4))
        c.restore()
        top_chip(c)
        big(c, t, 0, T[1] - 0.05, "DROP A COIN", "FROM THE ISS", 128, YEL)
        big(c, t, T[1], T[2] - 0.05, "YOU'D EXPECT", "STRAIGHT DOWN", 120, WHT)
        v = 7.66 * ease((t - T[2]) / (wt(2, "7.66") + 0.4 - T[2]))
        big(c, t, T[2], T[3] - 0.05, "STATION, SIDEWAYS", f"{v:.2f} KM/S", 140)
        big(c, t, T[3], T[4] - 0.05, "COIN, SAME SPEED", "7.66 KM/S", 140)
        big(c, t, T[4], T[5] - 0.05, "NOT STRAIGHT DOWN", "STAYS CLOSE", 130)
        big(c, t, T[5], T[6] - 0.05, "AIR DRAG", "VERY SLOWLY", 130, WHT)
        big(c, t, T[6], T[7] - 0.05, "ISS ALTITUDE", "ABOUT 400 KM", 120)
        big(c, t, T[7], 1e9, "DID YOU EXPECT THAT?", "COMMENT BELOW", 124, YEL, last=True)
        banner(c, t)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 8)
        c.fill()

    MUSIC = (os.path.join(HERE_JOB, "Mesmerizing Galaxy Loop.mp3"), 0.0)
    ev = [("pop-large-in", 0.05, 0.4),
          ("faller-2s-strong", tg, 0.5),
          ("pop-large-in", wt(2, "7.66"), 0.4),
          ("whoosh-medium-medium", T[3], 0.4),
          ("tone-ding-high", wt(4, "stays"), 0.5),
          ("shimmer-medium-bright", wt(6, "400"), 0.3),
          ("pop-large-in", T[7], 0.4)]
    ev += [("time-clock", T[5] + 0.3 + 0.5 * i, 0.3) for i in range(3)]
    return voice, draw, MUSIC, ev, total, T, WORDS


HERE_JOB = os.getcwd()

if __name__ == "__main__":
    voice, draw, MUSIC, ev, total, T, WORDS = build()
    nw = sum(len(w) for w in WORDS)
    vdur = (len(voice) / SR - 0.35) / 60
    print("total", round(total, 1), "words", nw, "wpm_approx", round(nw / ((T[-1] + 3 - T[0]) / 60)))
    print("T", [round(x, 2) for x in T])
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
    render_video(draw, total, "iss_v2_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "iss_v2_raw.wav", music_gain="auto", duck=0.55)
    finish("iss_v2_video.mp4", "iss_v2_raw.wav", "iss_v2.mp4")
    print("done")
