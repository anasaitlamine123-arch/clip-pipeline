"""What if you fell through a hole straight through the Earth? (narrated, code-rendered)"""
import sys, math, random
from engine import *

LINES = [
    "What if you dug a hole straight through the Earth and jumped in?",
    "In theory, you would fall faster and faster for twenty one minutes.",
    "At the center, you would hit twenty eight thousand kilometers per hour.",
    "And around you, it is as hot as the surface of the Sun.",
    "Then gravity slows you down. Forty two minutes after you jumped, you pop out the other side.",
    "You hang there for one second, then fall right back in. Forever.",
    "Would you jump in?",
]
GAPS = [0.3, 0.3, 0.3, 0.35, 0.35, 0.4, 0.3]

rng = random.Random(5)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.4), rng.uniform(0.3, 1)) for _ in range(220)]
CX, CY, R = 540, 900, 380
LAYERS = [  # (name, outer fraction, inner color, outer color, temp)
    ("CRUST", 1.0, (0.35, 0.55, 0.25), (0.5, 0.35, 0.2), "THIN AND COLD"),
    ("MANTLE", 0.95, (0.95, 0.4, 0.12), (0.8, 0.2, 0.08), "~1,500 C"),
    ("OUTER CORE", 0.55, (1.0, 0.8, 0.2), (1.0, 0.6, 0.1), "~4,500 C"),
    ("INNER CORE", 0.2, (1.0, 0.98, 0.8), (1.0, 0.9, 0.5), "~5,500 C"),
]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def layer_of(s):
    r = abs(s)
    if r > 0.95:
        return 0
    if r > 0.55:
        return 1
    if r > 0.2:
        return 2
    return 3


def draw_space(c, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.02, 0.02, 0.09)
    g.add_color_stop_rgb(1, 0.10, 0.03, 0.18)
    c.set_source(g)
    c.paint()
    for (x, y, r, a) in STARS:
        c.set_source_rgba(1, 1, 1, a * (0.7 + 0.3 * math.sin(t * 2 + x)))
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()


def draw_earth(c, t, heat):
    gl = cairo.RadialGradient(CX, CY, R, CX, CY, R * 1.3)
    gl.add_color_stop_rgba(0, 0.4, 0.7, 1, 0.35)
    gl.add_color_stop_rgba(1, 0.4, 0.7, 1, 0)
    c.set_source(gl)
    c.arc(CX, CY, R * 1.3, 0, 2 * math.pi)
    c.fill()
    prev = None
    for name, frac, ic, oc, _ in LAYERS:
        rad = R * frac
        g = cairo.RadialGradient(CX, CY, rad * 0.5, CX, CY, rad)
        g.add_color_stop_rgb(0, *ic)
        g.add_color_stop_rgb(1, *oc)
        c.set_source(g)
        c.arc(CX, CY, rad, 0, 2 * math.pi)
        c.fill()
    # ocean sliver on the rim
    c.set_source_rgba(0.2, 0.5, 0.9, 0.9)
    c.set_line_width(8)
    c.arc(CX, CY, R - 4, 0, 2 * math.pi)
    c.stroke()
    # heat glow at core
    if heat > 0:
        g = cairo.RadialGradient(CX, CY, 0, CX, CY, R * 0.6)
        g.add_color_stop_rgba(0, 1, 1, 0.8, 0.5 * heat)
        g.add_color_stop_rgba(1, 1, 0.6, 0.1, 0)
        c.set_source(g)
        c.arc(CX, CY, R * 0.6, 0, 2 * math.pi)
        c.fill()
    # the hole
    c.set_source_rgba(0.03, 0.02, 0.06, 0.95)
    c.rectangle(CX - 9, CY - R, 18, 2 * R)
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.5)
    c.set_line_width(2)
    c.move_to(CX - 9, CY - R)
    c.line_to(CX - 9, CY + R)
    c.move_to(CX + 9, CY - R)
    c.line_to(CX + 9, CY + R)
    c.stroke()


def draw_person(c, y, trail, standing):
    if standing:
        c.set_source_rgb(1, 1, 1)
        c.arc(CX + 60, CY - R - 34, 13, 0, 2 * math.pi)
        c.fill()
        c.set_line_width(7)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(CX + 60, CY - R - 21)
        c.line_to(CX + 60, CY - R + 8)
        c.move_to(CX + 60, CY - R - 12)
        c.line_to(CX + 42, CY - R - 4)
        c.move_to(CX + 60, CY - R - 12)
        c.line_to(CX + 78, CY - R - 4)
        c.move_to(CX + 60, CY - R + 8)
        c.line_to(CX + 50, CY - R + 28)
        c.move_to(CX + 60, CY - R + 8)
        c.line_to(CX + 70, CY - R + 28)
        c.stroke()
        return
    for i, ty in enumerate(trail):
        a = (i + 1) / len(trail) * 0.45
        c.set_source_rgba(1, 1, 0.8, a)
        c.arc(CX, ty, 7 + 6 * i / len(trail), 0, 2 * math.pi)
        c.fill()
    g = cairo.RadialGradient(CX, y, 4, CX, y, 52)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.9)
    g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g)
    c.arc(CX, y, 52, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgb(1, 1, 1)
    c.arc(CX, y, 17, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgb(0.1, 0.1, 0.2)
    c.arc(CX, y, 7, 0, 2 * math.pi)
    c.fill()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS)
    chunks = []
    for ww in WORDS:
        chunks += chunk_words(ww)
    t_jump = T[1] - 0.05
    t_mid = T[2] + 1.55
    t_exit = T[4] + D[4] * 0.9
    t_back = total - 0.8
    pts = [(t_jump, 0.0), (t_mid, 21.0), (t_exit, 42.0), (t_back, 84.0)]

    def tau(t):
        if t <= pts[0][0]:
            return 0.0
        for (ta, xa), (tb, xb) in zip(pts, pts[1:]):
            if t <= tb:
                return lerp(xa, xb, (t - ta) / (tb - ta))
        return 84.0

    def sval(t):
        return -math.cos(math.pi * tau(t) / 42.0)

    # layer crossing times for sfx
    cross = []
    last = layer_of(sval(t_jump))
    tt = t_jump
    while tt < t_back:
        l = layer_of(sval(tt))
        if l != last:
            cross.append(tt)
            last = l
        tt += 1 / 60

    def zoom(t):
        z = lerp(2.5, 1.0, ease((t - (t_jump - 0.1)) / 1.1)) if t < t_back - 1.0 else lerp(1.0, 2.5, ease((t - (t_back - 1.0)) / 1.0))
        return z

    hist = []

    def draw(c, t, tot):
        s = sval(t)
        y = CY + s * R
        draw_space(c, t)
        speed = 28000 * abs(math.sin(math.pi * tau(t) / 42.0))
        tm = tau(t)
        heat = max(0.0, 1 - abs(s) / 0.35)
        z = zoom(t)
        c.save()
        c.translate(CX, CY - R)
        c.scale(z, z)
        c.translate(-CX, -(CY - R))
        shake = 0
        if abs(t - t_mid) < 0.6:
            shake = 8 * (1 - abs(t - t_mid) / 0.6)
        if shake:
            c.translate(random.uniform(-shake, shake), random.uniform(-shake, shake))
        draw_earth(c, t, heat)
        standing = t < t_jump
        hist.append(y)
        trail = hist[-18:] if not standing else []
        if t >= t_jump:
            draw_person(c, y, trail, False)
        else:
            draw_person(c, y, [], True)
        c.restore()

        top_chip(c)
        # hook title
        if t < T[1] + 0.2:
            a = 1 - ease((t - T[1]) / 0.25)
            text(c, "A HOLE THROUGH", 540, 290, 118, alpha=a, sw=18)
            text(c, "THE EARTH", 540, 420, 150, fill=(1, 0.88, 0.15), alpha=a, sw=20)
        else:
            a = ease((t - T[1]) / 0.4)
            # HUD
            text(c, "SPEED", 270, 270, 46, fill=(0.7, 0.9, 1), sw=8, alpha=a)
            sp_col = (1, 0.88, 0.15) if speed < 20000 else (1, 0.45, 0.2)
            text(c, f"{int(speed):,}", 270, 380, 120, fill=sp_col, sw=16, alpha=a)
            text(c, "KM/H", 270, 440, 46, fill=(0.7, 0.9, 1), sw=8, alpha=a)
            mm = int(tm)
            ss = int((tm - mm) * 60)
            text(c, "TIME", 810, 270, 46, fill=(0.7, 0.9, 1), sw=8, alpha=a)
            text(c, f"{mm:02d}:{ss:02d}", 810, 380, 120, fill=(1, 1, 1), sw=16, alpha=a)
            text(c, "MINUTES", 810, 440, 46, fill=(0.7, 0.9, 1), sw=8, alpha=a)
            if t < t_back - 1.0 and abs(t - t_exit) > 1.0:
                ly = layer_of(s)
                name, _, ic, oc, temp = LAYERS[ly]
                text(c, name, 540, 1360, 76, fill=ic if ly else (0.7, 1, 0.5), sw=12, alpha=a)
                text(c, temp, 540, 1180 + 0, 0, alpha=0)
            if abs(t - t_exit) < 1.0 and t >= t_exit - 0.2:
                text(c, "STOPPED FOR 1 SECOND", 540, 1360, 66, fill=(1, 1, 1), sw=12)
        draw_caption(c, chunks, t, y=1480)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 10)
        c.fill()

    MUSIC = (os.path.join(AUDIO, "music", "Impact Moderato.mp3"), 2.0)

    ev = [("whoosh-medium-medium", T[0], 0.5),
          ("riser-1s-strong", t_jump, 0.6),
          ("impact-heavy-hard", t_jump, 0.8)]
    ev += [("whoosh-fast-hard", tc, 0.55) for tc in cross]
    tk = t_jump + 0.4
    while tk < t_mid - 1.5:
        ev.append(("time-clock", tk, 0.22))
        tk += 3.04
    ev += [("riser-2s-strong", t_mid, 0.6),
           ("boom-hit-strong", t_mid, 0.9),
           ("bass-sub-drop-medium", t_mid, 0.7),
           ("bass-rumble-medium", T[3], 0.5),
           ("reverse-whoosh-medium-strong", t_exit, 0.6),
           ("shimmer-medium-bright", t_exit, 0.7),
           ("tone-ding-high", t_exit, 0.5),
           ("time-stopwatch", t_exit + 0.15, 0.5),
           ("whoosh-medium-medium", t_exit + 1.2, 0.5),
           ("sting-minimal-short", total - 1.9, 0.7)]

    return voice, draw, MUSIC, ev, total


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total = build()
    print("total", round(total, 1))
    if "--dry" in sys.argv:
        sys.exit()
    render_video(draw, total, "hole_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "hole_audio.wav")
    finish("hole_video.mp4", "hole_audio.wav", "whatif_hole_final.mp4")
    print("done")
