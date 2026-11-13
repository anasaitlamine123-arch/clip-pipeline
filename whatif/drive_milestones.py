"""What if you drove to the Moon? v2: milestone gags ("NEXT: X ... passed it"), inspired by a
popular What-If TikTok (live HUD counter, NEXT card, verdict stamp each time, twist ending)."""
import sys, math, random
from engine import *
import engine
from drive import (EARTH, MOON, A, B, ANG, KM, ease, lerp, make_static, pill, panel, draw_car)

engine.TEMPO = 1.12

LINES = [
    "What if you could drive to the Moon?",
    "Next stop: a jet plane, eleven kilometers up. Six minutes. Passed it.",
    "Next: space itself, one hundred kilometers. One hour. You made it!",
    "Next: the space station, four hundred kilometers. Four hours. Passed it.",
    "Next: GPS satellites, twenty thousand kilometers. Eight days. Still far.",
    "Halfway is day eighty. Your wheels have spun a hundred million times.",
    "Day one hundred sixty. You arrive, after burning twenty seven thousand liters of fuel.",
    "But the Moon keeps moving, so you must aim where it will be.",
    "And now, you still have to drive back.",
]
GAPS = [0.12, 0.1, 0.1, 0.1, 0.1, 0.12, 0.12, 0.15, 0.2]
# (line, km, name, detail, verdict, verdict colour, icon)
MS = [
    (1, 11, "JET PLANE", "11 KM  -  6 MIN", "PASSED IT", (0.5, 1, 0.5), "plane"),
    (2, 100, "SPACE", "100 KM  -  1 HOUR", "YOU MADE IT!", (1, 0.88, 0.15), None),
    (3, 400, "SPACE STATION", "400 KM  -  4 HOURS", "PASSED IT", (0.5, 1, 0.5), "iss"),
    (4, 20200, "GPS SATELLITES", "20,200 KM  -  8 DAYS", "STILL FAR", (1, 0.5, 0.25), "iss"),
    (5, 192200, "HALFWAY", "192,200 KM  -  DAY 80", "HALFWAY!", (1, 0.88, 0.15), None),
    (6, 384400, "THE MOON", "384,400 KM  -  DAY 160", "ARRIVED!", (0.5, 1, 0.5), None),
]
LK = math.log10(KM + 1)


def lp(km):  # visual road position: log scale so every milestone is visible
    return math.log10(km + 1) / LK


def draw_icon(c, kind, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.set_source_rgb(0.9, 0.93, 1)
    if kind == "plane":
        c.move_to(-60, 0)
        c.curve_to(-60, -10, 50, -10, 70, 0)
        c.curve_to(50, 10, -60, 10, -60, 0)
        c.fill()
        c.move_to(-10, 0)
        c.line_to(-40, -45)
        c.line_to(-20, -45)
        c.line_to(20, 0)
        c.fill()
        c.move_to(-10, 0)
        c.line_to(-40, 45)
        c.line_to(-20, 45)
        c.line_to(20, 0)
        c.fill()
    else:  # station / satellite
        c.rectangle(-18, -14, 36, 28)
        c.fill()
        c.set_source_rgb(0.25, 0.55, 1)
        for sx in (-78, 28):
            c.rectangle(sx, -22, 50, 44)
            c.fill()
        c.set_source_rgb(0.9, 0.93, 1)
        c.set_line_width(4)
        c.move_to(-28, 0)
        c.line_to(-18, 0)
        c.move_to(18, 0)
        c.line_to(28, 0)
        c.stroke()
    c.restore()


def build():
    voice, T, D, WORDS, total = build_voice(LINES, GAPS)
    chunks = []
    for ww in WORDS:
        chunks += chunk_words(ww)
    tm = {m[0]: T[m[0]] + 0.75 * D[m[0]] for m in MS}  # moment each milestone is reached
    t0, t_arr = T[1], tm[6]
    kf = [(t0, 0.0)] + [(tm[m[0]], lp(m[1])) for m in MS]
    static = make_static()
    srng = random.Random(21)
    TWINK = [(srng.uniform(0, W), srng.uniform(0, H), srng.uniform(1.2, 2.6), srng.uniform(0, 6)) for _ in range(70)]
    SPARK = [(srng.uniform(0, 2 * math.pi), srng.uniform(150, 420), srng.choice([(1, 0.88, 0.15), (1, 1, 1), (0.5, 1, 0.5)]))
             for _ in range(44)]
    STREAK = [(srng.uniform(0, W), srng.uniform(0, H), srng.uniform(40, 130)) for _ in range(46)]
    hist = []

    def pos(t):  # road position 0..1 (log scale)
        if t <= kf[0][0]:
            return 0.0
        for (ta, la), (tb, lb) in zip(kf, kf[1:]):
            if t < tb:
                return lerp(la, lb, (t - ta) / (tb - ta))
        return 1.0

    MODES = ["close", "follow", "wide", "moon"]
    CUT = 1.5

    def cam(t, x, y):
        if t < T[1]:
            z, tx, ty = lerp(1.7, 1.4, ease((t - T[0]) / (T[1] - T[0]))), EARTH[0] + 150, EARTH[1] - 120
        else:
            i = int((t - T[1]) / CUT)
            drift = 1 + 0.06 * min(1.0, (t - T[1] - i * CUT) / CUT)
            z, tx, ty = {"close": (2.2, x, y), "follow": (1.4, x, y), "wide": (1.0, W / 2, H / 2),
                         "moon": (1.7, MOON[0] - 80, MOON[1] + 120)}[MODES[i % 4]]
            z *= drift
        if t > t_arr:
            k = ease((t - t_arr) / 1.2)
            z, tx, ty = lerp(1.4, 1.0, k), lerp(x, W / 2, k), lerp(y, H / 2, k)
        hx, hy = W / 2 / z, H / 2 / z
        return z, min(max(tx, hx), W - hx), min(max(ty, hy), H - hy)

    def draw(c, t, tot):
        pp = pos(t)
        km = 10 ** (pp * LK) - 1 if pp > 0 else 0.0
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
        ea, ma = 1 - ease((t - T[1]) / 0.5), ease((t - t_arr + 0.5) / 0.5)
        if ea > 0:
            text(c, "EARTH", EARTH[0] + 40, 940, 44, fill=(0.7, 0.9, 1), sw=7, alpha=ea)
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
        for k_, (li, mkm, name, _d, _v, _col, _ic) in enumerate(MS[:-1]):  # milestone flags on the road
            mx, my = lerp(A[0], B[0], lp(mkm)), lerp(A[1], B[1], lp(mkm))
            reached = pp >= lp(mkm) - 1e-6
            c.set_source_rgba(0.5, 1, 0.5, 0.95) if reached else c.set_source_rgba(1, 1, 1, 0.8)
            c.arc(mx, my, 9, 0, 2 * math.pi)
            c.fill()
        hist.append((x, y))
        for i, (hx, hy) in enumerate(hist[-16:]):
            c.set_source_rgba(1, 0.6, 0.2, (i + 1) / 16 * 0.35)
            c.arc(hx, hy, 4 + 6 * i / 16, 0, 2 * math.pi)
            c.fill()
        draw_car(c, x, y, t)
        if t > t_arr + 1.5:  # twist: the Moon moves, a ghost target ahead of it
            s = ease((t - t_arr - 1.5) / 1.0)
            c.set_source_rgba(1, 1, 1, 0.8 * s)
            c.set_line_width(4)
            c.set_dash([10, 10])
            c.arc(MOON[0] + 40, MOON[1] + 40, 190, -2.5, -2.5 + 1.2 * s)
            c.stroke()
            c.set_dash([])
            c.set_source_rgba(1, 0.88, 0.15, 0.9 * s)
            c.arc(MOON[0] + 40 + 190 * math.cos(-1.3), MOON[1] + 40 + 190 * math.sin(-1.3), 16, 0, 2 * math.pi)
            c.stroke()
        c.restore()
        if T[1] <= t <= t_arr + 0.4:  # speed streaks
            fade = 1.0 if t < t_arr else max(0.0, 1 - (t - t_arr) / 0.4)
            ddx, ddy = -math.cos(ANG), -math.sin(ANG)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_width(3)
            for (qx, qy, ln) in STREAK:
                px, py = (qx + ddx * t * 900) % W, (qy + ddy * t * 900) % H
                c.set_source_rgba(1, 1, 1, 0.25 * fade)
                c.move_to(px, py)
                c.line_to(px - ddx * ln, py - ddy * ln)
                c.stroke()
        for li, mkm, name, det, ver, vcol, ic in MS:  # verdict flash
            ag2 = t - tm[li]
            if 0 <= ag2 < 0.2:
                c.set_source_rgba(1, 1, 1, 0.3 * (1 - ag2 / 0.2))
                c.paint()
        if t - T[1] >= CUT and ag < 0.1 and t < t_arr:
            c.set_source_rgba(1, 1, 1, 0.2 * (1 - ag / 0.1))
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
            days = km / 2400.0  # 100 km/h nonstop
            for cx, lab, val, unit, col in [(215, "DAY", f"{days:.1f}" if days < 10 else f"{int(days)}", "OF 160", (1, 0.88, 0.15)),
                                            (540, "DISTANCE", f"{int(km):,}", "KM", (1, 1, 1)),
                                            (865, "FUEL USED", f"{int(26900 * km / KM):,}", "LITERS", (1, 0.5, 0.25))]:
                text(c, lab, cx, 240, 38, fill=(0.7, 0.9, 1), sw=6, alpha=a)
                text(c, val, cx, 350, 92 if len(val) < 8 else 78, fill=col, sw=12, alpha=a)
                text(c, unit, cx, 398, 34, fill=(0.7, 0.9, 1), sw=6, alpha=a)
            c.set_source_rgba(1, 1, 1, 0.2 * a)
            c.rectangle(90, 425, 900, 14)
            c.fill()
            c.set_source_rgba(1, 0.88, 0.15, a)
            c.rectangle(90, 425, 900 * pp, 14)
            c.fill()
            pill(c, 335, 478, 410, 56, 0.14 * a)
            c.fill()
            text(c, "SPEED  100 KM/H", 540, 522, 40, fill=(1, 1, 1), sw=7, alpha=a)
            for li, mkm, name, det, ver, vcol, ic in MS:  # NEXT card, then verdict stamp
                if T[li] <= t < tm[li]:
                    al = ease((t - T[li]) / 0.2)
                    if ic:
                        draw_icon(c, ic, 540, 690, 1.0)
                    text(c, "NEXT:", 540, 600, 48, fill=(0.7, 0.9, 1), sw=8, alpha=al)
                    text(c, name, 540, 800 if ic else 720, 82, fill=(1, 0.88, 0.15), sw=13, alpha=al)
                    text(c, det, 540, 870 if ic else 790, 46, fill=(1, 1, 1), sw=8, alpha=al)
                elif tm[li] <= t < tm[li] + 1.2:
                    ag2 = t - tm[li]
                    al = ease(ag2 / 0.1) * (1 - ease((ag2 - 0.9) / 0.3))
                    pop = 1 + 0.3 * max(0.0, 1 - ag2 / 0.18)
                    c.save()
                    c.translate(540, 760)
                    c.scale(pop, pop)
                    text(c, name, 0, -90, 50, fill=(1, 1, 1), sw=9, alpha=al)
                    text(c, ver, 0, 20, 112 if len(ver) < 11 else 94, fill=vcol, sw=15, alpha=al)
                    c.restore()
            for ti, l1, l2 in ((T[5] + 0.45 * D[5], "190 MILLION", "WHEEL TURNS"),
                               (T[6] + 0.55 * D[6], "27,000 LITERS", "OF FUEL BURNED")):
                ag2 = t - ti
                if 0 <= ag2 < 1.7:
                    al = ease(ag2 / 0.15) * (1 - ease((ag2 - 1.3) / 0.4))
                    pop = 1 + 0.25 * max(0.0, 1 - ag2 / 0.2)
                    c.save()
                    c.translate(540, 1120)
                    c.scale(pop, pop)
                    text(c, l1, 0, -20, 80, fill=(1, 0.88, 0.15), sw=13, alpha=al)
                    text(c, l2, 0, 50, 50, fill=(1, 1, 1), sw=9, alpha=al)
                    c.restore()
            if t >= t_arr:
                ta = t - t_arr
                for (ang, sp, col) in SPARK:
                    d = sp * (1 - math.exp(-ta * 2.5))
                    c.set_source_rgba(*col, max(0.0, 1 - ta / 1.6))
                    c.arc(MOON[0] + d * math.cos(ang), MOON[1] + d * math.sin(ang), 5, 0, 2 * math.pi)
                    c.fill()
            if T[7] + 0.2 <= t < T[7] + 2.6:
                al = ease((t - T[7] - 0.2) / 0.2) * (1 - ease((t - T[7] - 2.2) / 0.4))
                text(c, "AIM WHERE THE", 540, 640, 58, fill=(1, 1, 1), sw=10, alpha=al)
                text(c, "MOON WILL BE", 540, 720, 80, fill=(1, 0.88, 0.15), sw=13, alpha=al)
        draw_caption(c, chunks, t, y=1480)
        if t > T[8] + 0.2:
            text(c, "+160 DAYS TO DRIVE BACK", 540, 1690, 58, fill=(1, 0.5, 0.25), sw=10, alpha=ease((t - T[8] - 0.2) / 0.3))
        c.set_source_rgba(1, 1, 1, 0.9)
        c.rectangle(0, 0, W * t / tot, 10)
        c.fill()

    MUSIC = (os.path.join(AUDIO, "music", "Impact Moderato.mp3"), 2.0)
    ev = [("whoosh-medium-medium", T[0], 0.5), ("whoosh-fast-hard", T[1], 0.5)]
    for li, mkm, name, det, ver, vcol, ic in MS:
        ev.append(("pop-large-in", tm[li], 0.55))
        if li in (2, 5):
            ev.append(("tone-ding-high", tm[li], 0.4))
    ev += [("riser-4s-strong", t_arr - 2.5, 0.5), ("impact-heavy-hard", t_arr, 0.8),
           ("shimmer-medium-bright", t_arr + 0.1, 0.6),
           ("pop-large-in", T[5] + 0.45 * D[5], 0.45), ("pop-large-in", T[6] + 0.55 * D[6], 0.45),
           ("whoosh-slow-hard", T[7] + 0.2, 0.5),
           ("sting-minimal-short", total - 1.9, 0.7)]
    for i in range(1, int((t_arr - T[1]) / CUT) + 1):
        ev.append(("whoosh-fast-hard" if i % 2 else "pop-large-in", T[1] + i * CUT, 0.28))
    tk = T[1] + 0.4
    while tk < t_arr - 4:
        ev.append(("time-clock", tk, 0.15))
        tk += 1.5
    return voice, draw, MUSIC, ev, total


if __name__ == "__main__":
    voice, draw, MUSIC, ev, total = build()
    print("total", round(total, 1))
    if "--dry" in sys.argv:
        sys.exit()
    render_video(draw, total, "ms_video.mp4")
    real_mix(voice, MUSIC[0], MUSIC[1], ev, total, "ms_audio.wav")
    mux("ms_video.mp4", "ms_audio.wav", "whatif_drive2_final.mp4")
    print("done")
