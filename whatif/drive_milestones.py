"""What if you drove to the Moon? v2 improved (35-40 s). Fictional model, stated on screen:
imaginary road, 100 km/h, no stops, trip rounded to 384,400 km => ~160 days.
Every counter comes from one function, km_at(t). Heights: airliners ~11 km, Karman line 100 km,
ISS ~400 km, GPS ~20,200 km (altitudes; the trip length is the Earth-Moon centre distance, rounded).
Run:  python drive_milestones.py [--dry] [--frames 0.2,5.0,...]"""
import sys, math, random, subprocess
from engine import *
import engine
from drive import EARTH, MOON, A, B, ANG, KM, ease, lerp, make_static, panel, draw_car

engine.TEMPO = 1.0  # natural pace
SPEED = 100.0  # km/h, fictional constant speed
LINES = [
    "On an imaginary road, how long would it take to drive to the Moon?",
    "At a hundred kilometers an hour, you'd pass airliners in about seven minutes.",
    "Space: one hour.",
    "The space station's height: four hours.",
    "Sounds quick?",
    "Eight days later, you've only reached GPS satellites.",
    "About five percent of the trip.",
    "Finally, after roughly a hundred and sixty days without stopping, you reach the Moon.",
    "And now...",
    "you have to drive back.",
]
GAPS = [0.35, 0.25, 0.3, 0.45, 0.7, 0.2, 0.5, 1.6, 0.6, 0.1]
HI = {"seven", "space", "one", "four", "quick", "eight", "gps", "five", "sixty", "moon", "back"}
LK = math.log10(KM + 1)
YEL, WHT, BLU = (1, 0.88, 0.15), (1, 1, 1), (0.7, 0.9, 1)


def lp(km):  # illustrative road position for the zoomed-in stages (log scale)
    return math.log10(km + 1) / LK


def hours(km):
    return km / SPEED


def clock_label(km):  # discreet counter text, derived from km only
    h = hours(km)
    if h < 1:
        return f"{int(round(h * 60))} MIN"
    if h < 48:
        return f"{int(round(h))} HR"
    return f"DAY {int(round(h / 24))}"


def draw_icon(c, kind, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.set_source_rgb(0.92, 0.95, 1)
    if kind == "plane":
        c.scale(-1, 1)  # nose to the left: it flies right to left
        c.move_to(-70, 0)
        c.curve_to(-70, -11, 55, -11, 80, 0)
        c.curve_to(55, 11, -70, 11, -70, 0)
        c.fill()
        for sgn in (-1, 1):
            c.move_to(-10, 0)
            c.line_to(-45, sgn * 52)
            c.line_to(-22, sgn * 52)
            c.line_to(25, 0)
            c.fill()
        c.move_to(-62, 0)
        c.line_to(-80, -24)
        c.line_to(-68, -24)
        c.line_to(-45, 0)
        c.fill()
    else:  # station / satellite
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


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS, start=0.6)
    total += 1.0  # longer return ride, so the ending can loop into the start
    chunks = []
    for ww in WORDS:
        chunks += phrase_chunks(ww)

    def wt(i, key):  # start time of a word in line i
        for w, t0, _ in WORDS[i]:
            if w.lower().strip(".,?!:;'\"") == key:
                return t0
        return T[i]

    tm1, tm2, tm3 = T[1] + 0.85 * D[1], T[2] + 0.8 * D[2], T[3] + 0.85 * D[3]
    tm5 = T[5] + 0.9 * D[5]
    arr = T[7] + D[7] - 0.1
    t_flip = T[8] + D[8] + 0.02
    t_ret1 = total - 0.45
    KF = [(0.0, 0.2), (T[1], 0.6), (tm1, 11.0), (tm2, 100.0), (tm3, 400.0), (T[4] + D[4], 2500.0),
          (tm5, 20200.0), (T[7], 20400.0), (arr, float(KM))]

    def km_at(t):  # the single source for every counter and the car position
        if t >= arr:
            if t < T[9]:
                return float(KM)
            return lerp(KM, 0.2, ease((t - T[9]) / (t_ret1 - T[9])))
        for (ta, ka), (tb, kb) in zip(KF, KF[1:]):
            if t < tb:
                return lerp(ka, kb, (t - ta) / (tb - ta))
        return float(KM)

    def pos(t):  # 0..1 along the road: log scale while zoomed in, true linear after the scale change
        km = km_at(t)
        k = ease((t - T[4]) / 0.6)
        return lerp(lp(km), km / KM, k)

    static = make_static()
    srng = random.Random(21)
    TWINK = [(srng.uniform(0, W), srng.uniform(0, H), srng.uniform(1.2, 2.6), srng.uniform(0, 6)) for _ in range(70)]
    SPARK = [(srng.uniform(0, 2 * math.pi), srng.uniform(150, 420), srng.choice([YEL, WHT, (0.5, 1, 0.5)])) for _ in range(40)]
    STREAK = [(srng.uniform(0, W), srng.uniform(0, H), srng.uniform(40, 130)) for _ in range(46)]
    hist = []
    HOOK = (520, 900)
    CAMK = [(0.0, 1.1, HOOK), (T[1] - 0.2, 1.1, HOOK), (T[1] + 0.7, 2.0, "car"), (T[2], 2.0, "car"),
            (tm2 + 0.5, 1.35, "car"), (T[3], 1.45, "car"), (tm3 + 0.3, 1.7, "car"), (T[4], 1.7, "car"),
            (T[4] + 0.6, 1.0, (540, 900)), (T[7], 1.0, (540, 900)), (arr - 1.0, 1.15, (540, 900)),
            (arr - 0.1, 2.0, "car"), (arr + 1.0, 1.25, (600, 880)), (T[8] + D[8], 1.25, (600, 880)),
            (T[9], 1.7, "car"), (T[9] + 1.2, 1.4, "car"), (total - 0.7, 1.1, HOOK), (total + 1, 1.1, HOOK)]

    def cam(t, car):
        for (ta, za, pa), (tb, zb, pb) in zip(CAMK, CAMK[1:]):
            if t < tb:
                k = ease((t - ta) / (tb - ta))
                a = car if pa == "car" else pa
                b = car if pb == "car" else pb
                z = lerp(za, zb, k)
                tx, ty = lerp(a[0], b[0], k), lerp(a[1], b[1], k)
                hx, hy = W / 2 / z, H / 2 / z
                return z, min(max(tx, hx), W - hx), min(max(ty, hy), H - hy)
        return 1.1, HOOK[0], HOOK[1]

    def shake(t):
        s = 0.0
        if t < 0.5:
            s = 6 * (1 - t / 0.5)
        if 0 <= t - arr < 0.3:
            s = max(s, 9 * (1 - (t - arr) / 0.3))
        if 0 <= t - t_flip < 0.25:
            s = max(s, 4 * (1 - (t - t_flip) / 0.25))
        return s

    def big(c, t, t0, t1, top, top_size, main, main_size, y, top_col=WHT, main_col=YEL):
        if not (t0 <= t < t1):
            return
        a = ease((t - t0) / 0.1) * (1 - ease((t - (t1 - 0.25)) / 0.25))
        pop = 1 + 0.2 * max(0.0, 1 - (t - t0) / 0.18)
        c.save()
        c.translate(520, y)
        c.scale(pop, pop)
        if top:
            text(c, top, 0, -main_size * 0.95, top_size, fill=top_col, sw=top_size * 0.16, alpha=a)
        text(c, main, 0, 0, main_size, fill=main_col, sw=main_size * 0.14, alpha=a)
        c.restore()

    def draw(c, t, tot):
        km = km_at(t)
        pp = pos(t)
        x, y = lerp(A[0], B[0], pp), lerp(A[1], B[1], pp)
        z, camx, camy = cam(t, (x, y))
        sh = shake(t)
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
        if t < T[1] + 0.5:
            text(c, "EARTH", EARTH[0] + 40, 940, 44, fill=BLU, sw=7, alpha=1 - ease((t - T[1]) / 0.5))
        ma = ease((t - arr + 0.5) / 0.5) * (1 - ease((t - T[9]) / 0.4))
        if ma > 0:
            text(c, "MOON", MOON[0], 835, 44, fill=(0.9, 0.9, 1), sw=7, alpha=ma)
        for (r_, g_, b_, a_, w_) in [(0.3, 0.8, 1, 0.12, 74), (0.06, 0.06, 0.14, 0.6, 46)]:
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
        if T[5] <= t < T[7]:  # GPS satellite parked next to the car
            draw_icon(c, "iss", x - 50, y - 95, 0.5)
        hist.append((x, y))
        for i, (hx, hy) in enumerate(hist[-16:]):
            c.set_source_rgba(1, 0.6, 0.2, (i + 1) / 16 * 0.35)
            c.arc(hx, hy, 4 + 6 * i / 16, 0, 2 * math.pi)
            c.fill()
        sx_ = 1.0  # U-turn: the car flips to face Earth, and flips back at the very end for the loop
        if t >= t_flip:
            sx_ = math.cos(math.pi * ease((t - t_flip) / 0.5))
            if t >= t_ret1:
                sx_ = -math.cos(math.pi * ease((t - t_ret1) / 0.35))
        c.save()
        c.translate(x, y)
        c.rotate(ANG)
        c.scale(sx_, 1)
        c.rotate(-ANG)
        draw_car(c, 0, 0, t)
        c.restore()
        if arr < t < arr + 1.6:  # arrival sparks
            ta = t - arr
            for (ang, sp, col) in SPARK:
                d = sp * (1 - math.exp(-ta * 2.5))
                c.set_source_rgba(*col, max(0.0, 1 - ta / 1.4))
                c.arc(MOON[0] + d * math.cos(ang), MOON[1] + d * math.sin(ang), 5, 0, 2 * math.pi)
                c.fill()
        c.restore()
        # ---- screen-space scenes ----
        a_sky = ease((t - T[1]) / 0.3) * 0.5 * (1 - ease((t - T[2]) / (tm2 + 0.4 - T[2]))) if t >= T[1] else 0.0
        if a_sky > 0:  # lower atmosphere, fading to black
            g = cairo.LinearGradient(0, 0, 0, H)
            g.add_color_stop_rgba(0, 0.10, 0.25, 0.65, a_sky)
            g.add_color_stop_rgba(1, 0.45, 0.70, 1.0, a_sky * 0.9)
            c.set_source(g)
            c.paint()
        tp = wt(1, "airliners") + 0.15  # airliner passes the car
        if abs(t - tp) < 0.8:
            k = (t - (tp - 0.8)) / 1.6
            px = lerp(1300, -300, k)
            c.set_source_rgba(1, 1, 1, 0.35)
            c.set_line_width(10)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(px + 90, 790)
            c.line_to(px + 700, 790)
            c.stroke()
            draw_icon(c, "plane", px, 790, 1.7)
        kt = wt(2, "space") - 0.05  # Karman line sweeps past
        if 0 <= (t - kt) / 1.3 <= 1:
            k = (t - kt) / 1.3
            yy = lerp(560, 1450, ease(k))
            al = math.sin(math.pi * min(1, k * 1.05))
            c.set_source_rgba(1, 1, 1, 0.8 * al)
            c.set_line_width(5)
            c.set_dash([30, 18], -t * 80)
            c.move_to(0, yy)
            c.line_to(W, yy)
            c.stroke()
            c.set_dash([])
            text(c, "100 KM: EDGE OF SPACE", 330, yy - 18, 34, fill=BLU, sw=6, alpha=al)
        if T[3] - 0.1 <= t < T[4]:  # space station passes in front
            k = (t - (T[3] - 0.1)) / (D[3] + 0.4)
            draw_icon(c, "iss", lerp(-260, 1340, k), 660, 2.2)
        if t >= T[4] and t < T[4] + 0.6:  # scale change: brief streak while the world shrinks
            k = math.sin(math.pi * (t - T[4]) / 0.6)
            c.set_source_rgba(1, 1, 1, 0.10 * k)
            c.paint()
        if T[1] <= t < T[7] + 0.3:  # speed streaks, lighter while zoomed far out
            fade = 0.12 if T[4] < t < T[7] - 1 else 0.25
            ddx, ddy = -math.cos(ANG), -math.sin(ANG)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_width(3)
            for (qx, qy, ln) in STREAK:
                px, py = (qx + ddx * t * 900) % W, (qy + ddy * t * 900) % H
                c.set_source_rgba(1, 1, 1, fade * (1 if t < T[7] else max(0.0, 1 - (t - T[7]) / 0.3)))
                c.move_to(px, py)
                c.line_to(px - ddx * ln, py - ddy * ln)
                c.stroke()
        if 0 <= t - arr < 0.15:  # soft flash on arrival (kept faint so the image stays visible)
            c.set_source_rgba(1, 1, 1, 0.12 * (1 - (t - arr) / 0.15))
            c.paint()
        top_chip(c)
        # discreet counter + thin true-progress bar
        show = T[1] - 0.4 <= t < T[7] or arr + 0.05 <= t < T[8] + 0.3
        if show:
            a = ease((t - (T[1] - 0.4)) / 0.3) * (1 - ease((t - T[8] - 0.1) / 0.2)) if t < T[7] else (1 - ease((t - T[8] - 0.1) / 0.2))
            c.push_group()
            panel(c, 355, 185, 330, 62, 30)
            c.set_source_rgba(0.05, 0.08, 0.2, 0.55)
            c.fill()
            c.pop_group_to_source()
            c.paint_with_alpha(a)
            text(c, clock_label(km), 520, 232, 42, fill=WHT, sw=7, alpha=a)
            if not (wt(6, "five") <= t < T[7]):
                c.set_source_rgba(1, 1, 1, 0.2 * a)
                c.rectangle(375, 262, 290, 7)
                c.fill()
                c.set_source_rgba(*YEL, a)
                c.rectangle(375, 262, 290 * km / KM, 7)
                c.fill()
            if t < T[7]:
                text(c, "ILLUSTRATION, NOT TO SCALE", 520, 304, 28, fill=BLU, sw=4, alpha=0.7 * a)
        if t < T[1] + 0.4:  # hook
            if t < 1.5:
                a = ease(t / 0.1) * (1 - ease((t - 1.2) / 0.3))
                s = 1.2 - 0.2 * ease(t / 0.25)
                c.save()
                c.translate(520, 350)
                c.scale(s, s)
                text(c, "DRIVE TO", 0, -60, 108, alpha=a, sw=17)
                text(c, "THE MOON?", 0, 70, 138, fill=YEL, alpha=a, sw=19)
                c.restore()
            a = ease((t - 1.5) / 0.25) * (1 - ease((t - T[1] + 0.1) / 0.4))
            if a > 0:
                text(c, "IMAGINARY ROAD  -  100 KM/H  -  NO STOPS", 520, 470, 44, fill=BLU, sw=8, alpha=a)
        # one main number per stage, popped when the voice says it
        big(c, t, wt(1, "seven") - 0.05, T[2] - 0.05, "AIRLINERS", 62, "7 MIN", 150, 760)
        big(c, t, wt(2, "space") - 0.02, T[3] - 0.05, "SPACE", 62, "1 HOUR", 140, 760)
        big(c, t, wt(3, "four") - 0.05, T[4] - 0.05, "SPACE STATION", 62, "4 HOURS", 140, 960)
        big(c, t, wt(5, "eight") - 0.05, T[6] - 0.05, "GPS SATELLITES", 62, "8 DAYS", 140, 760)
        t5 = wt(6, "five") - 0.05
        if t5 <= t < T[7]:  # 5 percent of a true-to-scale bar
            a = ease((t - t5) / 0.12) * (1 - ease((t - (T[7] - 0.25)) / 0.25))
            fill_k = ease((t - t5) / 0.6) * 20200 / KM
            c.save()
            c.translate(520, 0)
            c.set_source_rgba(1, 1, 1, 0.22 * a)
            c.rectangle(-400, 800, 800, 46)
            c.fill()
            c.set_source_rgba(*YEL, a)
            c.rectangle(-400, 800, 800 * fill_k, 46)
            c.fill()
            pop = 1 + 0.2 * max(0.0, 1 - (t - t5) / 0.18)
            c.translate(0, 740)
            c.scale(pop, pop)
            text(c, "5%", 0, 0, 160, fill=YEL, sw=22, alpha=a)
            c.restore()
        big(c, t, arr + 0.05, T[8] + 0.35, "", 0, "160 DAYS.", 150, 700)
        if arr + 0.05 <= t < T[8] + 0.35:
            a = ease((t - arr - 0.25) / 0.1) * (1 - ease((t - T[8] - 0.1) / 0.25))
            text(c, "NONSTOP.", 520, 860, 120, fill=WHT, sw=17, alpha=a)
        if T[7] <= t < arr:  # calendar flips while the road shrinks ahead
            days = hours(km) / 24
            fr = days - int(days)
            sq = 1 + 0.07 * max(0.0, 1 - fr * 6)
            a = ease((t - T[7]) / 0.2) * (1 - ease((t - (arr - 0.2)) / 0.2))
            c.save()
            c.translate(520, 760)
            c.scale(sq, sq)
            rounded_rect(c, -190, -190, 380, 380, 36)
            c.set_source_rgba(0.97, 0.97, 1, 0.95 * a)
            c.fill()
            rounded_rect(c, -190, -190, 380, 110, 36)
            c.set_source_rgba(0.9, 0.2, 0.2, a)
            c.fill()
            text(c, "DAY", 0, -105, 70, fill=WHT, stroke=(0.5, 0.05, 0.05), sw=6, alpha=a)
            text(c, f"{int(round(days))}", 0, 100, 200, fill=(0.1, 0.1, 0.2), stroke=(1, 1, 1), sw=2, alpha=a)
            c.restore()
        final_big = wt(9, "drive") - 0.15
        if t >= final_big:
            a = ease((t - final_big) / 0.1) * (1 - ease((t - (tot - 0.4)) / 0.35))
            pop = 1 + 0.2 * max(0.0, 1 - (t - final_big) / 0.18)
            c.save()
            c.translate(520, 760)
            c.scale(pop, pop)
            text(c, "NOW", 0, -120, 100, fill=WHT, sw=16, alpha=a)
            text(c, "DRIVE BACK.", 0, 20, 128, fill=YEL, sw=18, alpha=a)
            c.restore()
        else:
            draw_caption2(c, chunks, t, hi=HI)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 8)
        c.fill()

    MUSIC = (os.path.join(AUDIO, "music", "Impact Moderato.mp3"), 2.0)
    kt0 = wt(2, "space") - 0.05
    ev = [("bass-rumble-medium", 0.1, 0.45), ("pop-large-in", 0.05, 0.4),
          ("whoosh-medium-medium", wt(1, "airliners") + 0.15, 0.5),
          ("pop-large-in", wt(1, "seven"), 0.4),
          ("shimmer-medium-bright", kt0 + 0.5, 0.4), ("pop-large-in", wt(2, "space"), 0.4),
          ("whoosh-slow-hard", T[3] + 0.9, 0.4), ("pop-large-in", wt(3, "four"), 0.4),
          ("reverse-whoosh-medium-strong", T[4] + 0.6, 0.45),
          ("pop-large-in", wt(5, "eight"), 0.4), ("pop-large-in", wt(6, "five"), 0.45),
          ("riser-4s-strong", arr, 0.45), ("impact-heavy-hard", arr, 0.75), ("shimmer-medium-bright", arr + 0.1, 0.45),
          ("move-spin", t_flip, 0.4), ("whoosh-fast-hard", t_flip + 0.5, 0.45),
          ("whoosh-slow-hard", T[9] + 0.4, 0.4), ("pop-large-in", wt(9, "drive") - 0.1, 0.45)]
    tk = T[7] + 0.2
    while tk < arr - 0.3:
        ev.append(("time-clock", tk, 0.14))
        tk += 0.28
    return voice, draw, MUSIC, ev, total


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total = build()
    print("total", round(total, 1))
    if "--dry" in sys.argv:
        sys.exit()
    if "--frames" in sys.argv:  # debug: write PNGs at given times
        cv = Canvas()
        for tt in sys.argv[sys.argv.index("--frames") + 1].split(","):
            c = cv.c
            c.set_operator(cairo.OPERATOR_OVER)
            c.set_source_rgb(0, 0, 0)
            c.paint()
            draw(c, float(tt), total)
            cv.s.write_to_png(f"frame_{tt}.png")
        sys.exit()
    render_video(draw, total, "ms_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "ms_raw.wav", music_gain=0.26, duck=0.6)
    master("ms_raw.wav", "ms_audio.wav", I=-15.0, TP=-1.2)
    mux("ms_video.mp4", "ms_audio.wav", "whatif_drive2_improved.mp4")
    print("done")
