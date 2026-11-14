"""What if you could drive to the Moon? (narrated, code-rendered, detailed scene)"""
import sys, math, random
from engine import *
import engine

engine.TEMPO = 1.14  # tighter pace for retention

LINES = [
    "What if you could drive to the Moon?",
    "At one hundred kilometers per hour, you reach space in just one hour.",
    "But the Moon is far. It takes one hundred sixty days, nonstop.",
    "Your wheels would spin almost two hundred million times.",
    "And you would burn twenty seven thousand liters of fuel.",
    "Would you do it? You still have to drive back.",
]
GAPS = [0.12, 0.12, 0.15, 0.15, 0.15, 0.2]

EARTH = (130, 1180, 200)
MOON = (830, 640, 135)
A, B = (250, 1085), (725, 735)  # road start and end
ANG = math.atan2(B[1] - A[1], B[0] - A[0])
DAYS, FUEL, KM = 160, 26900, 384400


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def blob(c, cx, cy, r, rng, n=12):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (0.6 + 0.4 * rng.random())
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    c.move_to(*mids[-1])
    for i in range(n):
        c.curve_to(*pts[i], *pts[i], *mids[i])
    c.close_path()


def shade(c, x, y, r):  # day/night shading from the upper left
    g = cairo.LinearGradient(x - r * 0.7, y - r * 0.7, x + r * 0.9, y + r * 0.9)
    g.add_color_stop_rgba(0, 0, 0, 0.05, 0)
    g.add_color_stop_rgba(0.55, 0, 0, 0.05, 0.1)
    g.add_color_stop_rgba(1, 0, 0, 0.08, 0.7)
    c.set_source(g)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()


def draw_earth(c, x, y, r):
    rng = random.Random(3)
    for k, (w, a) in enumerate([(1.55, 0.10), (1.3, 0.18), (1.12, 0.3)]):
        gl = cairo.RadialGradient(x, y, r, x, y, r * w)
        gl.add_color_stop_rgba(0, 0.4, 0.7, 1, a)
        gl.add_color_stop_rgba(1, 0.4, 0.7, 1, 0)
        c.set_source(gl)
        c.arc(x, y, r * w, 0, 2 * math.pi)
        c.fill()
    c.save()
    c.arc(x, y, r, 0, 2 * math.pi)
    c.clip()
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 0.18, 0.5, 0.9)
    g.add_color_stop_rgb(1, 0.03, 0.15, 0.45)
    c.set_source(g)
    c.paint()
    for _ in range(9):
        a, d = rng.uniform(0, 2 * math.pi), r * rng.uniform(0, 0.75)
        bx, by, br = x + d * math.cos(a), y + d * math.sin(a), rng.uniform(40, 85)
        blob(c, bx, by, br, rng)
        c.set_source_rgb(0.22, 0.52, 0.22)
        c.fill_preserve()
        c.set_source_rgba(0.55, 0.45, 0.25, 0.55)
        c.set_line_width(3)
        c.stroke()
    for sgn in (-1, 1):
        c.set_source_rgba(1, 1, 1, 0.85)
        c.save()
        c.translate(x, y + sgn * r * 0.97)
        c.scale(1, 0.28)
        c.arc(0, 0, r * 0.45, 0, 2 * math.pi)
        c.restore()
        c.fill()
    for _ in range(12):
        a, d = rng.uniform(0, 2 * math.pi), r * rng.uniform(0, 0.9)
        blob(c, x + d * math.cos(a), y + d * math.sin(a), rng.uniform(22, 50), rng, 9)
        c.set_source_rgba(1, 1, 1, 0.26)
        c.fill()
    c.restore()
    shade(c, x, y, r)
    c.set_source_rgba(0.6, 0.85, 1, 0.55)
    c.set_line_width(4)
    c.arc(x, y, r - 2, 0, 2 * math.pi)
    c.stroke()


def draw_moon(c, x, y, r):
    rng = random.Random(8)
    gl = cairo.RadialGradient(x, y, r, x, y, r * 1.4)
    gl.add_color_stop_rgba(0, 0.95, 0.95, 1, 0.3)
    gl.add_color_stop_rgba(1, 0.95, 0.95, 1, 0)
    c.set_source(gl)
    c.arc(x, y, r * 1.4, 0, 2 * math.pi)
    c.fill()
    c.save()
    c.arc(x, y, r, 0, 2 * math.pi)
    c.clip()
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 0.95, 0.94, 0.88)
    g.add_color_stop_rgb(1, 0.6, 0.6, 0.62)
    c.set_source(g)
    c.paint()
    for _ in range(4):
        a, d = rng.uniform(0, 2 * math.pi), r * rng.uniform(0, 0.55)
        blob(c, x + d * math.cos(a), y + d * math.sin(a), rng.uniform(30, 58), rng)
        c.set_source_rgba(0.42, 0.42, 0.46, 0.5)
        c.fill()
    for _ in range(34):
        a, d = rng.uniform(0, 2 * math.pi), r * rng.uniform(0, 0.95)
        cx, cy, cr = x + d * math.cos(a), y + d * math.sin(a), rng.uniform(4, 17)
        c.set_source_rgba(0.35, 0.35, 0.4, 0.45)
        c.arc(cx, cy, cr, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgba(1, 1, 1, 0.4)
        c.set_line_width(2)
        c.arc(cx, cy, cr, math.pi * 0.9, math.pi * 1.6)
        c.stroke()
    c.restore()
    shade(c, x, y, r)


def make_static():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.02, 0.02, 0.08)
    g.add_color_stop_rgb(1, 0.09, 0.03, 0.16)
    c.set_source(g)
    c.paint()
    for (nx, ny, nr, col) in [(180, 520, 650, (0.45, 0.15, 0.7)), (930, 1050, 700, (0.1, 0.3, 0.8)),
                              (560, 150, 560, (0.8, 0.2, 0.5))]:
        ng = cairo.RadialGradient(nx, ny, 0, nx, ny, nr)
        ng.add_color_stop_rgba(0, *col, 0.20)
        ng.add_color_stop_rgba(1, *col, 0)
        c.set_source(ng)
        c.paint()
    rng = random.Random(11)
    for _ in range(260):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 2.0)
        c.set_source_rgba(1, 1, 1, rng.uniform(0.25, 0.9))
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()
    draw_earth(c, *EARTH)
    draw_moon(c, *MOON)
    return s


def pill(c, x, y, w, h, a=0.12):
    c.set_source_rgba(1, 1, 1, a)
    c.new_sub_path()
    r = h / 2
    c.arc(x + r, y + r, r, math.pi / 2, 3 * math.pi / 2)
    c.arc(x + w - r, y + r, r, -math.pi / 2, math.pi / 2)
    c.close_path()


def panel(c, x, y, w, h, r=28):
    c.new_sub_path()
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.arc(x + w - r, y + r, r, 1.5 * math.pi, 2 * math.pi)
    c.arc(x + w - r, y + h - r, r, 0, 0.5 * math.pi)
    c.arc(x + r, y + h - r, r, 0.5 * math.pi, math.pi)
    c.close_path()


def draw_car(c, x, y, t):
    c.save()
    c.translate(x, y)
    c.rotate(ANG)
    c.scale(1.25, 1.25)
    beam = cairo.RadialGradient(34, 0, 2, 70, 0, 70)
    beam.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.55)
    beam.add_color_stop_rgba(1, 1, 0.95, 0.6, 0)
    c.set_source(beam)
    c.move_to(30, -4)
    c.line_to(110, -30)
    c.line_to(110, 22)
    c.line_to(30, 6)
    c.close_path()
    c.fill()
    fl = 14 + 8 * math.sin(t * 40)
    c.set_source_rgba(1, 0.55, 0.15, 0.9)
    c.move_to(-30, -5)
    c.line_to(-30 - fl, 0)
    c.line_to(-30, 5)
    c.close_path()
    c.fill()
    c.set_source_rgb(0.9, 0.2, 0.2)
    c.new_sub_path()
    c.move_to(-30, 8)
    c.line_to(-30, -6)
    c.curve_to(-30, -12, -26, -12, -20, -12)
    c.line_to(-12, -12)
    c.line_to(-4, -24)
    c.line_to(14, -24)
    c.line_to(24, -12)
    c.line_to(30, -10)
    c.curve_to(34, -8, 34, 4, 32, 8)
    c.close_path()
    c.fill()
    c.set_source_rgb(0.65, 0.88, 1)
    c.move_to(-2, -12)
    c.line_to(3, -21)
    c.line_to(12, -21)
    c.line_to(19, -12)
    c.close_path()
    c.fill()
    for wx in (-17, 18):
        c.set_source_rgb(0.08, 0.08, 0.1)
        c.arc(wx, 9, 8, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgb(0.7, 0.7, 0.75)
        c.arc(wx, 9, 3.5, 0, 2 * math.pi)
        c.fill()
    c.set_source_rgb(1, 0.95, 0.6)
    c.arc(31, -3, 3.5, 0, 2 * math.pi)
    c.fill()
    c.restore()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS)
    chunks = []
    for ww in WORDS:
        chunks += chunk_words(ww)
    t0, t_go, t_arr = T[1], T[2], T[5] - 0.3
    static = make_static()
    srng = random.Random(21)
    TWINK = [(srng.uniform(0, W), srng.uniform(0, H), srng.uniform(1.2, 2.6), srng.uniform(0, 6)) for _ in range(70)]
    SPARK = [(srng.uniform(0, 2 * math.pi), srng.uniform(150, 420), srng.choice([(1, 0.88, 0.15), (1, 1, 1), (0.5, 1, 0.5)]))
             for _ in range(44)]
    hist = []
    STREAK = [(srng.uniform(0, W), srng.uniform(0, H), srng.uniform(40, 130)) for _ in range(46)]
    MILES = [(0.093, "36,000 KM: SATELLITES", 50, (0.7, 0.9, 1)), (0.5, "HALFWAY!", 96, (1, 0.88, 0.15))]

    def prog(t):
        if t < t0:
            return 0.0, 0.0
        if t < t_go:
            return 0.045 * ease((t - t0) / (t_go - t0)), 0.0
        r = min(1.0, (t - t_go) / (t_arr - t_go))
        return 0.045 + 0.955 * r, r

    def cross(m):
        return t_go + m * (t_arr - t_go)

    MODES = ["close", "follow", "wide", "moon"]
    CUT = 1.6

    def cam(t, x, y):
        if t < T[1]:  # hook: close on Earth
            z, tx, ty = lerp(1.7, 1.4, ease((t - T[0]) / (T[1] - T[0]))), EARTH[0] + 150, EARTH[1] - 120
        else:  # hard cuts every CUT seconds, slow push-in inside each shot
            i = int((t - T[1]) / CUT)
            drift = 1 + 0.06 * min(1.0, (t - T[1] - i * CUT) / CUT)
            z, tx, ty = {"close": (2.2, x, y), "follow": (1.4, x, y), "wide": (1.0, W / 2, H / 2),
                         "moon": (1.7, MOON[0] - 80, MOON[1] + 120)}[MODES[i % 4]]
            z *= drift
        if t > t_arr:  # pull back to show Earth, road and Moon
            k = ease((t - t_arr) / 1.2)
            z, tx, ty = lerp(1.4, 1.0, k), lerp(x, W / 2, k), lerp(y, H / 2, k)
        hx, hy = W / 2 / z, H / 2 / z
        return z, min(max(tx, hx), W - hx), min(max(ty, hy), H - hy)

    def draw(c, t, tot):
        pp, pr = prog(t)
        x, y = lerp(A[0], B[0], pp), lerp(A[1], B[1], pp)
        z, camx, camy = cam(t, x, y)
        ag = (t - T[1]) % CUT if t >= T[1] else 9.0
        sh = 7 * (1 - ag / 0.12) if (t - T[1] >= CUT and ag < 0.12) else 0.0
        c.save()
        c.translate(W / 2 + sh * math.sin(t * 90), H / 2 + sh * math.cos(t * 70))
        c.scale(z, z)
        c.translate(-camx, -camy)
        c.set_source_surface(static, 0, 0)
        c.paint()
        for (sx, sy, sr, ph) in TWINK:
            c.set_source_rgba(1, 1, 1, 0.5 + 0.5 * math.sin(t * 2.2 + ph))
            c.arc(sx, sy, sr, 0, 2 * math.pi)
            c.fill()
        ea, ma = 1 - ease((t - t_go) / 0.5), ease((t - t_arr + 0.5) / 0.5)
        if ea > 0:
            text(c, "EARTH", EARTH[0] + 40, 940, 44, fill=(0.7, 0.9, 1), sw=7, alpha=ea)
        if ma > 0:
            text(c, "MOON", MOON[0], 835, 44, fill=(0.9, 0.9, 1), sw=7, alpha=ma)
        # road
        cs = [(0.3, 0.8, 1, 0.12, 74), (0.06, 0.06, 0.14, 0.6, 46)]
        for (r_, g_, b_, a_, w_) in cs:
            c.set_source_rgba(r_, g_, b_, a_)
            c.set_line_width(w_)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(*A)
            c.line_to(*B)
            c.stroke()
        nx, ny = -math.sin(ANG), math.cos(ANG)
        c.set_source_rgba(1, 1, 1, 0.55)
        c.set_line_width(3)
        for sgn in (-1, 1):
            c.move_to(A[0] + sgn * 21 * nx, A[1] + sgn * 21 * ny)
            c.line_to(B[0] + sgn * 21 * nx, B[1] + sgn * 21 * ny)
            c.stroke()
        c.set_source_rgba(1, 0.88, 0.15, 0.9)
        c.set_line_width(5)
        c.set_line_cap(cairo.LINE_CAP_BUTT)
        c.set_dash([26, 22], -t * 55)
        c.move_to(*A)
        c.line_to(*B)
        c.stroke()
        c.set_dash([])
        # car and exhaust trail
        hist.append((x, y))
        for i, (hx, hy) in enumerate(hist[-16:]):
            c.set_source_rgba(1, 0.6, 0.2, (i + 1) / 16 * 0.35)
            c.arc(hx, hy, 4 + 6 * i / 16, 0, 2 * math.pi)
            c.fill()
        draw_car(c, x, y, t)
        c.restore()
        for m, lab, sz, col in MILES:  # milestone pop-ups, centred on screen
            age = t - cross(m)
            if 0 <= age < 1.5:
                al = ease(age / 0.2) * (1 - ease((age - 1.0) / 0.5))
                text(c, lab, 540, 900, sz, fill=col, sw=12, alpha=al)
        if t_go <= t <= t_arr + 0.4:  # speed streaks
            fade = 1.0 if t < t_arr else max(0.0, 1 - (t - t_arr) / 0.4)
            ddx, ddy = -math.cos(ANG), -math.sin(ANG)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_width(3)
            for i, (qx, qy, ln) in enumerate(STREAK):
                px, py = (qx + ddx * t * 900) % W, (qy + ddy * t * 900) % H
                c.set_source_rgba(1, 1, 1, 0.28 * fade)
                c.move_to(px, py)
                c.line_to(px - ddx * ln, py - ddy * ln)
                c.stroke()
        if abs(t - cross(0.5)) < 0.2 or 0 <= t - t_arr < 0.25:  # flash on halfway and on arrival
            base = cross(0.5) if abs(t - cross(0.5)) < 0.2 else t_arr
            c.set_source_rgba(1, 1, 1, 0.35 * max(0.0, 1 - abs(t - base) / 0.2))
            c.paint()
        if t - T[1] >= CUT and ag < 0.1 and t < t_arr:  # white flash on every cut
            c.set_source_rgba(1, 1, 1, 0.28 * (1 - ag / 0.1))
            c.paint()
        top_chip(c)
        if t < T[1]:
            a = 1 - ease((t - T[0] - 0.8) / 0.4)
            s = 1.25 - 0.25 * ease(t / 0.25)
            c.save()
            c.translate(540, 355)
            c.scale(s, s)
            c.translate(-540, -355)
            text(c, "DRIVE TO", 540, 290, 118, alpha=a, sw=18)
            text(c, "THE MOON?", 540, 420, 150, fill=(1, 0.88, 0.15), alpha=a, sw=20)
            c.restore()
        else:
            a = ease((t - T[1]) / 0.4)
            c.save()
            c.push_group()
            panel(c, 50, 175, 980, 285)
            c.set_source_rgba(0.05, 0.08, 0.2, 0.62)
            c.fill_preserve()
            c.set_source_rgba(0.6, 0.85, 1, 0.45)
            c.set_line_width(3)
            c.stroke()
            c.pop_group_to_source()
            c.paint_with_alpha(a)
            c.restore()
            stage1 = t < t_go
            km = KM * pr
            if stage1:
                mid_lab, mid_val, mid_unit = "ALTITUDE", f"{int(100 * ease((t - t0) / (t_go - t0)))}", "KM"
            else:
                mid_lab, mid_val, mid_unit = "DISTANCE", f"{int(km):,}", "KM"
            for cx, lab, val, unit, col in [(215, "DAY", f"{int(DAYS * pr)}", "OF 160", (1, 0.88, 0.15)),
                                            (540, mid_lab, mid_val, mid_unit, (1, 1, 1)),
                                            (865, "FUEL USED", f"{int(FUEL * pr):,}", "LITERS", (1, 0.5, 0.25))]:
                text(c, lab, cx, 240, 38, fill=(0.7, 0.9, 1), sw=6, alpha=a)
                text(c, val, cx, 350, 92, fill=col, sw=12, alpha=a)
                text(c, unit, cx, 398, 34, fill=(0.7, 0.9, 1), sw=6, alpha=a)
            c.set_source_rgba(1, 1, 1, 0.2 * a)
            c.rectangle(90, 425, 900, 14)
            c.fill()
            c.set_source_rgba(1, 0.88, 0.15, a)
            c.rectangle(90, 425, 900 * pr, 14)
            c.fill()
            pill(c, 335, 478, 410, 56, 0.14 * a)
            c.fill()
            text(c, "SPEED  100 KM/H", 540, 522, 40, fill=(1, 1, 1), sw=7, alpha=a)
            if T[1] + 0.6 * D[1] <= t < t_go:
                ca = ease((t - T[1] - 0.6 * D[1]) / 0.3)
                text(c, "100 KM = SPACE", 390, 620, 66, fill=(1, 0.88, 0.15), sw=11, alpha=ca)
                text(c, "IN JUST 1 HOUR", 390, 690, 50, fill=(1, 1, 1), sw=8, alpha=ca)
            for ti, l1, l2 in ((T[3] + 0.5 * D[3], "190 MILLION", "WHEEL TURNS"), (T[4] + 0.55 * D[4], "540 GAS STOPS", "WITH A 50 L TANK")):
                ag2 = t - ti
                if 0 <= ag2 < 1.8:
                    al = ease(ag2 / 0.15) * (1 - ease((ag2 - 1.4) / 0.4))
                    pop = 1 + 0.25 * max(0.0, 1 - ag2 / 0.2)
                    c.save()
                    c.translate(540, 700)
                    c.scale(pop, pop)
                    text(c, l1, 0, -20, 84, fill=(1, 0.88, 0.15), sw=13, alpha=al)
                    text(c, l2, 0, 55, 52, fill=(1, 1, 1), sw=9, alpha=al)
                    c.restore()
            if t >= t_arr:
                ta = t - t_arr
                text(c, "ARRIVED!", 390, 670, 110, fill=(0.5, 1, 0.5), sw=14, alpha=ease(ta / 0.3))
                for (ang, sp, col) in SPARK:
                    d = sp * (1 - math.exp(-ta * 2.5))
                    al = max(0.0, 1 - ta / 1.6)
                    c.set_source_rgba(*col, al)
                    c.arc(MOON[0] + d * math.cos(ang), MOON[1] + d * math.sin(ang), 5, 0, 2 * math.pi)
                    c.fill()
        draw_caption(c, chunks, t, y=1480)
        if t > tot - 2.2:
            text(c, "+160 DAYS TO DRIVE BACK", 540, 1690, 58, fill=(1, 0.5, 0.25), sw=10, alpha=ease((t - tot + 2.2) / 0.3))
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 10)
        c.fill()

    MUSIC = (os.path.join(AUDIO, "music", "Impact Moderato.mp3"), 2.0)
    ev = [("whoosh-medium-medium", T[0], 0.5),
          ("pop-large-in", T[1] + 0.6 * D[1], 0.5),
          ("whoosh-fast-hard", t_go, 0.55),
          ("riser-4s-strong", t_arr, 0.55),
          ("impact-heavy-hard", t_arr, 0.8),
          ("tone-ding-high", t_arr, 0.5),
          ("shimmer-medium-bright", t_arr + 0.1, 0.6),
          ("pop-large-in", cross(0.093), 0.45),
          ("whoosh-fast-hard", cross(0.5), 0.55),
          ("pop-large-in", cross(0.5) + 0.05, 0.5),
          ("pop-large-in", T[3] + 0.5 * D[3], 0.5),
          ("pop-large-in", T[4] + 0.55 * D[4], 0.5),
          ("sting-minimal-short", total - 1.9, 0.7)]
    for i in range(1, int((t_arr - T[1]) / CUT) + 1):
        ev.append(("whoosh-fast-hard" if i % 2 else "pop-large-in", T[1] + i * CUT, 0.3))
    tk = t_go + 0.4
    while tk < t_arr - 4:
        ev.append(("time-clock", tk, 0.15))
        tk += 1.5
    return voice, draw, MUSIC, ev, total


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total = build()
    print("total", round(total, 1))
    if "--dry" in sys.argv:
        sys.exit()
    render_video(draw, total, "drive_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "drive_audio.wav")
    finish("drive_video.mp4", "drive_audio.wav", "whatif_drive_final.mp4")
    print("done")
