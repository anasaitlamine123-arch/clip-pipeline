"""What if you held a teaspoon of a neutron star? (narrated, code-rendered mass scale)"""
import sys, math
from engine import *
import engine

engine.TEMPO = float(os.environ.get("TEMPO", "1.18"))
VOICE_ID = "en-US-GuyNeural"
LINES = [
    "One teaspoon of a neutron star would weigh at least tens of millions of tons.",
    "Some estimates say far more.",
    "A neutron star can pack more mass than our Sun into a ball about 20 kilometers wide.",
    "That's the size of a city.",
    "Matter this dense can't exist in a spoon on Earth.",
    "It would not sit there. It could fall straight through the planet.",
]
GAPS = [0.2, 0.2, 0.2, 0.2, 0.2, 0.3]
HI = {"millions", "sun", "city", "planet"}
YEL, CYAN, RED = (1, 0.88, 0.15), (0.55, 0.85, 1), (1, 0.3, 0.3)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


rng = random.Random(5)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.2), rng.uniform(0.3, 1)) for _ in range(160)]
BUILD = []
x = 0
while x < W + 60:  # city skyline: (x, width, height)
    w = rng.randint(50, 110)
    BUILD.append((x, w, rng.randint(90, 330)))
    x += w + rng.randint(0, 10)


def spoon(c, x, y, s=1.0, alpha=1.0):
    """Teaspoon: bowl centred on (x, y), handle running down-left."""
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(-38))
    c.scale(s, s)
    g = cairo.LinearGradient(0, -70, 0, 70)
    g.add_color_stop_rgba(0, 0.85, 0.88, 0.95, alpha)
    g.add_color_stop_rgba(1, 0.4, 0.43, 0.55, alpha)
    c.set_source(g)
    c.move_to(-20, -16)  # handle
    c.line_to(-520, -22)
    c.curve_to(-540, -22, -540, 22, -520, 22)
    c.line_to(-20, 16)
    c.close_path()
    c.fill()
    c.save()
    c.scale(1, 0.62)
    c.arc(0, 0, 135, 0, 2 * math.pi)
    c.restore()
    c.fill()
    c.set_source_rgba(0.12, 0.13, 0.2, alpha)  # hollow of the bowl
    c.save()
    c.scale(1, 0.55)
    c.arc(0, -8, 112, 0, 2 * math.pi)
    c.restore()
    c.fill()
    c.restore()


def ns(c, x, y, r, t, a=1.0):
    glow_circle(c, x, y, r * (1 + 0.04 * math.sin(t * 9)), (0.55, 0.8, 1), a, glow=3.2)


def build():
    engine.VOICE = VOICE_ID
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, start=0.3, voice=VOICE_ID)
    chunks = []
    for ww in WORDS:
        chunks += phrase_chunks(ww)

    def wt(i, key):
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    t_mil = wt(0, "millions")
    SC = [T[2] - 0.05, T[3] - 0.05, T[4] - 0.05, T[5] - 0.05]  # scale changes: sun, city, spoon again, fall
    t_end = total - 1.9

    def draw(c, t, tot):
        bg_gradient(c, (0.02, 0.02, 0.08), (0.06, 0.03, 0.14))
        for (sx, sy, sr, sa) in STARS:
            c.set_source_rgba(1, 1, 1, sa * (0.6 + 0.4 * math.sin(t * 2 + sx)))
            c.arc(sx, sy, sr, 0, 2 * math.pi)
            c.fill()
        top_chip(c)
        # banner
        c.set_source_rgba(1, 1, 1, 0.95)
        rounded_rect(c, 40, 190, 1000, 100, 22)
        c.fill()
        text(c, "WHAT IF YOU HELD A NEUTRON STAR?", 540, 262, 62, fill=(0.08, 0.05, 0.15), sw=0)

        if t < SC[0]:  # --- spoon + counter
            k = ease((t - 0.0) / 0.5)
            spoon(c, 600, 930, 1.0, k)
            bob = 6 * math.sin(t * 3)
            ns(c, 600 - 6, 905 + bob, 44 * k, t)
            frac = ease((t - T[0]) / max(0.1, t_mil - T[0] + 0.1))
            val = int(10 ** (7 * frac)) if t >= T[0] else 0
            label = "AT LEAST" if t < T[1] else "FAR MORE?"
            text(c, label, 540, 400, 54, fill=CYAN, sw=8)
            hot = t >= t_mil
            pulse = 1 + 0.12 * max(0, 1 - (t - t_mil) / 0.3) if hot else 1
            c.save()
            c.translate(540, 560)
            c.scale(pulse, pulse)
            text(c, f"{val:,}" if t < T[1] else "10,000,000+", 0, 0, 150, fill=YEL if hot else (1, 1, 1), sw=18)
            c.restore()
            text(c, "TONS", 540, 640, 64, fill=(1, 1, 1), sw=10)
        elif t < SC[1]:  # --- vs the Sun
            k = ease((t - SC[0]) / 0.5)
            r = lerp(60, 330, k)
            glow_circle(c, 420, 760, r, (1, 0.8, 0.25), 1.0, glow=1.8)
            text(c, "OUR SUN", 420, 760 + 14, 64, fill=(0.2, 0.1, 0), sw=0, alpha=k)
            k2 = ease((t - SC[0] - 0.7) / 0.5)
            ns(c, 850, 990, 20 * k2 + 0.1, t, k2)
            text(c, "20 KM", 850, 1075, 60, fill=CYAN, sw=9, alpha=k2)
            text(c, "NOT TO SCALE", 850, 1130, 36, fill=(0.7, 0.75, 0.9), sw=5, alpha=k2)
            text(c, "MORE MASS", 540, 1230, 84, fill=YEL, sw=12, alpha=ease((t - SC[0] - 1.6) / 0.4))
        elif t < SC[2]:  # --- city skyline
            k = ease((t - SC[1]) / 0.6)
            for (bx, bw, bh) in BUILD:
                c.set_source_rgba(0.16, 0.18, 0.3, 1)
                c.rectangle(bx, 1000 - bh * k, bw, bh * k)
                c.fill()
                c.set_source_rgba(1, 0.85, 0.4, 0.7 * k)
                for wy in range(int(1000 - bh * k) + 14, 990, 34):
                    for wx in (bx + 14, bx + bw - 26):
                        c.rectangle(wx, wy, 8, 12)
                c.fill()
            ns(c, 540, 800, lerp(18, 190, ease((t - SC[1] - 0.2) / 0.7)), t)
            ks = ease((t - SC[1] - 0.9) / 0.4)
            c.set_source_rgba(1, 1, 1, ks)
            c.set_line_width(5)
            c.move_to(80, 1070)
            c.line_to(1000, 1070)
            c.stroke()
            text(c, "20 KM = A CITY", 540, 1150, 80, fill=YEL, sw=12, alpha=ks)
        elif t < SC[3]:  # --- not in a spoon
            k = ease((t - SC[2]) / 0.4)
            spoon(c, 600, 930, 1.0)
            ns(c, 594, 905, 44, t)
            c.set_source_rgba(1, 0.2, 0.2, k)
            c.set_line_width(26)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(300, 600)
            c.line_to(800, 1100)
            c.move_to(800, 600)
            c.line_to(300, 1100)
            c.stroke()
            text(c, "NOT IN A SPOON", 540, 460, 84, fill=RED, sw=12, alpha=k)
        else:  # --- falls through the planet
            e = 380
            cy = 1000
            g = cairo.RadialGradient(480, cy - 120, 20, 540, cy, e)
            g.add_color_stop_rgb(0, 0.3, 0.6, 0.95)
            g.add_color_stop_rgb(1, 0.05, 0.2, 0.45)
            c.set_source(g)
            c.arc(540, cy, e, 0, 2 * math.pi)
            c.fill()
            text(c, "EARTH", 540, cy + 10, 70, fill=(1, 1, 1), sw=10, alpha=0.5)
            f = ease((t - SC[3] - 0.3) / (t_end - SC[3] - 0.3))
            yy = lerp(cy - e - 160, cy + e - 40, f)
            ns(c, 540, yy, 30, t)
            trail = max(0, (yy - (cy - e - 160)) * 0.5)
            g2 = cairo.LinearGradient(0, yy - trail, 0, yy)
            g2.add_color_stop_rgba(0, 0.55, 0.8, 1, 0)
            g2.add_color_stop_rgba(1, 0.55, 0.8, 1, 0.6)
            c.set_source(g2)
            c.rectangle(520, yy - trail, 40, trail)
            c.fill()
        draw_caption2(c, chunks, t, hi=HI)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 10)
        c.fill()

    MUSIC = ("Frozen Star.mp3", 2.0)
    ev = [("whoosh-fast-hard", t, 0.6) for t in SC] + [
        ("impact-deep-hard", t_mil, 0.8),
        ("shimmer-long-soft", total - 1.6, 0.5)]
    return voice, draw, MUSIC, ev, total, WORDS


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total, WORDS = build()
    nw = sum(len(w) for w in WORDS)
    dv = (len(voice) / SR) - 0.3 - 0.6
    print("total", round(total, 2), "words", nw, "wpm(total)", round(nw / total * 60), "voice span", round(dv, 2),
          "wpm(voice span)", round(nw / dv * 60))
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
    GAIN = float(os.environ.get("MGAIN", "2.5"))
    render_video(draw, total, "n_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "n_raw.wav", music_gain=GAIN, duck=0.6)
    finish("n_video.mp4", "n_raw.wav", "neutron_final.mp4")
    print("done")
