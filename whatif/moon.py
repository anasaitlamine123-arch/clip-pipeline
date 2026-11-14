"""What if the Moon was 2 km above your head? (narrated, code-rendered)"""
import sys, math, random
from engine import *

LINES = [
    "What if the Moon was only two kilometers above your head?",
    "Look up. It would fill your entire sky.",
    "It would be taller than any mountain, and bigger than any city.",
    "And that is just the start.",
    "The tides would turn into giant walls of water, flooding every coast on Earth.",
    "But the Moon would never survive that close.",
    "The gravity of Earth would rip it apart into a glowing ring of rock.",
    "Be glad it is so far away. Would you look up tonight?",
]
GAPS = [0.35, 0.25, 0.3, 0.3, 0.35, 0.3, 0.4, 0.3]

rng = random.Random(21)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.6), rng.uniform(0.3, 1)) for _ in range(260)]


def make_moon_tex(size=1400):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    c = cairo.Context(s)
    r = size / 2
    rr = random.Random(4)
    c.arc(r, r, r - 2, 0, 2 * math.pi)
    c.clip()
    g = cairo.RadialGradient(r * 0.8, r * 0.7, r * 0.1, r, r, r)
    g.add_color_stop_rgb(0, 0.88, 0.87, 0.84)
    g.add_color_stop_rgb(1, 0.52, 0.51, 0.5)
    c.set_source(g)
    c.paint()
    for _ in range(11):
        x, y = rr.uniform(0.2, 0.8) * size, rr.uniform(0.2, 0.8) * size
        rad = rr.uniform(0.07, 0.2) * size
        gg = cairo.RadialGradient(x, y, 0, x, y, rad)
        gg.add_color_stop_rgba(0, 0.3, 0.3, 0.32, 0.5)
        gg.add_color_stop_rgba(1, 0.3, 0.3, 0.32, 0)
        c.set_source(gg)
        c.arc(x, y, rad, 0, 2 * math.pi)
        c.fill()
    for _ in range(420):
        x, y = rr.uniform(0, size), rr.uniform(0, size)
        rad = rr.choice([4, 6, 8, 11, 15, 22, 32]) * size / 1400
        c.set_source_rgba(0.25, 0.25, 0.27, 0.22)
        c.arc(x, y, rad, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgba(0.95, 0.95, 0.92, 0.28)
        c.set_line_width(max(1.5, rad * 0.12))
        c.arc(x - rad * 0.08, y - rad * 0.08, rad, 0, 2 * math.pi)
        c.stroke()
    lim = cairo.RadialGradient(r, r, r * 0.55, r, r, r)
    lim.add_color_stop_rgba(0, 0, 0, 0, 0)
    lim.add_color_stop_rgba(1, 0, 0, 0.05, 0.6)
    c.set_source(lim)
    c.paint()
    return s


TEX = make_moon_tex()
TEXR = 700.0

brng = random.Random(8)
BUILD = []
x = -20
while x < W + 20:
    w = brng.randint(70, 150)
    h = brng.randint(140, 420)
    wins = [(i, j, brng.random() < 0.45) for i in range(max(1, w // 26)) for j in range(max(1, h // 34))]
    BUILD.append((x, w, h, wins))
    x += w + brng.randint(0, 14)

RING = []
rr2 = random.Random(12)
for i in range(1100):
    rad = rr2.uniform(330, 520)
    RING.append((rr2.uniform(0, 2 * math.pi), rad, rr2.uniform(1.4, 3.8), rr2.random(), i / 1100))

SHARDS = 14


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def draw_moon(c, cx, cy, r, alpha=1.0):
    c.save()
    c.translate(cx, cy)
    s = r / TEXR
    c.scale(s, s)
    c.set_source_surface(TEX, -TEXR, -TEXR)
    c.paint_with_alpha(alpha)
    c.restore()


def draw_sky(c, t, tint=0.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.02, 0.03, 0.10)
    g.add_color_stop_rgb(0.7, 0.07 + 0.2 * tint, 0.06, 0.20)
    g.add_color_stop_rgb(1, 0.16 + 0.25 * tint, 0.08, 0.26)
    c.set_source(g)
    c.paint()
    for (x, y, r, a) in STARS:
        tw = 0.7 + 0.3 * math.sin(t * 2 + x)
        c.set_source_rgba(1, 1, 1, a * tw)
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()


def draw_city(c, rise, water_y=None, glow=0.0):
    base = 1560
    for (x, w, h, wins) in BUILD:
        top = base + 400 - (h + 400) * rise
        c.set_source_rgb(0.04, 0.04, 0.09)
        c.rectangle(x, top, w, 700)
        c.fill()
        c.set_source_rgba(1, 0.85, 0.45, 0.8)
        for (i, j, on) in wins:
            if on:
                wy = top + 14 + j * 34
                if wy < base + 380:
                    c.rectangle(x + 8 + i * 26, wy, 11, 16)
        c.fill()
    c.set_source_rgb(0.03, 0.03, 0.07)
    c.rectangle(0, base + 330, W, 700)
    c.fill()


def draw_water(c, t, level):
    c.set_source_rgba(0.1, 0.45, 0.85, 0.92)
    c.move_to(0, H)
    for x in range(0, W + 20, 20):
        y = level + 26 * math.sin(x * 0.012 + t * 3) + 14 * math.sin(x * 0.03 - t * 4.5)
        c.line_to(x, y)
    c.line_to(W, H)
    c.close_path()
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.55)
    c.set_line_width(7)
    for x in range(0, W + 20, 20):
        y = level + 26 * math.sin(x * 0.012 + t * 3) + 14 * math.sin(x * 0.03 - t * 4.5)
        (c.move_to if x == 0 else c.line_to)(x, y)
    c.stroke()


def draw_plane(c, t, y=1180):
    px = (t * 120) % 1400 - 150
    c.set_source_rgba(1, 1, 1, 0.9)
    c.arc(px, y, 4, 0, 2 * math.pi)
    c.fill()
    if int(t * 2) % 2 == 0:
        c.set_source_rgba(1, 0.2, 0.2, 1)
        c.arc(px + 8, y + 2, 4, 0, 2 * math.pi)
        c.fill()


crng = random.Random(33)
CRACKS = []
for k in range(9):
    a = crng.uniform(0, 2 * math.pi)
    pts = [(0.0, 0.0)]
    rad = 0.0
    while rad < 1.05:
        rad += crng.uniform(0.07, 0.15)
        a += crng.uniform(-0.28, 0.28)
        pts.append((math.cos(a) * rad, math.sin(a) * rad))
    CRACKS.append(pts)


def draw_cracks(c, cx, cy, r, prog):
    c.save()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for pts in CRACKS:
        n = max(2, int(len(pts) * prog))
        for (wd, col) in ((16, (1, 0.45, 0.1, 0.35)), (6, (1, 0.85, 0.4, 1))):
            c.set_source_rgba(*col)
            c.set_line_width(wd)
            for i, (px, py) in enumerate(pts[:n]):
                (c.move_to if i == 0 else c.line_to)(cx + px * r, cy + py * r)
            c.stroke()
    c.restore()


def draw_shards(c, cx, cy, r, tt):
    for k in range(SHARDS):
        a0 = 2 * math.pi * k / SHARDS
        a1 = 2 * math.pi * (k + 1) / SHARDS
        am = (a0 + a1) / 2
        sp = 700 + 220 * ((k * 7) % 5)
        d = sp * tt * (1 - 0.25 * tt)
        sc = max(0.05, 1 - 0.35 * tt)
        al = max(0.0, 1 - 0.7 * tt)
        c.save()
        c.translate(cx + math.cos(am) * d, cy + math.sin(am) * d)
        c.rotate((k % 3 - 1) * 0.9 * tt)
        c.scale(sc, sc)
        c.move_to(0, 0)
        c.arc(0, 0, r, a0, a1)
        c.close_path()
        c.clip()
        draw_moon(c, 0, 0, r, al)
        c.restore()


def draw_earth_ring(c, t, grow, zoom, ex=540, ey=780):
    c.save()
    c.translate(ex, ey)
    c.scale(zoom, zoom)
    ER = 250
    tilt = -0.22
    ry = 0.22

    def ring_pass(back):
        c.save()
        c.rotate(tilt)
        n = int(len(RING) * grow)
        for (th, rad, sz, cl, idx) in RING[:n]:
            ang = th + t * 0.35 / (rad / 400) ** 1.5
            px, py = math.cos(ang) * rad, math.sin(ang) * rad * ry
            if (py < 0) == back:
                if cl < 0.5:
                    c.set_source_rgba(0.85, 0.7, 0.55, 0.9)
                elif cl < 0.8:
                    c.set_source_rgba(1, 0.6, 0.25, 0.95)
                else:
                    c.set_source_rgba(0.7, 0.7, 0.75, 0.9)
                c.arc(px, py, sz, 0, 2 * math.pi)
                c.fill()
        c.restore()

    ring_pass(True)
    g = cairo.RadialGradient(0, 0, ER * 0.9, 0, 0, ER * 1.5)
    g.add_color_stop_rgba(0, 0.3, 0.6, 1, 0.45)
    g.add_color_stop_rgba(1, 0.3, 0.6, 1, 0)
    c.set_source(g)
    c.arc(0, 0, ER * 1.5, 0, 2 * math.pi)
    c.fill()
    e = cairo.RadialGradient(-ER * 0.35, -ER * 0.35, ER * 0.1, 0, 0, ER)
    e.add_color_stop_rgb(0, 0.3, 0.65, 1)
    e.add_color_stop_rgb(1, 0.03, 0.15, 0.45)
    c.set_source(e)
    c.arc(0, 0, ER, 0, 2 * math.pi)
    c.fill()
    c.save()
    c.arc(0, 0, ER, 0, 2 * math.pi)
    c.clip()
    for (x0, y0, r0) in ((-80, -60, 70), (90, 40, 55), (-30, 110, 45), (30, -130, 38)):
        c.set_source_rgba(0.2, 0.6, 0.3, 0.85)
        c.arc(x0, y0, r0, 0, 2 * math.pi)
        c.fill()
    sh = cairo.RadialGradient(ER * 0.5, ER * 0.5, ER * 0.3, 0, 0, ER * 1.1)
    sh.add_color_stop_rgba(0, 0, 0, 0, 0)
    sh.add_color_stop_rgba(1, 0, 0, 0.1, 0.7)
    c.set_source(sh)
    c.paint()
    c.restore()
    ring_pass(False)
    c.restore()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS)
    chunks = []
    for ww in WORDS:
        chunks += chunk_words(ww)
    # moon motion cues
    t0 = T[0]
    surge0 = T[0] + 1.5           # "two kilometers" starts
    arrive = T[0] + D[0] + 0.1
    t_split = T[6] + 0.1
    t_earth = T[6] + 1.5
    t_loop = total - 1.3

    def draw(c, t, tot):
        # --- phase selection
        sk = draw_sky(c, t)
        shake = 0.0
        if T[3] <= t < T[6]:
            shake = 4 + 14 * ease((t - T[3]) / (T[6] - T[3]))
        if t_split < t < t_split + 0.5:
            shake = 30 * (1 - (t - t_split) / 0.5)
        c.save()
        if shake:
            c.translate(random.uniform(-shake, shake), random.uniform(-shake, shake))

        if t < t_split:
            # moon radius / position
            if t < surge0:
                r, cx, cy = 80 + 6 * math.sin(t), 780, 560
            else:
                k = ease((t - surge0) / (arrive - surge0))
                k2 = k ** 2.2
                r = lerp(80, 1300, k2)
                cx = lerp(780, 540, k)
                cy = lerp(560, 700, k)
            if t > arrive:
                r += 40 * (t - arrive) / 8
            draw_moon(c, cx, cy, r)
            # moon glow
            gl = cairo.RadialGradient(cx, cy, r, cx, cy, r * 1.35)
            gl.add_color_stop_rgba(0, 1, 1, 0.9, 0.25)
            gl.add_color_stop_rgba(1, 1, 1, 0.9, 0)
            c.set_source(gl)
            c.arc(cx, cy, r * 1.35, 0, 2 * math.pi)
            c.fill()
            # city + plane
            rise = ease((t - (arrive - 0.2)) / 1.2)
            if rise > 0:
                draw_city(c, rise)
                if T[1] < t < T[3]:
                    draw_plane(c, t)
            # water
            if t >= T[4]:
                lv = lerp(1900, 1080, ease((t - T[4]) / (D[4] + 0.2)))
                draw_water(c, t, lv)
            # cracks
            if t >= T[5]:
                prog = ease((t - T[5]) / (D[5] + 0.6))
                draw_cracks(c, cx, cy, r * 0.6, prog)
            # "2 KM" label
            if surge0 + 0.8 < t < T[1]:
                k = ease((t - arrive + 0.3) / 0.35)
                c.save()
                c.translate(540, 360)
                c.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k)
                text(c, "2 KM", 0, 0, 230, fill=(1, 0.88, 0.15), sw=26)
                c.restore()
            if T[1] < t < T[3]:
                text(c, "LOOK UP", 540, 380, 130, fill=(1, 1, 1), sw=18,
                     alpha=min(1, (t - T[1]) * 4) * (1 - ease((t - T[2] - 1.5) / 0.4)))
            if T[2] <= t < T[3]:
                text(c, "BIGGER THAN A CITY", 540, 520, 78, fill=(1, 0.88, 0.15), sw=12)
            if T[3] <= t < T[4]:
                text(c, "IT GETS WORSE", 540, 420, 110, fill=(1, 0.5, 0.2), sw=14)
            if T[4] <= t < T[5]:
                text(c, "FLOODED COASTS", 540, 420, 100, fill=(0.5, 0.85, 1), sw=14)
            if T[5] <= t < T[6] + 0.1:
                text(c, "IT'S BREAKING", 540, 420, 110, fill=(1, 0.5, 0.2), sw=14)
        else:
            tt = t - t_split
            if tt < 1.6:
                draw_shards(c, 540, 700, 1000, min(1, tt / 1.3))
            gz = ease((t - t_earth) / 1.2)
            if gz > 0:
                c.save()
                c.set_source_rgba(0, 0, 0, 0)
                draw_earth_ring(c, t, ease((t - t_earth) / 1.8), lerp(0.4, 1.2, gz), 540, 800)
                c.restore()
            if t > t_earth - 0.2:
                text(c, "A RING OF ROCK", 540, 470, 100, fill=(1, 0.75, 0.3), sw=14,
                     alpha=ease((t - t_earth) / 0.4))
        c.restore()
        # white flash on shatter
        if t_split < t < t_split + 0.25:
            c.set_source_rgba(1, 1, 1, 0.9 * (1 - (t - t_split) / 0.25))
            c.paint()
        # loop dissolve: back to the first frame (calm sky, small moon)
        if t > t_loop:
            k = ease((t - t_loop) / 1.2)
            c.save()
            draw_sky(c, t)
            c.restore()
            sky_alpha = k
            # overlay calm sky with small moon, fading in
            c.save()
            c.rectangle(0, 0, W, H)
            c.clip()
            c.push_group()
            draw_sky(c, t)
            draw_moon(c, 780, 560, 80 + 6 * math.sin(0))
            c.pop_group_to_source()
            c.paint_with_alpha(sky_alpha)
            c.restore()
        # ui
        top_chip(c)
        if t < T[1] + 0.3:
            a = 1 - ease((t - T[1]) / 0.3)
            text(c, "THE MOON", 540, 300, 150, alpha=a, sw=20)
            text(c, "2 KM AWAY", 540, 440, 150, fill=(1, 0.88, 0.15), alpha=a, sw=20)
        draw_caption(c, chunks, t)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 10)
        c.fill()

    MUSIC = (os.path.join(AUDIO, "music", "Dark Fog.mp3"), 20.0)

    ev = [
        ("whoosh-medium-medium", T[0], 0.5),
        ("riser-2s-strong", arrive - 0.1, 0.6),
        ("impact-deep-hard", arrive - 0.1, 0.9),
        ("boom-hit-strong", arrive - 0.1, 0.8),
        ("whoosh-fast-hard", T[1], 0.5),
        ("whoosh-medium-hard", T[2], 0.4),
        ("impact-heavy-hard", T[3], 0.7),
        ("bass-rumble-long", T[3] + 0.1, 0.7),
        ("whoosh-slow-hard", T[4] - 0.1, 0.6),
        ("impact-heavy-hard", T[5], 0.6),
        ("riser-4s-strong", t_split - 0.05, 0.55),
        ("cinematic-thunder-big", t_split, 0.9),
        ("boom-drop-strong", t_split, 0.9),
        ("whoosh-slow-hard", t_split + 0.1, 0.5),
        ("shimmer-long-soft", t_earth + 0.2, 0.7),
        ("bass-sub-drop-medium", t_earth, 0.6),
        ("sting-airy-short", total - 2.4, 0.6),
    ]

    return voice, draw, MUSIC, ev, total


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total = build()
    print("total", round(total, 1))
    if "--dry" in sys.argv:
        sys.exit()
    render_video(draw, total, "moon_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "moon_audio.wav")
    finish("moon_video.mp4", "moon_audio.wav", "whatif_moon_final.mp4")
    print("done")
