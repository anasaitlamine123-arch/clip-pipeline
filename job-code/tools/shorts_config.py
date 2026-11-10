"""Edit decisions for three Shorts cut from the IShowSpeed x Kai Cenat "Tower of Hell" Roblox stream (2 h 07 m).
Times are ABSOLUTE seconds in the source. Video: source.f399.mp4 (1080p, only valid up to about 1 h 52); audio: source.f251.webm.
Layout 'stack': game on top, Speed's webcam below, Kai's webcam as a small inset (see render_shorts_fast.py).
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, 'audio')
OUT_DIR = os.path.join(ROOT, os.environ.get('OUT_NAME', 'out'))  # OUT_NAME=out_v2 for the reclip renders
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
        audio_src=os.path.join(ROOT, 'source.f251.webm'),
        parts_local=[(round(s - src_start, 3), round(e - src_start, 3)) for s, e in parts],
        hook=hook, music=music, music_start=music_start,
        caps=build_caps(tl, caps),
        focus=[(tl.loc(t), fx, ramp) for t, fx, ramp in focus_keys],
        sfx=[(n, tl.loc(t), g) for n, t, g in sfx],
        punch=[(tl.loc(t), a) for t, a in punch], shake=[tl.loc(t) for t in shake], zoom=zoom, cap_style=cap_style,
        layout='stack', stack=STACK, cap_cy=1050,
    )



# 1920x1080 source: game crop (x, y, w, h) between the two webcams, Speed's webcam (bottom-left), Kai's webcam (top-right)
STACK = ((666, 100, 774, 836), (0, 615, 666, 465), (1440, 0, 480, 315))
N = ()

_tl1 = Timeline([(569.00, 571.90), (575.00, 578.60), (580.10, 586.64), (589.20, 603.00)])

CLIPS = [
    _clip(
        'SHORT_01', 'source.f399.mp4', 567.0,
        parts=[(569.00, 571.90), (575.00, 578.60), (580.10, 586.64), (589.20, 603.00)],
        hook=("MY 3-YEAR-OLD BROTHER PLAYS BETTER THAN YOU", ['3-YEAR-OLD'], 'yellow'),
        music=('ncs_roxbury', -2.5), music_start=round(29.3 - _tl1.loc(602.17), 2),
        caps=[
            (569.02, "YO THIS DUDE'S", N, 'red', False), (570.02, 'ACTUALLY A BOT', ['BOT'], 'blue', True),
            (575.04, 'ARE YOU ACTUALLY', N, 'red', False), (577.85, 'THIS TERRIBLE?', ['TERRIBLE?'], 'red', True),
            (580.17, 'NO NO NO', ['NO'], 'blue', False), (581.28, "I'M NOT EVEN", N, 'red', False),
            (581.81, 'TROLLING!', ['TROLLING!'], 'pink', False), (582.55, 'MY 3-YEAR-OLD', ['3-YEAR-OLD'], 'yellow', False),
            (584.69, 'LITTLE BROTHER', N, 'red', False), (585.42, 'CAN PLAY ROBLOX', ['ROBLOX'], 'cyan', False),
            (586.01, 'BETTER THAN YOU', ['BETTER'], 'green', True),
            (589.26, 'HIS NAME IS', N, 'red', False), (590.92, 'PHILLIP GRIFFIN', ['PHILLIP', 'GRIFFIN'], 'yellow', True),
            (592.98, 'THREE YEARS OLD', ['THREE'], 'blue', False), (594.80, 'HE CAME OUT', N, 'red', False),
            (595.31, 'THE WOMB', ['WOMB'], 'pink', True), (595.80, 'IN 2023!', ['2023!'], 'yellow', False),
            (597.50, '2023 BRO', ['2023'], 'yellow', True), (599.26, '2023 BRO', ['2023'], 'yellow', True),
            (601.37, 'HE CAME OUT', N, 'red', False), (602.17, 'THE WOMB!', ['WOMB!'], 'pink', True),
        ],
        focus_keys=[],
        sfx=[('sting', 570.77, 0.55), ('boing', 575.04, 0.45), ('bruh', 578.32, 0.70), ('hit', 580.17, 0.55),
             ('record_scratch', 581.81, 0.70), ('wow', 582.55, 0.50), ('boing', 584.69, 0.45), ('vine_boom', 586.01, 0.90),
             ('hit', 589.26, 0.50), ('vine_boom', 590.92, 0.90), ('air_horn', 592.98, 0.45), ('hit', 594.80, 0.50),
             ('vine_boom', 595.31, 0.90), ('crowd_laugh', 595.80, 0.50), ('hit', 597.50, 0.60), ('air_horn', 599.26, 0.50),
             ('riser', 602.17, 0.55), ('vine_boom', 602.17, 0.95), ('boom', 602.19, 0.70), ('crowd_laugh', 602.46, 0.60)],
        punch=[(586.01, 0.04), (590.92, 0.05), (595.31, 0.05), (602.17, 0.07)], shake=[595.31, 602.17], cap_style='ref'),
    _clip(
        'SHORT_02', 'source.f399.mp4', 850.0,
        parts=[(852.50, 855.50), (856.60, 859.40), (860.40, 869.00), (870.05, 871.50)],
        hook=("TELL ME YOUR FAVORITE COLOR", ['FAVORITE', 'COLOR'], 'pink'),
        music=('ncs_whatdoyousee', -2.0), music_start=2.0,
        caps=[
            (852.62, 'COME ON', N, 'red', False), (854.65, 'COME ON COME ON', N, 'red', True),
            (856.82, 'COME ON', N, 'red', False), (858.94, 'OH!', ['OH!'], 'blue', False),
            (860.59, 'LIKE BRO', N, 'red', False), (861.18, 'LOOK ME IN', ['LOOK'], 'blue', False),
            (862.02, 'MY EYES', ['EYES'], 'blue', False), (862.37, 'AND TELL ME', N, 'red', False),
            (863.11, 'YOUR FAVORITE', N, 'red', False), (864.10, 'COLOR!', ['COLOR!'], 'pink', True),
            (864.51, 'BUTTER MY', ['BUTTER'], 'yellow', False), (866.00, 'BISCUIT!', ['BISCUIT!'], 'yellow', True),
            (868.08, 'GOD', ['GOD'], 'blue', False),
            (870.12, 'DAMN IT', ['DAMN'], 'red', True), (870.73, 'JUST WAIT', ['WAIT'], 'pink', False),
            (871.14, 'JUST WAIT', ['WAIT'], 'pink', False),
        ],
        focus_keys=[],
        sfx=[('wow', 852.62, 0.50), ('boing', 854.65, 0.40), ('hit', 856.82, 0.50), ('sting', 858.94, 0.50),
             ('wow', 861.18, 0.50), ('hit', 862.37, 0.50), ('record_scratch', 864.10, 0.70), ('vine_boom', 864.51, 0.90),
             ('boom', 864.55, 0.60), ('crowd_laugh', 866.00, 0.60), ('bruh', 868.08, 0.70), ('hit', 870.12, 0.60),
             ('air_horn', 870.73, 0.45), ('vine_boom', 871.14, 0.80)],
        punch=[(864.10, 0.05), (866.00, 0.06), (870.12, 0.05)], shake=[866.00], cap_style='ref'),
    _clip(
        'SHORT_03', 'source.f399.mp4', 2296.5,
        parts=[(2298.50, 2302.90), (2303.00, 2309.40), (2312.45, 2316.25), (2326.90, 2331.40)],
        hook=("SPEED IS ABOUT TO CRASH OUT", ['CRASH', 'OUT'], 'red'),
        music=('mixkit_edm', -2.5), music_start=0.0,
        caps=[
            (2298.62, 'YO THIS IS', N, 'red', False), (2299.53, 'SO BAD', ['BAD'], 'red', True),
            (2300.38, 'THIS IS SO BAD', ['BAD'], 'red', False), (2301.86, 'THIS IS SO BAD', ['BAD'], 'red', True),
            (2303.14, "I'M ABOUT TO", N, 'red', False), (2304.61, 'CRASH OUT', ['CRASH', 'OUT'], 'red', True),
            (2305.56, 'THIS GAME HAS BEEN', N, 'red', False), (2306.55, 'PLAYING WITH', N, 'red', False),
            (2307.39, 'MY EMOTIONS', ['EMOTIONS'], 'pink', True), (2308.02, 'FOR THE PAST', N, 'red', False),
            (2308.72, 'THREE HOURS', ['THREE', 'HOURS'], 'yellow', True),
            (2312.51, 'IT REALLY EXPECTS', N, 'red', False), (2313.91, 'ME TO JUST HOLD', N, 'red', False),
            (2315.04, 'EVERYTHING IN', ['EVERYTHING'], 'blue', True),
            (2327.12, 'SHUT THE', ['SHUT'], 'blue', False), (2328.82, 'HELL UP!', ['HELL'], 'red', True),
            (2329.18, "YOU WON'T EVEN", N, 'red', False), (2329.95, 'GET PAST A', N, 'red', False),
            (2330.91, 'GODDAMN FLY!', ['FLY!'], 'pink', True),
        ],
        focus_keys=[],
        sfx=[('sting', 2298.62, 0.50), ('hit', 2300.38, 0.50), ('hit', 2301.86, 0.55), ('boing', 2303.14, 0.40),
             ('record_scratch', 2304.61, 0.70), ('vine_boom', 2304.80, 0.90), ('hit', 2305.56, 0.50), ('wow', 2307.39, 0.50),
             ('air_horn', 2308.72, 0.50), ('crowd_laugh', 2309.12, 0.50), ('hit', 2312.51, 0.50), ('sad_trombone', 2316.00, 0.50),
             ('record_scratch', 2327.12, 0.60), ('boing', 2328.82, 0.50), ('vine_boom', 2328.98, 0.90), ('hit', 2329.95, 0.55),
             ('riser', 2330.91, 0.55), ('vine_boom', 2330.91, 0.95), ('boom', 2330.93, 0.70), ('crowd_laugh', 2331.05, 0.60)],
        punch=[(2304.61, 0.05), (2308.72, 0.05), (2330.91, 0.07)], shake=[2304.80, 2330.91], cap_style='ref'),
]
