"""Caption / hook renderer: heavy geometric sans, white text with a soft glow, one accent word with a coloured bloom
(the look of the reference screenshot: "YOU LOOK TIRED!" with LOOK in glowing red). Frames are written as a transparent
PNG sequence that ffmpeg overlays on the video."""
import math
import os
import shutil

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONT = r'C:\Windows\Fonts\seguibl.ttf'  # Segoe UI Black: the closest heavy geometric face that ships with Windows
COLORS = {
    'red': (255, 36, 36),
    'yellow': (255, 214, 10),
    'green': (40, 230, 110),
    'cyan': (60, 220, 255),
    'orange': (255, 140, 20),
    'blue': (64, 148, 255),
    'pink': (255, 66, 186),
}
_STRIP = ".,!?:;…\""


def _clean(w):
    return w.strip(_STRIP).upper()


def _lines(words, font, maxw):
    if len(words) < 2 or font.getlength(' '.join(words)) <= maxw:
        return [words]
    best = None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        w = max(font.getlength(a), font.getlength(b))
        if best is None or w < best[0]:
            best = (w, i)
    return [words[:best[1]], words[best[1]:]]


def _layer(mask, color, alpha=1.0, gain=1.0):
    img = Image.new('RGBA', mask.size, tuple(color) + (0,))
    img.putalpha(mask.point(lambda v: min(255, int(v * alpha * gain))))
    return img


def make_chunk(text, hl=(), size=84, maxw=840, accent='red', glow=1.0, min_single=68):
    """Returns an RGBA image (text + glow) sized to its content plus padding."""
    col = COLORS[accent]
    words = text.upper().split(' ')
    hls = {_clean(h) for h in hl}
    # prefer ONE line (shrinking a little); only if it still does not fit, split into two balanced lines
    font, lines = None, None
    sz = size
    while sz >= min_single:
        f = ImageFont.truetype(FONT, sz)
        if len(words) < 2 or f.getlength(' '.join(words)) <= maxw:
            font, lines, size = f, [words], sz
            break
        sz -= 4
    if font is None:
        size = max(size - 8, 60)
        font = ImageFont.truetype(FONT, size)
        lines = _lines(words, font, maxw)
        while max(font.getlength(' '.join(l)) for l in lines) > maxw and size > 46:
            size -= 4
            font = ImageFont.truetype(FONT, size)
            lines = _lines(words, font, maxw)
    asc, desc = font.getmetrics()
    lh = int((asc + desc) * 0.96)
    space = font.getlength(' ')
    pad = 96
    W = int(max(font.getlength(' '.join(l)) for l in lines)) + 2 * pad
    H = lh * len(lines) + 2 * pad
    m_all = Image.new('L', (W, H), 0)
    m_hl = Image.new('L', (W, H), 0)
    d_all, d_hl = ImageDraw.Draw(m_all), ImageDraw.Draw(m_hl)
    y = pad
    for l in lines:
        x = (W - font.getlength(' '.join(l))) / 2
        for w in l:
            d_all.text((x, y), w, font=font, fill=255)
            if _clean(w) in hls:
                d_hl.text((x, y), w, font=font, fill=255)
            x += font.getlength(w) + space
        y += lh
    m_white = ImageChops.subtract(m_all, m_hl)

    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    shadow = ImageChops.offset(m_all.filter(ImageFilter.GaussianBlur(11)), 0, 8)
    out = Image.alpha_composite(out, _layer(shadow, (0, 0, 0), 0.85, 1.6))
    # glows first (soft white halo on everything, coloured bloom on the accent word) ...
    out = Image.alpha_composite(out, _layer(m_all.filter(ImageFilter.GaussianBlur(18)), (255, 255, 255), 0.22 * glow, 1.6))
    if m_hl.getbbox():
        out = Image.alpha_composite(out, _layer(m_hl.filter(ImageFilter.GaussianBlur(28)), col, 0.75 * glow, 2.2))
        out = Image.alpha_composite(out, _layer(m_hl.filter(ImageFilter.GaussianBlur(11)), col, 0.60 * glow, 1.8))
    # ... then a thin dark keyline so the letters never melt into their own glow, then the fills
    out = Image.alpha_composite(out, _layer(m_all.filter(ImageFilter.MaxFilter(5)), (0, 0, 0), 0.62))
    out = Image.alpha_composite(out, _layer(m_white, (255, 255, 255), 1.0))
    out = Image.alpha_composite(out, _layer(m_hl, col, 1.0))
    return out


def _ease_out_back(x):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def pop_scale(age, dur=0.17, start=0.78):
    if age >= dur:
        return 1.0
    return start + (1 - start) * _ease_out_back(max(age, 0.0) / dur)


def render_sequence(chunks, nframes, fps, out_dir, canvas=(1080, 460)):
    """chunks: dicts with t0, t1, img, optional shake / fade_out. Writes 00001.png ... into out_dir."""
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir)
    cw, ch = canvas
    empty_path = os.path.join(out_dir, 'empty.png')
    Image.new('RGBA', (cw, ch), (0, 0, 0, 0)).save(empty_path, compress_level=1)
    prev_key, prev_path = None, None
    for n in range(nframes):
        t = n / fps
        path = os.path.join(out_dir, f'{n + 1:05d}.png')
        act = None
        for c in chunks:
            if c['t0'] <= t < c['t1']:
                act = c
        if act is None:
            shutil.copyfile(empty_path, path)
            prev_key = None
            continue
        age = t - act['t0']
        s = pop_scale(age)
        a = min(1.0, age / 0.05)
        fo = act.get('fade_out', 0.0)
        if fo and t > act['t1'] - fo:
            a *= max(0.0, (act['t1'] - t) / fo)
        dx = dy = 0
        if act.get('shake') and age < 0.45:
            dx = int(round(7 * math.sin(age * 70) * math.exp(-age * 7)))
            dy = int(round(5 * math.sin(age * 83 + 1) * math.exp(-age * 7)))
        key = (id(act), round(s, 3), round(a, 2), dx, dy)
        if key == prev_key:
            shutil.copyfile(prev_path, path)
            continue
        img = act['img']
        if abs(s - 1.0) > 1e-3:
            img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS)
        if a < 0.999:
            img = img.copy()
            img.putalpha(img.getchannel('A').point(lambda v: int(v * a)))
        frame = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        frame.paste(img, ((cw - img.width) // 2 + dx, (ch - img.height) // 2 + dy), img)
        frame.save(path, compress_level=1)
        prev_key, prev_path = key, path
    return nframes
