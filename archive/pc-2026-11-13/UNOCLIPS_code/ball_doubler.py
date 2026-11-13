"""Short 2: every wall bounce adds a ball. Counter explodes. Musical hits."""
import sys, math, random
from common import *

DUR = 30.0
CX, CY, R = 540, 900, 430
BR = 13
G = 1100.0
CAP = 450
SUB = 4


def p_spawn(n):
    if n < 6:
        return 1.0
    if n < 40:
        return 0.55
    return 0.12


def run(render=True, out="b2_video.mp4"):
    rnd = random.Random(11)
    balls = [[CX - 120.0, CY - 250.0, 330.0, -100.0, 0.0]]  # x,y,vx,vy,hue
    spawn_count = 0
    events = []
    pulse = 0.0
    cv = Canvas() if render else None
    pipe = FFPipe(out) if render else None
    nfr = int(DUR * FPS)
    dt = 1.0 / FPS / SUB
    log = []
    cap_t = None
    for fr in range(nfr):
        t = fr / FPS
        frame_notes = 0
        for _ in range(SUB):
            new = []
            for b in balls:
                b[3] += G * dt
                b[0] += b[2] * dt
                b[1] += b[3] * dt
                dx, dy = b[0] - CX, b[1] - CY
                d = math.hypot(dx, dy)
                if d + BR > R:
                    nx, ny = dx / d, dy / d
                    vn = b[2] * nx + b[3] * ny
                    if vn > 0:
                        b[2] -= 2 * vn * nx
                        b[3] -= 2 * vn * ny
                        # keep energy lively
                        sp = math.hypot(b[2], b[3])
                        if sp < 520:
                            b[2] *= 520 / sp
                            b[3] *= 520 / sp
                    b[0] = CX + nx * (R - BR)
                    b[1] = CY + ny * (R - BR)
                    if len(balls) + len(new) < CAP and rnd.random() < p_spawn(len(balls)):
                        a = rnd.uniform(-0.5, 0.5)
                        ca, sa = math.cos(a), math.sin(a)
                        vx, vy = b[2] * ca - b[3] * sa, b[2] * sa + b[3] * ca
                        new.append([b[0] - nx * 4, b[1] - ny * 4, vx, vy, (b[4] + 0.037) % 1.0])
                        spawn_count += 1
                        pulse = 1.0
                        if frame_notes < 3:
                            frame_notes += 1
                            n = len(balls)
                            vol = 0.5 / (1 + n / 60) ** 0.5
                            events.append((t, pnote(261.63, spawn_count % 16), vol))
            balls.extend(new)
        if len(balls) >= CAP and cap_t is None:
            cap_t = t
            events.append((t, 523.25, 0.0))
        if fr % FPS == 0:
            log.append((int(t), len(balls)))
        pulse *= 0.86
        if render:
            c = cv.c
            c.set_operator(cairo.OPERATOR_OVER)
            shake = 0
            if cap_t is not None and t - cap_t < 0.5:
                shake = 14 * (1 - (t - cap_t) / 0.5)
            c.save()
            c.translate(random.uniform(-shake, shake), random.uniform(-shake, shake))
            bg_gradient(c, (0.04, 0.03, 0.12), (0.12, 0.03, 0.18))
            hue = t * 0.08
            col = hsv(hue, 0.7, 1)
            for w, a in ((46, 0.08), (28, 0.14), (14, 1.0)):
                c.set_source_rgba(*col, a)
                c.set_line_width(w)
                c.arc(CX, CY, R + 7, 0, 2 * math.pi)
                c.stroke()
            for b in balls:
                bc = hsv(b[4] + hue, 0.65, 1)
                c.set_source_rgba(*bc, 0.22)
                c.arc(b[0], b[1], BR * 1.9, 0, 2 * math.pi)
                c.fill()
                c.set_source_rgba(*bc, 1)
                c.arc(b[0], b[1], BR, 0, 2 * math.pi)
                c.fill()
            c.restore()
            # progress bar
            c.set_source_rgba(1, 1, 1, 0.9)
            c.rectangle(0, 0, W * t / DUR, 12)
            c.fill()
            # title
            text(c, "EVERY BOUNCE", 540, 215, 128)
            text(c, "ADDS A BALL", 540, 345, 128, fill=(1, 0.86, 0.2))
            text(c, "GUESS THE FINAL COUNT", 540, 440, 52, fill=(0.8, 0.95, 1), sw=8)
            # counter
            n = len(balls)
            sc = 1 + 0.12 * pulse
            c.save()
            c.translate(540, 1500)
            c.scale(sc, sc)
            lab = f"{n}"
            text(c, lab, 0, 0, 190, fill=hsv(hue + 0.1, 0.35, 1))
            c.restore()
            text(c, "BALLS", 540, 1580, 60, fill=(1, 1, 1), sw=9)
            if cap_t is not None and t - cap_t > 0.2:
                a = min(1, (t - cap_t - 0.2) * 2)
                text(c, "MAX!", 540, 1710, 110, fill=(1, 0.3, 0.4), alpha=a)
            if t > DUR - 5:
                a = min(1, (t - (DUR - 5)) * 2)
                text(c, "COMMENT YOUR GUESS", 540, 1800, 70, fill=(1, 0.86, 0.2), alpha=a)
            pipe.write(cv.frame_bytes())
    if render:
        pipe.close()
    return events, log, cap_t


if __name__ == "__main__":
    dry = "--dry" in sys.argv
    ev, log, cap_t = run(render=not dry)
    print(" ".join(f"{t}s:{n}" for t, n in log), "cap_t", cap_t)
    if not dry:
        m = Mix(DUR)
        m.music(DUR, bpm=108, root=220.0, vol=0.8)
        for t, f, v in ev:
            if v > 0:
                m.bell(t, f, v, 0.7)
            else:
                m.chime(t)
        m.whoosh(0.0, 0.6, 0.25)
        m.save("b2_audio.wav")
        mux("b2_video.mp4", "b2_audio.wav", "ball_doubler_final.mp4")
        print("done")
