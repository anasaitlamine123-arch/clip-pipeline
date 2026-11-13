"""Caption style 'ref' = the user's reference screenshot ("YOU LOOK TIRED!", LOOK in glowing red):
Montserrat ExtraBold caps with a little negative tracking, NO dark outline, soft white halo on every letter, and a strong
coloured bloom on the accent word. Same API as captions.make_chunk, so render_sequence from captions.py is reused as is."""
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from captions import COLORS, _clean, _layer

import os as _os

_HERE = _os.path.dirname(_os.path.abspath(__file__))
FONT = _os.path.join(_HERE, '..', 'fonts', 'Montserrat-Variable-wght.ttf')  # Montserrat is SIL OFL licensed
_FALLBACKS = [
    r'D:\CLAUDE_SETUP\skills\clip-shorts-fast\assets\fonts\Montserrat-Variable-wght.ttf',
    r'D:\CLAUDE_SETUP\YOUTUBESHORT\supoclip-main\backend\fonts\Montserrat-Variable-wght.ttf',
]
WEIGHT = 800
TRACK = -0.02  # tracking as a fraction of the font size (the reference is slightly tight)


def _font(size):
    import os
    path = next((p for p in [FONT] + _FALLBACKS if os.path.exists(p)), None)
    if path is None:
        raise SystemExit('Montserrat variable font not found (copy it to D:\\CLAUDE_SETUP\\CLIPS\\jamal_piazza\\fonts)')
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([WEIGHT])
    except Exception:  # noqa: BLE001
        pass
    return f


def _width(font, text, size):
    return font.getlength(text) + TRACK * size * max(len(text) - 1, 0)


def _draw(draw, x, y, word, font, size):
    """Draws a word letter by letter with the tracking; returns the x after the word."""
    for ch in word:
        draw.text((x, y), ch, font=font, fill=255)
        x += font.getlength(ch) + TRACK * size
    return x


SS = 2  # supersampling: draw at 2x, then downscale with LANCZOS -> crisp edges (the old 1x drawing looked soft)


def make_chunk(text, hl=(), size=78, maxw=900, accent='red', glow=1.5, min_single=60):  # glow 1.5: visible on bright backgrounds too
    """Same look as before (colours, halo, bloom), drawn at SS x and downscaled."""
    k = SS
    col = COLORS[accent]
    words = text.upper().split(' ')
    hls = {_clean(h) for h in hl}
    sz = size * k
    maxw, min_single = maxw * k, min_single * k
    lines = [words]
    font = _font(sz)
    while sz > min_single and _width(font, ' '.join(words), sz) > maxw:
        sz -= 4 * k
        font = _font(sz)
    if _width(font, ' '.join(words), sz) > maxw and len(words) > 1:  # two balanced lines
        best = None
        for i in range(1, len(words)):
            a, b = ' '.join(words[:i]), ' '.join(words[i:])
            w = max(_width(font, a, sz), _width(font, b, sz))
            if best is None or w < best[0]:
                best = (w, i)
        lines = [words[:best[1]], words[best[1]:]]
        while max(_width(font, ' '.join(l), sz) for l in lines) > maxw and sz > 46 * k:
            sz -= 4 * k
            font = _font(sz)
    asc, desc = font.getmetrics()
    lh = int((asc + desc) * 0.98)
    space = font.getlength(' ') + TRACK * sz
    pad = 110 * k
    W = int(max(_width(font, ' '.join(l), sz) for l in lines)) + 2 * pad
    H = lh * len(lines) + 2 * pad
    m_all = Image.new('L', (W, H), 0)
    m_hl = Image.new('L', (W, H), 0)
    d_all, d_hl = ImageDraw.Draw(m_all), ImageDraw.Draw(m_hl)
    y = pad
    for l in lines:
        x = (W - _width(font, ' '.join(l), sz)) / 2
        for w in l:
            x0 = x
            x = _draw(d_all, x0, y, w, font, sz)
            if _clean(w) in hls:
                _draw(d_hl, x0, y, w, font, sz)
            x += space
        y += lh
    m_white = ImageChops.subtract(m_all, m_hl)

    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # very soft dark shadow only to lift the text off bright backgrounds (no outline, like the reference)
    shadow = ImageChops.offset(m_all.filter(ImageFilter.GaussianBlur(13 * k)), 0, 7 * k)
    out = Image.alpha_composite(out, _layer(shadow, (0, 0, 0), 0.40, 1.4))
    # white halo on all letters
    out = Image.alpha_composite(out, _layer(m_all.filter(ImageFilter.GaussianBlur(16 * k)), (255, 255, 255), 0.34 * glow, 1.7))
    out = Image.alpha_composite(out, _layer(m_all.filter(ImageFilter.GaussianBlur(6 * k)), (255, 255, 255), 0.22 * glow, 1.3))
    # strong coloured bloom on the accent word
    if m_hl.getbbox():
        halo = tuple(int(c * 0.72) for c in col)  # a darker halo keeps the bright letters crisp, like the reference
        out = Image.alpha_composite(out, _layer(m_hl.filter(ImageFilter.GaussianBlur(30 * k)), halo, 0.62 * glow, 2.0))
        out = Image.alpha_composite(out, _layer(m_hl.filter(ImageFilter.GaussianBlur(15 * k)), halo, 0.55 * glow, 1.6))
        out = Image.alpha_composite(out, _layer(m_hl.filter(ImageFilter.GaussianBlur(6 * k)), halo, 0.40 * glow, 1.3))
    out = Image.alpha_composite(out, _layer(m_white, (255, 255, 255), 1.0))
    out = Image.alpha_composite(out, _layer(m_hl, col, 1.0))
    # back to output size: LANCZOS downscale of the 2x drawing = sharp letter edges
    return out.resize((out.width // k, out.height // k), Image.LANCZOS)
