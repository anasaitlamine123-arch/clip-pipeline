"""What if all the air on Earth vanished? (narrated, code-rendered). Run from jobs/<job>/short-02/:
python ../../../whatif/s_air_vanish_02_v3.py [--dry] [--frames 0,3,...]
Gauge numbers: 101.3 kPa = standard sea-level pressure (not spoken); 6.3 kPa = water vapour pressure at 37 C."""
import sys, math, random
from engine import *
import engine

engine.TEMPO = 1.2  # brief said 1.08 but gave 29 s vs the 25 s target; the target prevails
VOICE_ = "en-US-AvaMultilingualNeural"
LINES = [
    "What if all the air on Earth vanished?",
    "The sky could turn black, even at noon.",
    "Air is what scatters sunlight into blue. No air, no blue.",
    "Water boils at body temperature once the pressure drops to about 6.3 kilopascals.",
    "With no air at all, that could happen at the surface.",
    "Air is the only thing standing between you and the vacuum.",
    "Which would you miss more, the blue sky or the air? Comment below.",
]
GAPS = [0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.1]
HI = {"black", "blue", "boils", "6.3", "vacuum", "below"}
YEL, WHT, BLU, RED = (1, 0.88, 0.15), (1, 1, 1), (0.6, 0.85, 1), (1, 0.3, 0.3)
SUN, GROUND_Y, R = (800, 880), 1200, 320
rng = random.Random(5)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.6), rng.uniform(0, 6)) for _ in range(170)]
CLOUDS = [(rng.uniform(0, 1500), rng.uniform(700, 1100), rng.uniform(0.8, 1.5), rng.uniform(15, 40)) for _ in range(6)]
DOTS = [(rng.random(), rng.choice((-1, 1)), rng.uniform(0.4, 1.0), rng.random()) for _ in range(80)]
LAND = [(rng.uniform(0, 900), rng.uniform(-200, 200), rng.uniform(70, 150)) for _ in range(5)]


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


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, voice=VOICE_)
    chunks = []
    for i, ww in enumerate(WORDS):
        cs = phrase_chunks(ww)
        if i == 2:  # fix 1: "NO AIR, NO BLUE." as one caption
            cs[-2:] = [cs[-2] + cs[-1]]
        if i == 6:  # fix 3: the yellow card carries "COMMENT BELOW", drop the white caption
            cs = [ch for ch in cs if ch[0][0].lower() != "comment"]
        chunks += cs

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    tb, t_sc, t_no = wt(1, "black") - 0.1, wt(2, "scatters") - 0.1, wt(2, "no")
    t_boil, t_vac = wt(3, "6.3"), wt(5, "vacuum")
    PK = [(wt(3, "pressure"), 101.3), (t_boil + 0.15, 6.3), (wt(4, "all"), 6.3), (wt(4, "surface") + 0.15, 0.0)]

    def pres(t):
        if t < PK[0][0]:
            return 101.3
        for (ta, pa), (tb_, pb) in zip(PK, PK[1:]):
            if t < tb_:
                return lerp(pa, pb, ease((t - ta) / (tb_ - ta)))
        return 0.0

    def beam_pt(u):  # sun -> ground
        return lerp(SUN[0], 330, u), lerp(SUN[1], GROUND_Y, u)

    def draw(c, t, tot):
        dark = ease((t - tb) / 0.5)
        eh = ease((t - (T[5] - 0.2)) / 0.6)  # Earth rises, ground sinks
        c.save()
        s = 1 + 0.05 * t / tot  # slow push-in on the whole world
        c.translate(540, 960)
        c.scale(s, s)
        c.translate(-540, -960)
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, *mix((0.18, 0.48, 0.95), (0.01, 0.01, 0.04), dark))
        g.add_color_stop_rgb(1, *mix((0.62, 0.82, 1.0), (0.02, 0.02, 0.07), dark))
        c.set_source(g)
        c.paint()
        for (x, y, r, ph) in STARS:
            c.set_source_rgba(1, 1, 1, dark * (0.45 + 0.45 * math.sin(t * 2.2 + ph)))
            c.arc(x, y, r, 0, 2 * math.pi)
            c.fill()
        for (x0, y0, sz, sp) in CLOUDS:
            cx = (x0 + t * sp) % 1500 - 200
            c.set_source_rgba(1, 1, 1, 0.8 * (1 - dark))
            for dx, dy, rr in ((0, 0, 70), (70, 15, 55), (-70, 20, 50), (30, -30, 55)):
                c.arc(cx + dx * sz, y0 + dy * sz, rr * sz, 0, 2 * math.pi)
                c.fill()
        sa = 1 - ease(eh * 3)  # sun: soft glow while air scatters, crisp disk once it is gone
        gl = cairo.RadialGradient(*SUN, 40, *SUN, 300)
        gl.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.7 * (1 - dark) * sa)
        gl.add_color_stop_rgba(1, 1, 0.9, 0.5, 0)
        c.set_source(gl)
        c.arc(*SUN, 300, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgba(1, 0.98, 0.85, sa)
        c.arc(*SUN, 85, 0, 2 * math.pi)
        c.fill()
        c.save()  # ground scene (beam, hills, glass) sinks when Earth rises
        c.translate(0, 1300 * eh)
        ba = dark * (1 - ease((t - T[3]) / 0.3))
        if ba > 0:
            x1, y1 = beam_pt(1)
            c.set_source_rgba(1, 0.97, 0.8, 0.22 * ba)
            c.move_to(SUN[0] - 30, SUN[1] + 30)
            c.line_to(SUN[0] + 30, SUN[1] - 10)
            c.line_to(x1 + 60, y1)
            c.line_to(x1 - 60, y1)
            c.fill()
            c.set_source_rgba(1, 0.98, 0.85, 0.95 * ba)
            c.set_line_width(7)
            c.set_dash([70, 40], -t * 260)
            c.move_to(*SUN)
            c.line_to(x1, y1)
            c.stroke()
            c.set_dash([])
        wa = ease((t - t_sc) / 0.2) * (1 - ease((t - t_no + 0.05) / 0.1))
        if wa > 0:  # blue light flying sideways out of the beam: "scatters into blue"
            for (u, sd, sp, ph) in DOTS:
                age = ((t - t_sc) * 1.1 + ph) % 0.9
                bx, by = beam_pt(0.1 + 0.85 * u)
                c.set_source_rgba(0.4, 0.7, 1, wa * (1 - age / 0.9))
                c.arc(bx + sd * age * 380 * sp, by + (age * 120 * sp), 7, 0, 2 * math.pi)
                c.fill()
        land = mix((0.14, 0.34, 0.16), (0.05, 0.07, 0.08), dark)
        c.set_source_rgb(*mix(land, (0, 0, 0), 0.25))
        c.move_to(0, GROUND_Y - 20)
        c.curve_to(250, GROUND_Y - 110, 520, GROUND_Y + 10, 1080, GROUND_Y - 70)
        c.line_to(1080, H + 600)
        c.line_to(0, H + 600)
        c.fill()
        c.set_source_rgb(*land)
        c.rectangle(0, GROUND_Y, W, 900)
        c.fill()
        c.set_source_rgb(*mix((0.25, 0.25, 0.28), (0.04, 0.04, 0.05), dark))  # road toward the viewer
        c.move_to(500, GROUND_Y)
        c.line_to(580, GROUND_Y)
        c.line_to(1000, H + 100)
        c.line_to(80, H + 100)
        c.fill()
        c.set_source_rgba(1, 1, 1, 0.8)
        for i in range(8):
            k = ((i + t * 1.2) % 8) / 8
            y0, y1 = GROUND_Y + (H - GROUND_Y) * k * k, GROUND_Y + (H - GROUND_Y) * min(1, k + 0.06) ** 2
            c.move_to(540 - 2 - 12 * k, y0)
            c.line_to(540 + 2 + 12 * k, y0)
            c.line_to(540 + 2 + 12 * min(1, k + 0.06), y1)
            c.line_to(540 - 2 - 12 * min(1, k + 0.06), y1)
            c.fill()
        c.set_source_rgb(*mix(land, (0, 0, 0), 0.45))
        for tx in (70, 190, 900, 1010):  # trees on the horizon
            c.rectangle(tx - 6, GROUND_Y - 95, 12, 100)
            c.arc(tx, GROUND_Y - 120, 52, 0, 2 * math.pi)
            c.fill()
        ga = ease((t - T[3]) / 0.2)
        if ga > 0:  # glass of water, boils as pressure drops
            c.set_source_rgba(0.35, 0.65, 1, 0.8 * ga)
            c.rectangle(405, 900, 270, GROUND_Y - 905)
            c.fill()
            bk = max(0.0, min(1.0, (101.3 - pres(t)) / 95)) ** 2
            for i in range(int(70 * bk)):
                bx = 420 + (i * 53) % 240
                by = GROUND_Y - 10 - (t * (180 + (i % 5) * 70) + i * 41) % 290
                c.set_source_rgba(1, 1, 1, 0.8 * ga)
                c.set_line_width(4)
                c.arc(bx, by, 5 + 9 * ((i * 7) % 5) / 4, 0, 2 * math.pi)
                c.stroke()
                c.set_source_rgba(1, 1, 1, 0.12 * bk * ga * (1 - eh))
                c.arc(540 + 130 * math.sin(i * 1.7 + t), 880 - (t * 120 + i * 37) % 210, 30, 0, 2 * math.pi)
                c.fill()
            c.set_source_rgba(1, 1, 1, 0.9 * ga)
            c.set_line_width(9)
            c.move_to(400, 800)
            c.line_to(400, GROUND_Y)
            c.line_to(680, GROUND_Y)
            c.line_to(680, 800)
            c.stroke()
        c.restore()
        if eh > 0:  # Earth with its thin blue air shell
            ey = 960 + 1000 * (1 - eh)
            gl = cairo.RadialGradient(540 - 110, ey - 110, 30, 540, ey, R)
            gl.add_color_stop_rgb(0, 0.35, 0.65, 0.95)
            gl.add_color_stop_rgb(1, 0.05, 0.2, 0.5)
            c.save()  # fix 2: slow zoom on the globe (with faster land drift) so it never sits still
            zk = 1 + 0.09 * max(0.0, t - T[5]) / (T[6] - T[5])
            c.translate(540, ey)
            c.scale(zk, zk)
            c.translate(-540, -ey)
            c.save()
            c.arc(540, ey, R, 0, 2 * math.pi)
            c.clip_preserve()
            c.set_source(gl)
            c.fill()
            c.set_source_rgba(0.2, 0.6, 0.3, 0.9)
            for (bx, by, bs) in LAND:
                c.save()
                c.translate((bx + t * 45) % 900 - 100, ey + by)
                c.scale(1.6, 0.8)
                c.arc(0, 0, bs, 0, 2 * math.pi)
                c.fill()
                c.restore()
            c.restore()
            ring = 1.0
            if t_vac <= t < T[6]:
                ring = max(0.0, 1 - (t - t_vac) / 0.12)
            elif t >= T[6]:
                ring = ease((t - T[6]) / 0.3)
            ring *= 0.8 + 0.2 * math.sin(t * 4)
            c.set_source_rgba(0.4, 0.75, 1, 0.3 * ring)
            c.set_line_width(44)
            c.arc(540, ey, R + 8, 0, 2 * math.pi)
            c.stroke()
            c.set_source_rgba(0.55, 0.85, 1, ring)
            c.set_line_width(14)
            c.arc(540, ey, R + 8, 0, 2 * math.pi)
            c.stroke()
            if t < T[6]:  # you, standing on top
                c.set_source_rgba(*YEL, eh)
                c.set_line_width(7)
                c.arc(540, ey - R - 58, 15, 0, 2 * math.pi)
                c.fill()
                c.move_to(540, ey - R - 42)
                c.line_to(540, ey - R - 8)
                c.move_to(522, ey - R - 32)
                c.line_to(558, ey - R - 32)
                c.move_to(540, ey - R - 8)
                c.line_to(526, ey - R + 2)
                c.move_to(540, ey - R - 8)
                c.line_to(554, ey - R + 2)
                c.stroke()
            c.restore()
        c.restore()
        top_chip(c)
        if t < T[1] - 0.05:  # hook, readable from frame 0
            a = 1 - ease((t - (T[1] - 0.35)) / 0.3)
            k = 1 + 0.15 * max(0.0, 1 - t / 0.2)
            c.save()
            c.translate(540, 480)
            c.scale(k, k)
            text(c, "WHAT IF ALL", 0, -140, 130, alpha=a, sw=19)
            text(c, "THE AIR", 0, 10, 160, alpha=a, sw=22)
            text(c, "VANISHED?", 0, 170, 150, fill=YEL, alpha=a, sw=24)
            c.restore()
        if tb <= t < T[2] - 0.1:  # the one big moment: noon, black sky
            a = ease((t - tb - 0.3) / 0.2) * (1 - ease((t - (T[2] - 0.35)) / 0.25))
            big(c, "12:00 NOON", 540, 400, 90, WHT, t, tb + 0.3, a)
            big(c, "BLACK SKY", 540, 540, 130, YEL, t, tb + 0.3, a)
        if t_no - 0.02 <= t < T[3] - 0.1:
            a = 1 - ease((t - (T[3] - 0.35)) / 0.25)
            big(c, "NO AIR", 540, 430, 150, WHT, t, t_no, a)
            big(c, "NO BLUE", 540, 600, 150, BLU, t, t_no + 0.45, a * ease((t - t_no - 0.45) / 0.05))
        if T[3] <= t < T[5] - 0.2:
            a = ease((t - T[3]) / 0.2) * (1 - ease((t - (T[5] - 0.5)) / 0.3))
            p = pres(t) if t >= PK[1][0] else 101.3  # no mid-descent value; 6.3 shows when the voice says it
            text(c, "AIR PRESSURE", 540, 330, 60, fill=BLU, sw=9, alpha=a)
            text(c, f"{p:.1f} kPa", 540, 500, 170, fill=YEL if p > 6.31 else RED, sw=24, alpha=a)
            if t_boil <= t < T[4]:
                big(c, "WATER BOILS AT 37°C", 540, 640, 66, WHT, t, t_boil, a)
            elif t >= wt(4, "surface"):
                big(c, "IT COULD HAPPEN HERE", 540, 640, 66, RED, t, wt(4, "surface"), a)
        if eh > 0.9 and T[5] + 0.3 <= t < t_vac - 0.1:
            big(c, "A THIN LAYER OF AIR", 540, 470, 66, BLU, t, T[5] + 0.3, ease((t - T[5] - 0.3) / 0.2))
        if t_vac <= t < T[6]:
            big(c, "VACUUM", 540, 470, 150, YEL, t, t_vac)
        if t >= T[6]:
            big(c, "BLUE SKY", 540, 380, 140, BLU, t, T[6])
            big(c, "OR AIR?", 540, 540, 150, WHT, t, T[6] + 0.8, ease((t - T[6] - 0.8) / 0.05))
        draw_caption2(c, chunks, t, hi=HI)
        if t >= T[6] + 0.9:
            k = 1 + 0.04 * math.sin(t * 6)
            c.save()
            c.translate(540, 1530)
            c.scale(k, k)
            text(c, "COMMENT BELOW", 0, 0, 100, fill=YEL, sw=14)
            c.restore()

    MUSIC = (os.path.join(HERE_MUSIC, "Frozen Star.mp3"), 2.0)
    ev = [("pop-large-in", 0.1, 0.45), ("shimmer-long-soft", tb, 0.55),
          ("whoosh-medium-medium", t_no - 0.1, 0.4), ("pop-large-in", t_no, 0.4),
          ("pop-large-in", T[3], 0.35), ("bass-sub-drop-medium", t_boil + 0.1, 0.8),
          ("whoosh-slow-hard", T[5] - 0.2, 0.4), ("impact-heavy-hard", t_vac, 0.6),
          ("pop-large-in", T[6] + 0.9, 0.4)]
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
    render_video(draw, total, "air_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "air_raw.wav", music_gain=MUSIC_GAIN, duck=0.6)
    finish("air_video.mp4", "air_raw.wav", "air_v3.mp4")
    print("done")
