"""Edit decisions for the three Shorts cut from "Ishowspeed's brother JAMAL CAN'T guess this time piazza"
(https://www.youtube.com/watch?v=yfoRiO3sO7E, 11:40). All times written as T(...) / parts / captions are ABSOLUTE seconds in the
original video; the renderer turns them into local times of each Short. Word times come from whisper.cpp (large-v3-turbo).

Colour legend for the accent word (one colour per caption chunk, always the same reason):
  yellow = brand / name / number   (PAPA JOHN'S, WALMART, LITTLE CAESARS)
  red    = wrong / shock / failure  (WRONG)
  blue   = surprise / disbelief     (WAIT, WHAT, OH MY GOD)
  green  = win / vindication        (KNEW, FINALLY, W'S)
  pink   = funny / roast / hype     (YES, WEIRD, SNAP, GYM)
  cyan   = food / the pizza itself  (GROCERY, PIZZA, OVEN)

Music (all placed by measured loudness envelope, not by ear):
  SHORT_01  NCS "Roxbury" (Sevag H): quiet build-up, its drop at ~29.3 s of the track lands on the last WRONG.
  SHORT_02  NCS "whatdoyousee" (GlitchCat, prodBigMike): the beat enters at ~5.0 s of the track, on GROCERY STORE PIZZA.
  SHORT_03  Mixkit EDM bed: steady build, full energy for the CAESARS / GYM punchlines.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, 'audio')
OUT_DIR = os.path.join(ROOT, 'out')
WORK_DIR = os.path.join(ROOT, '_work', 'render')


class Timeline:
    """Maps absolute video times to local times of the finished Short."""

    def __init__(self, parts):
        self.parts = parts
        self.offs, o = [], 0.0
        for s, e in parts:
            self.offs.append(o)
            o += e - s
        self.dur = o

    def loc(self, t):
        for (s, e), o in zip(self.parts, self.offs):
            if s - 0.06 <= t <= e + 0.06:
                return round(o + max(0.0, t - s), 3)
        raise ValueError(f'time {t} is not inside any part {self.parts}')

    def part_of(self, t):
        for k, (s, e) in enumerate(self.parts):
            if s - 0.06 <= t <= e + 0.06:
                return k
        raise ValueError(t)


def build_caps(tl, caps, max_hold=1.7):
    """caps: (absolute start, TEXT, highlighted words, accent colour, shake). A caption ends when the next one starts (same part),
    or after max_hold seconds / at the end of its part."""
    out = []
    for i, (t0, text, hl, accent, shake) in enumerate(caps):
        k = tl.part_of(t0)
        s, e = tl.parts[k]
        end = min(e, t0 + max_hold)
        if i + 1 < len(caps) and tl.part_of(caps[i + 1][0]) == k:
            end = min(end, caps[i + 1][0] - 0.02)
        end = max(end, t0 + 0.28)
        a, b = tl.loc(max(t0 - 0.03, s)), tl.loc(min(end, e))
        out.append((a, b, text, hl, accent, shake))
    return out


def _clip(cid, src, src_start, parts, hook, music, music_start, caps, focus_keys, sfx, punch, shake, zoom=1.25, cap_style='classic'):
    tl = Timeline(parts)
    return dict(
        id=cid, src=os.path.join(ROOT, src), src_start=src_start, parts=parts,
        audio_src=os.path.join(ROOT, 'source.mp4'),  # the 4K section downloads came with truncated audio: use the full 1080p file for sound
        parts_local=[(round(s - src_start, 3), round(e - src_start, 3)) for s, e in parts],
        hook=hook, music=music, music_start=music_start,
        caps=build_caps(tl, caps),
        focus=[(tl.loc(t), fx, ramp) for t, fx, ramp in focus_keys],
        sfx=[(n, tl.loc(t), g) for n, t, g in sfx],
        punch=[(tl.loc(t), a) for t, a in punch], shake=[tl.loc(t) for t in shake], zoom=zoom, cap_style=cap_style,
    )


# 9:16 window of the 16:9 frame (zoom 1.25 -> 25% of the width): Speed (standing) sits around 0.37, Jamal (blindfolded, seated) around 0.80.
SPEED, JAMAL = 0.37, 0.785   # 0.785 keeps the narrow stream-chat strip at the right edge of the source out of the frame
N = ()  # no highlighted word

CLIPS = [
    _clip(
        'SHORT_01', 'src_A.mp4', 374.0,
        parts=[(376.35, 389.0), (399.3, 406.85)],
        hook=('HE FINALLY GOT ONE WRONG', ['WRONG'], 'red'),
        music=('ncs_roxbury', -5.0), music_start=13.7,
        caps=[
            (376.41, "CHAT Y'ALL", N, 'red', False),
            (376.87, 'CAN TEST ME', N, 'red', False),
            (377.52, 'ON THIS BRO', N, 'red', False),
            (378.24, 'YOU GOT IT', N, 'red', False),
            (379.09, 'WRONG!', ['WRONG!'], 'red', True),
            (379.72, 'I GOT IT', N, 'red', False),
            (380.50, 'WRONG?', ['WRONG?'], 'red', False),
            (381.12, 'YES!', ['YES!'], 'pink', False),
            (381.41, 'WHAT?', ['WHAT?'], 'blue', False),
            (381.96, 'YES!', ['YES!'], 'pink', False),
            (382.27, 'WAIT WHAT', ['WAIT', 'WHAT'], 'blue', False),
            (383.24, 'IS THAT', N, 'red', False),
            (383.97, 'IS THAT', N, 'red', False),
            (384.75, "PAPA JOHN'S?", ['PAPA', "JOHN'S?"], 'yellow', False),
            (385.93, 'YES!', ['YES!'], 'pink', True),
            (386.40, 'OH MY', N, 'red', False),
            (387.69, 'GOD!', ['GOD!'], 'blue', True),
            (388.00, 'I KNEW IT', ['KNEW'], 'green', False),
            (399.36, 'OH MY GOD', ['GOD'], 'blue', True),
            (399.88, 'HE GOT IT', N, 'red', False),
            (400.54, 'WRONG!', ['WRONG!'], 'red', True),
            (401.01, 'HE FINALLY', ['FINALLY'], 'green', False),
            (401.86, 'GOT IT', N, 'red', False),
            (402.33, 'WRONG!!', ['WRONG!!'], 'red', True),
            (402.84, "BRO THAT'S", N, 'red', False),
            (403.71, 'WHAT BRO', N, 'red', False),
            (404.31, "W'S IN THE CHAT", ["W'S"], 'green', True),
            (405.72, "W'S IN THE CHAT", ["W'S"], 'green', True),
        ],
        focus_keys=[(376.35, 0.30, 0), (378.0, 0.36, 0.35), (379.6, JAMAL, 0.30), (385.7, SPEED, 0.30), (399.3, 0.34, 0), (402.0, 0.30, 0.45)],
        sfx=[('sting', 379.09, 0.55), ('bruh', 380.50, 0.70), ('record_scratch', 382.27, 0.70),
             ('hit', 384.75, 0.65), ('vine_boom', 385.93, 0.90), ('air_horn', 387.69, 0.50),
             ('whoosh_up', 399.32, 0.50), ('riser', 402.33, 0.55), ('vine_boom', 402.33, 0.95), ('boom', 402.35, 0.70),
             ('air_horn', 404.31, 0.50), ('cheer', 404.60, 0.30)],
        punch=[(379.09, 0.04), (385.93, 0.05), (402.33, 0.07)], shake=[402.33], cap_style='ref'),  # 'ref' = the user's "YOU LOOK TIRED!" look
    _clip(
        'SHORT_02', 'src_B.mp4', 496.5,
        parts=[(498.2, 512.5), (515.2, 518.9)],
        hook=('TASTES LIKE A GROCERY STORE PIZZA', ['GROCERY'], 'cyan'),
        music=('ncs_whatdoyousee', -5.5), music_start=0.74,
        caps=[
            (498.32, 'OH MY GOD', ['GOD'], 'blue', True),
            (498.96, 'BRO BRO', N, 'red', False),
            (500.74, 'THIS TASTES', N, 'red', False),
            (502.07, 'LIKE A GROCERY', ['GROCERY'], 'cyan', False),
            (503.28, 'STORE PIZZA', ['PIZZA'], 'cyan', False),
            (503.86, 'RIGHT?', N, 'red', False),
            (504.16, 'BUT LEVEL WITH ME', ['LEVEL'], 'blue', False),
            (505.28, 'IT TASTES LIKE', N, 'red', False),
            (505.92, 'A GROCERY STORE', ['GROCERY'], 'cyan', False),
            (506.71, 'PIZZA', ['PIZZA'], 'cyan', False),
            (507.04, 'THAT YOU BUY FROM', N, 'red', False),
            (507.93, 'A WALMART', ['WALMART'], 'yellow', True),
            (508.45, 'OR A TARGET', ['TARGET'], 'yellow', False),
            (509.67, 'YOU WANT TO BE', N, 'red', False),
            (510.57, 'UP IN THE', N, 'red', False),
            (511.23, 'UM...', N, 'red', False),
            (511.76, 'OVEN?!', ['OVEN?!'], 'cyan', True),
            (515.36, 'WHAT THE', ['WHAT'], 'blue', False),
            (515.80, 'BRO LIKE', N, 'red', False),
            (517.09, "THAT'S WEIRD", ['WEIRD'], 'pink', True),
            (517.68, 'BRO', N, 'red', False),
            (518.00, 'JUST GUESS', ['GUESS'], 'pink', False),
        ],
        focus_keys=[(498.2, JAMAL, 0), (515.2, SPEED, 0)],
        sfx=[('wow', 498.70, 0.55), ('record_scratch', 502.46, 0.70), ('boing', 505.92, 0.50),
             ('vine_boom', 508.00, 0.90), ('hit', 508.92, 0.55), ('crowd_laugh', 511.70, 0.55),
             ('whoosh_down', 515.22, 0.45), ('bruh', 517.20, 0.80)],
        punch=[(502.46, 0.04), (508.00, 0.06), (517.20, 0.05)], shake=[508.00]),
    _clip(
        'SHORT_03', 'src_C.mp4', 670.5,
        parts=[(672.0, 676.9), (682.45, 684.5), (687.2, 688.1), (690.4, 697.3)],
        hook=('LAST ONE... LITTLE CAESARS?', ['LITTLE', 'CAESARS?'], 'yellow'),
        music=('mixkit_edm', -4.5), music_start=2.0,
        caps=[
            (672.00, 'LAST ONE', ['LAST'], 'red', False),
            (673.13, 'LAST ONE', ['LAST'], 'red', False),
            (674.82, 'OH...', N, 'red', False),
            (676.13, 'SNAP!', ['SNAP!'], 'pink', True),
            (682.74, 'BIG PIZZA', ['BIG'], 'blue', False),
            (687.31, 'BRO.', ['BRO.'], 'pink', False),
            (690.52, 'OOH...', N, 'red', False),
            (691.64, 'LITTLE', ['LITTLE'], 'yellow', False),
            (692.79, 'CAESARS!', ['CAESARS!'], 'yellow', True),
            (694.88, "THAT'S IT", N, 'red', False),
            (695.88, 'WE TAKING HIS', N, 'red', False),
            (696.39, 'A** TO THE', N, 'red', False),
            (696.90, 'GYM!', ['GYM!'], 'pink', True),
        ],
        focus_keys=[(672.0, 0.30, 0), (674.2, JAMAL, 0.30), (690.4, JAMAL, 0), (694.5, 0.46, 0.30), (696.3, 0.50, 0.50)],
        sfx=[('sting', 672.50, 0.50), ('wow', 674.82, 0.55),
             ('whoosh_down', 682.47, 0.40), ('boing', 682.74, 0.50), ('bruh', 687.31, 0.70),
             ('riser', 692.79, 0.60), ('vine_boom', 692.79, 0.85), ('boom', 692.80, 0.70),
             ('record_scratch', 696.62, 0.70), ('vine_boom', 696.99, 0.95), ('crowd_laugh', 697.00, 0.60)],
        punch=[(674.82, 0.04), (692.79, 0.07), (696.99, 0.06)], shake=[692.79, 696.99]),
]

