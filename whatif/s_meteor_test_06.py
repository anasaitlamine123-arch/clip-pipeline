"""TEST Short, style of a fast 'What if' countdown (original concept: a rock hits 10 km away).
Run from jobs/2026-11-14-test-meteor/:
python ../../../whatif/s_meteor_test_06.py [--dry] [--frames 0,3,...]
Distance counter goes 10.0 km -> 0.0 km at impact; text changes every 2-3 s."""
import sys, math, random
from engine import *
import engine

engine.TEMPO = 1.2
VOICE_ = "en-US-AvaMultilingualNeural"
LINES = [
    "What if a rock as wide as a stadium hit 10 kilometers from you?",
    "The sky flashes white in a fraction of a second.",
    "The shockwave arrives seconds later and flattens everything in its path.",
    "Windows shatter, and buildings fall.",
    "Would you run, or look back?",
]
GAPS = [0.2, 0.2, 0.2, 0.2, 0.1]
HI = {"rock", "10", "flashes", "shockwave", "shatter", "fall", "run", "below"}
YEL, WHT, BLU, RED = (1, 0.88, 0.15), (1, 1, 1), (0.6, 0.85, 1), (1, 0.3, 0.3)
GROUND_Y = 1300
rng = random.Random(7)
STARS = [(rng.uniform(0, W), rng.uniform(0, 900), rng.uniform(0.8, 2.4), rng.uniform(0, 6)) for _ in range(120)]
BLDG = [(x, rng.uniform(900, 1300), rng.uniform(90, 200)) for x in range(-40, 1120, 110)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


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
    for ww in WORDS:
        chunks += phrase_chunks(ww)

    t_flash = T[1] + 0.1           # sky goes white
    t_shock = T[2] + 0.1           # shockwave leaves the horizon
    t_end = T[4] + 0.9             # COMMENT BELOW card

    def draw(c, t, tot):
        # camera: slow push-in, then a shake that decays after the shockwave
        s = 1 + 0.04 * t / tot
        shake = 14 * math.exp(-(t - t_shock) * 2.5) * math.sin(t * 60) if t >= t_shock else 0.0
        c.save()
        c.translate(540 + shake, 960)
        c.scale(s, s)
        c.translate(-540, -960)
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.02, 0.02, 0.09)
        g.add_color_stop_rgb(1, 0.10, 0.07, 0.16)
        c.set_source(g)
        c.paint()
        for (x, y, r, ph) in STARS:
            c.set_source_rgba(1, 1, 1, 0.5 + 0.4 * math.sin(t * 2 + ph))
            c.arc(x, y, r, 0, 2 * math.pi)
            c.fill()
        # rock: a bright head with a trail, from top-left to the horizon
        if t < t_flash:
            k = ease((t - T[0]) / (t_flash - T[0]))
            hx, hy = lerp(120, 560, k), lerp(330, GROUND_Y - 60, k)
            for j in range(12):
                f = j / 12
                c.set_source_rgba(1, 0.7, 0.3, 0.5 * (1 - f))
                c.arc(hx - 140 * f * k, hy - 110 * f * k, 26 * (1 - f) + 4, 0, 2 * math.pi)
                c.fill()
        # city silhouette
        c.set_source_rgb(0.03, 0.03, 0.05)
        for (x, y, w) in BLDG:
            c.rectangle(x, y, w, H - y)
            c.fill()
        c.set_source_rgb(0.03, 0.03, 0.05)
        c.rectangle(0, GROUND_Y, W, H - GROUND_Y)
        c.fill()
        if t >= t_shock:  # shockwave ring from the horizon
            r = 1500 * ease((t - t_shock) / 1.6)
            c.set_source_rgba(1, 0.95, 0.85, max(0.0, 0.9 * (1 - (t - t_shock) / 1.6)))
            c.set_line_width(26)
            c.arc(540, GROUND_Y, r, math.pi, 2 * math.pi)
            c.stroke()
        # white flash at impact
        if t_flash <= t < t_flash + 0.6:
            fa = ease((t - t_flash) / 0.08) * (1 - ease((t - t_flash - 0.08) / 0.5))
            c.set_source_rgba(1, 1, 1, fa)
            c.paint()
        c.restore()

        # hook, readable from frame 0, then fades
        if t < T[0] + 0.7:
            a = 1 - ease((t - (T[0] + 0.3)) / 0.4)
            text(c, "WHAT IF A ROCK", 540, 470, 120, alpha=a, sw=18)
            text(c, "HIT 10 KM AWAY?", 540, 610, 130, fill=YEL, alpha=a, sw=22)
        # distance counter, counts down to impact
        if T[0] + 0.5 <= t < t_flash + 0.6:
            dk = 1 - ease((t - T[0] - 0.5) / (t_flash - T[0] - 0.5))
            dist = 10.0 * dk if t < t_flash else 0.0
            a = ease((t - T[0] - 0.5) / 0.2) * (1 - ease((t - t_flash - 0.3) / 0.3))
            # HUD top-left, small label above a big value (format of the reference)
            text(c, "DISTANCE TO IMPACT", 230, 150, 34, fill=BLU, sw=6, alpha=a)
            text(c, f"{dist:.1f} km", 230, 230, 96, fill=YEL if dist > 0 else RED, sw=14, alpha=a)
            text(c, "INCOMING FROM THE SKY", 230, 280, 26, fill=WHT, sw=4, alpha=a)
        if t_flash + 0.3 <= t < t_shock + 0.8:
            big(c, "IMPACT", 540, 500, 170, RED, t, t_flash + 0.3, 1 - ease((t - t_shock) / 0.8))
        if T[2] <= t < T[3] - 0.1:
            big(c, "SHOCKWAVE", 540, 640, 120, WHT, t, T[2], 1 - ease((t - T[3] + 0.4) / 0.3))
        if T[3] <= t < T[4] - 0.1:
            big(c, "BUILDINGS FALL", 540, 640, 110, RED, t, T[3], 1 - ease((t - T[4] + 0.4) / 0.3))
        draw_caption2(c, chunks, t, hi=HI)
        if t >= t_end:
            k = 1 + 0.04 * math.sin(t * 6)
            c.save()
            c.translate(540, 1530)
            c.scale(k, k)
            text(c, "COMMENT BELOW", 0, 0, 100, fill=YEL, sw=14)
            c.restore()

    MUSIC = (os.path.join(HERE_MUSIC, "Frozen Star.mp3"), 2.0)
    ev = [("pop-large-in", 0.1, 0.45), ("whoosh-slow-hard", T[0] + 0.5, 0.5),
          ("impact-heavy-hard", t_flash, 0.7), ("bass-sub-drop-medium", t_shock, 0.8),
          ("pop-large-in", t_end, 0.4)]
    return voice, draw, MUSIC, ev, total


HERE_MUSIC = os.getcwd()
MUSIC_GAIN = "auto"

if __name__ == "__main__":
    voice, draw, MUSIC, ev, total = build()
    print("total", round(total, 1))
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
    render_video(draw, total, "meteor_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "meteor_raw.wav", music_gain=MUSIC_GAIN, duck=0.6)
    finish("meteor_video.mp4", "meteor_raw.wav", "meteor_test_06.mp4")
    print("done")
