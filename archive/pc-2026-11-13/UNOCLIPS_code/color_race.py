"""Short 1: which color wins? 3-round plinko race with musical pegs."""
import sys, math, random
import pymunk
from common import *

COLORS = [("RED", "#FF3B4E"), ("BLUE", "#3B8CFF"), ("GREEN", "#2ED573"),
          ("YELLOW", "#FFD93B"), ("PURPLE", "#B05CFF"), ("PINK", "#FF5CC8")]
COLS = [hex2rgb(h) for _, h in COLORS]
BX0, BX1 = 60, 1020
TOP, FIN = 540, 1480
ROUNDS = 3
INTRO, RESULT = 2.2, 1.8
END = 4.0
SEED = 15
BR = 20
GRAV = 230.0


def build_space(rnd):
    sp = pymunk.Space()
    sp.gravity = (0, GRAV)
    st = sp.static_body
    for x in (BX0, BX1):
        s = pymunk.Segment(st, (x, TOP - 60), (x, FIN + 200), 4)
        s.elasticity = 0.4
        sp.add(s)
    pegs = []
    row = 0
    y = 640
    while y <= 1400:
        xs = [120 + 120 * k for k in range(8)] if row % 2 == 0 else [60 + 120 * k for k in range(9)]
        for x in xs:
            sh = pymunk.Circle(st, 12, (x, y))
            sh.elasticity = 0.55
            sh.collision_type = 2
            sp.add(sh)
            pegs.append((x, y))
        row += 1
        y += 100
    return sp, pegs


def run(render=True, out="b1_video.mp4"):
    rnd = random.Random(SEED)
    cv = Canvas() if render else None
    pipe = FFPipe(out) if render else None
    events = []  # (t, freq, vol) bells ; ('whoosh', t) ; ('chime', t)
    marks = []
    score = [0] * 6
    t_global = 0.0
    hits_this_frame = [0]
    wins = []
    dt = 1.0 / FPS
    SUB = 6

    def frame(draw):
        nonlocal t_global
        if render:
            pipe.write(cv.frame_bytes())
        t_global += dt

    def draw_bg(c, t):
        bg_gradient(c, (0.05, 0.04, 0.16), (0.16, 0.04, 0.2))
        c.set_source_rgba(1, 1, 1, 0.06)
        rounded_rect(c, BX0 - 6, TOP - 60, BX1 - BX0 + 12, FIN - TOP + 150, 24)
        c.fill()

    def draw_pegs(c, pegs, flash):
        for (x, y) in pegs:
            f = flash.get((x, y), 0)
            c.set_source_rgba(1, 1, 1, 0.15 + 0.5 * f)
            c.arc(x, y, 12 + 14 * f, 0, 2 * math.pi)
            c.fill()
            c.set_source_rgba(0.85, 0.9, 1, 1)
            c.arc(x, y, 12, 0, 2 * math.pi)
            c.fill()
        c.set_source_rgba(1, 0.86, 0.2, 0.9)
        c.set_dash([24, 16])
        c.set_line_width(8)
        c.move_to(BX0, FIN)
        c.line_to(BX1, FIN)
        c.stroke()
        c.set_dash([])
        text(c, "FINISH", 540, FIN + 60, 50, fill=(1, 0.86, 0.2), sw=8)

    def draw_header(c, rnd_i, big=None):
        text(c, "WHICH COLOR WINS?", 540, 200, 112)
        text(c, "PICK ONE. COMMENT IT.", 540, 295, 56, fill=(1, 0.86, 0.2), sw=9)
        # scoreboard chips
        cw = 160
        x0 = 540 - cw * 3
        best = max(score)
        for i in range(6):
            cx = x0 + cw * i + cw / 2
            c.set_source_rgba(*COLS[i], 1)
            rounded_rect(c, cx - 66, 345, 132, 100, 22)
            c.fill()
            if score[i] == best and best > 0:
                c.set_source_rgba(1, 1, 1, 1)
                c.set_line_width(7)
                rounded_rect(c, cx - 66, 345, 132, 100, 22)
                c.stroke()
            text(c, COLORS[i][0], cx, 380, 30, sw=6)
            text(c, str(score[i]), cx, 430, 54, sw=7)
        text(c, f"ROUND {rnd_i + 1}/{ROUNDS}", 540, 500, 46, fill=(0.8, 0.95, 1), sw=8)

    for r in range(ROUNDS):
        sp, pegs = build_space(rnd)
        start_x = sorted(rnd.sample(range(150, 931, 40), 6))
        order = list(range(6))
        rnd.shuffle(order)
        bodies = []
        flash = {}

        def on_hit(arb, space, data):
            b = arb.shapes[0].body
            sh = arb.shapes[1]
            if hits_this_frame[0] < 4:
                hits_this_frame[0] += 1
                idx = int((b.position.x - BX0) / (BX1 - BX0) * 11)
                events.append((t_global, pnote(261.63, max(0, min(10, idx)) + 0), 0.32))
            flash[(sh.offset.x, sh.offset.y)] = 1.0

        try:
            sp.on_collision(1, 2, begin=on_hit)
        except Exception:
            h = sp.add_collision_handler(1, 2)
            h.begin = lambda a, s, d: (on_hit(a, s, d), True)[1]

        # intro
        n_in = int(INTRO * FPS)
        events.append(("whoosh", t_global))
        for f in range(n_in):
            tt = f / FPS
            if render:
                c = cv.c
                draw_bg(c, tt)
                draw_pegs(c, pegs, {})
                draw_header(c, r)
                for k, i in enumerate(order):
                    bx = start_x[k]
                    drop = ease_out_back(min(1, tt / 0.5))
                    by = TOP - 200 + 200 * drop
                    glow_circle(c, bx, by, BR, COLS[i])
                cd = 3 - int(tt / (INTRO / 3))
                if cd >= 1:
                    text(c, str(cd), 540, 1100, 380, fill=(1, 1, 1), alpha=0.35, sw=0)
                text(c, "READY?", 540, 1620, 90, fill=(1, 0.86, 0.2))
            if f % int(INTRO * FPS / 3) == 0 and f > 0:
                events.append((t_global, 880.0, 0.3))
            frame(None)
        for k, i in enumerate(order):
            b = pymunk.Body(1, pymunk.moment_for_circle(1, 0, BR))
            b.position = (start_x[k], TOP)
            b.velocity = (rnd.uniform(-40, 40), 0)
            sh = pymunk.Circle(b, BR)
            sh.elasticity = 0.6
            sh.friction = 0.2
            sh.collision_type = 1
            sp.add(b, sh)
            bodies.append((i, b))
        events.append((t_global, 1318.5, 0.35))

        # race
        winner = None
        win_t = None
        trails = {i: [] for i, _ in bodies}
        stuck = {i: 0 for i, _ in bodies}
        f = 0
        while True:
            hits_this_frame[0] = 0
            for _ in range(SUB):
                sp.step(dt / SUB)
            tt = f / FPS
            for i, b in bodies:
                trails[i].append((b.position.x, b.position.y))
                trails[i] = trails[i][-14:]
                if b.velocity.length < 14 and b.position.y < FIN:
                    stuck[i] += 1
                    if stuck[i] > 20:
                        b.velocity = (rnd.choice([-1, 1]) * 90, -30)
                        stuck[i] = 0
                else:
                    stuck[i] = 0
                if winner is None and b.position.y >= FIN:
                    winner = i
                    win_t = tt
                    score[i] += 1
                    wins.append(i)
                    events.append(("chime", t_global))
            for k2 in list(flash):
                flash[k2] *= 0.8
            done = win_t is not None and tt - win_t > RESULT
            if render:
                c = cv.c
                draw_bg(c, tt)
                draw_pegs(c, pegs, flash)
                draw_header(c, r)
                for i, b in bodies:
                    tr = trails[i]
                    for q, (px, py) in enumerate(tr):
                        a = q / len(tr) * 0.35
                        c.set_source_rgba(*COLS[i], a)
                        c.arc(px, py, BR * (0.4 + 0.5 * q / len(tr)), 0, 2 * math.pi)
                        c.fill()
                for i, b in bodies:
                    glow_circle(c, b.position.x, min(b.position.y, FIN + 140), BR, COLS[i],
                                alpha=1.0 if (winner is None or i == winner) else 0.5)
                if winner is not None:
                    pop = ease_out_back(min(1, (tt - win_t) / 0.4))
                    c.save()
                    c.translate(540, 1640)
                    c.scale(pop, pop)
                    text(c, f"{COLORS[winner][0]} WINS!", 0, 0, 130, fill=COLS[winner])
                    c.restore()
                else:
                    text(c, "WHO'S FIRST?", 540, 1640, 90, fill=(1, 1, 1))
            frame(None)
            f += 1
            if done or f > 40 * FPS:
                break
        marks.append((r, win_t, f / FPS))

    # champion screen
    best = max(score)
    champs = [i for i in range(6) if score[i] == best]
    champ = champs[-1] if len(champs) == 1 else wins[-1]
    events.append(("chime", t_global))
    confetti = [[rnd.uniform(0, W), rnd.uniform(-H, 0), rnd.uniform(200, 600), rnd.uniform(0, 6.28),
                 rnd.randrange(6)] for _ in range(120)]
    for f in range(int(END * FPS)):
        tt = f / FPS
        if render:
            c = cv.c
            bg_gradient(c, (0.05, 0.04, 0.16), (0.2, 0.05, 0.25))
            for cf in confetti:
                cf[1] += cf[2] * dt
                cf[3] += 0.2
                if cf[1] > H:
                    cf[1] -= H + 100
                c.save()
                c.translate(cf[0], cf[1])
                c.rotate(cf[3])
                c.set_source_rgba(*COLS[cf[4]], 0.95)
                c.rectangle(-12, -6, 24, 12)
                c.fill()
                c.restore()
            pop = ease_out_back(min(1, tt / 0.5))
            c.save()
            c.translate(540, 700)
            c.scale(pop, pop)
            text(c, "CHAMPION", 0, -120, 130)
            glow_circle(c, 0, 80, 120, COLS[champ], glow=1.6)
            c.restore()
            text(c, f"{COLORS[champ][0]}!", 540, 1100, 200, fill=COLS[champ])
            text(c, "DID YOU PICK IT?", 540, 1280, 90, fill=(1, 0.86, 0.2))
            text(c, "COMMENT YOUR COLOR", 540, 1400, 70)
            text(c, f"FINAL SCORE: {best} OF {ROUNDS}", 540, 1500, 50, fill=(0.8, 0.95, 1), sw=8)
        frame(None)
    if render:
        pipe.close()
    return events, t_global, marks, score, champ


if __name__ == "__main__":
    dry = "--dry" in sys.argv
    ev, total, marks, score, champ = run(render=not dry)
    print("total", round(total, 1), "marks", marks, "score", score, "champ", COLORS[champ][0])
    if not dry:
        m = Mix(total + 0.5)
        m.music(total + 0.5, bpm=110, root=196.0, vol=0.8)
        for e in ev:
            if e[0] == "whoosh":
                m.whoosh(e[1], 0.6, 0.3)
            elif e[0] == "chime":
                m.chime(e[1])
            else:
                m.bell(e[0], e[1], e[2], 0.5)
        m.save("b1_audio.wav")
        mux("b1_video.mp4", "b1_audio.wav", "color_race_final.mp4")
        print("done")
