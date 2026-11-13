"""Renders the example Shorts (adapted from the BBQ render_shorts.py): full-bleed 9:16 reframe that follows the speaker,
glowing multi-colour captions, hook, punch zooms / shake, real SFX, music with ducking, -12 LUFS master.

    python render_jamal.py [SHORT_01 ...] [--no-video] [--no-audio] [--video-only]
"""
import json
import math
import os
import re
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audiolab as al  # noqa: E402
import captions as cp  # noqa: E402
from shorts_config import AUDIO_DIR, CLIPS, OUT_DIR, WORK_DIR  # noqa: E402

FF = r'C:\Users\Anas Ait Lamine\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.EXE'
FP = FF.replace('ffmpeg.EXE', 'ffprobe.exe')
FPS_STR = '30000/1001'
FPS = 30000 / 1001
TARGET_LUFS = -12.0
TP_LIMIT = -2.6  # AAC encode adds up to ~1 dB of overshoot on loud SFX mixes (SHORT_03 hit +0.1 dBTP at -1.7)
CANVAS = (1080, 420)  # caption / hook overlay size
CAP_CY, HOOK_CY = 1170, 330


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:])
        raise SystemExit('ffmpeg failed')
    return r


def clip_dur(c):
    return sum(e - s for s, e in c['parts'])


def loudness(path):
    r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    t = r.stderr
    i = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', t)[-1])
    tp = float(re.findall(r'Peak:\s+(-?[0-9.]+) dBFS', t)[-1])
    return i, tp


def src_size(path):
    r = subprocess.run([FP, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', path],
                       capture_output=True, text=True)
    w, h = r.stdout.strip().split(',')[:2]
    return int(w), int(h)


# ------------------------------------------------------------------ audio
def make_voice(c, out):
    parts = c['parts']  # absolute times in the full 1080p file (audio_src)
    f = []
    for i, (s, e) in enumerate(parts):
        d = e - s
        f.append(f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={d - 0.008:.3f}:d=0.008[a{i}]")
    n = len(parts)
    cat = ''.join(f'[a{i}]' for i in range(n))
    f.append(f"{cat}concat=n={n}:v=0:a=1[ac]")
    f.append("[ac]highpass=f=70,acompressor=threshold=0.07:ratio=2.2:attack=8:release=140:makeup=1.5,"
             "aresample=44100,aformat=sample_fmts=s16:channel_layouts=stereo[out]")
    run([FF, '-y', '-loglevel', 'error', '-i', c['audio_src'], '-filter_complex', ';'.join(f), '-map', '[out]', out])


def speech_activity(voice):
    m = voice.mean(1)
    b = al.bp(m, 250, 3400, 2)
    hop, w = int(0.01 * al.SR), int(0.05 * al.SR)
    pw = np.convolve(b ** 2, np.ones(w) / w, mode='same')[::hop]
    db = 10 * np.log10(pw + 1e-10)
    hi, lo = np.percentile(db, 92), np.percentile(db, 20)
    th, span = lo + 0.4 * (hi - lo), max(0.35 * (hi - lo), 3.0)
    a = np.clip((db - th) / span, 0, 1)
    out, y = np.zeros_like(a), 0.0
    for i, v in enumerate(a):
        k = (1 - math.exp(-1 / 4.0)) if v > y else (1 - math.exp(-1 / 28.0))
        y += (v - y) * k
        out[i] = y
    return np.interp(np.arange(len(m)), np.arange(len(out)) * hop, out)


def auto_anchor(name, sig):
    """Which moment of a real SFX file should land on the cue: whoosh = its loudest point, riser = where it ends, others = the hit."""
    e = np.abs(sig).mean(1)
    k = int(0.01 * al.SR)
    env = np.sqrt(np.convolve(e ** 2, np.ones(k) / k, 'same'))[::k]
    pk = env.max()
    if name.startswith('whoosh'):
        return float(np.argmax(env) * 0.01)
    if name == 'riser':
        return float(np.where(env > 0.12 * pk)[0][-1] * 0.01)
    return max(0.0, float(np.where(env > 0.2 * pk)[0][0] * 0.01) - 0.005)


def custom_audio(stem, work):
    d = os.path.join(AUDIO_DIR, 'custom')
    for ext in ('wav', 'mp3', 'm4a', 'ogg', 'flac'):
        p = os.path.join(d, f'{stem}.{ext}')
        if os.path.exists(p):
            out = os.path.join(work, f'custom_{stem}.wav')
            run([FF, '-y', '-loglevel', 'error', '-i', p, '-ar', '44100', '-ac', '2', '-sample_fmt', 's16', out])
            return out
    return None


def build_audio(c, work):
    voice_wav = os.path.join(work, 'voice.wav')
    make_voice(c, voice_wav)
    voice = al.read_wav(voice_wav)
    n = len(voice)
    v_lufs, _ = loudness(voice_wav)
    kind, offset = c['music']
    custom = custom_audio(f"{c['id']}_music", work)
    if not custom:
        raise SystemExit(f"missing audio/custom/{c['id']}_music.*")
    full = al.read_wav(custom)
    st0 = int(c.get('music_start', 0.0) * al.SR)
    music = al.fade_tail(al.fade_head(full[st0:st0 + n], c.get('music_fade', 0.35)), 0.6)
    music_wav = os.path.join(work, 'music_seg.wav')
    music = music[:n] if len(music) >= n else np.vstack([music, np.zeros((n - len(music), 2))])
    al.write_wav(music_wav, music)
    m_lufs, _ = loudness(music_wav)
    music = music - 0.35 * al.bp(music, 900, 2800, 2)  # carve the voice range so the music can sit louder without masking speech
    mg = al.dbv(v_lufs + offset - m_lufs)
    act = speech_activity(voice)
    duck = 1 - (1 - al.dbv(-3.5)) * act
    mix = voice + music * mg * duck[:, None]
    ref = float(np.percentile(np.abs(voice.mean(1)), 99.5))
    sfx = np.zeros((n + al.SR * 4, 2))
    for name, t, g in c['sfx']:
        cpath = custom_audio(f'sfx_{name}', work)
        if not cpath:
            raise SystemExit(f'missing audio/custom/sfx_{name}.*')
        sig = al.read_wav(cpath)
        anchor = auto_anchor(name, sig)
        sig = al.fade_tail(sig[:int(3.5 * al.SR)], 0.4)  # long real tails would smother the speech
        start = int(round((t - anchor) * al.SR))
        sc = ref * 1.4 * g / max(al.peak(sig), 1e-9)
        s0, d0 = max(0, -start), max(0, start)
        seg = sig[s0:] * sc
        m = min(len(seg), len(sfx) - d0)
        sfx[d0:d0 + m] += seg[:m]
    mix = mix + sfx[:n]
    mix = al.fade_tail(mix, 0.05)
    mix_wav = os.path.join(work, 'mix.wav')
    al.write_wav(mix_wav, mix * (0.9 / max(al.peak(mix), 1e-9)))
    master_wav = os.path.join(work, 'master.wav')
    i0, _ = loudness(mix_wav)
    gain = TARGET_LUFS - i0
    lim = al.dbv(TP_LIMIT - 0.35)
    for _ in range(5):
        run([FF, '-y', '-loglevel', 'error', '-i', mix_wav, '-af',
             f'volume={gain:.2f}dB,alimiter=limit={lim:.4f}:attack=3:release=70:level=disabled', '-ar', '44100', master_wav])
        i, tp = loudness(master_wav)
        if abs(i - TARGET_LUFS) < 0.3 and tp <= TP_LIMIT:
            break
        gain += (TARGET_LUFS - i) * 0.9
        if tp > TP_LIMIT:
            lim *= 0.97
    info = dict(voice_lufs=round(v_lufs, 1), music_lufs=round(m_lufs, 1), music_gain_db=round(20 * math.log10(mg), 1),
                master_lufs=round(i, 1), master_tp=round(tp, 1), master_gain_db=round(gain, 1))
    print(c['id'], 'audio', info)
    return master_wav, info


# ------------------------------------------------------------------ video
def build_caption_frames(c, work, dur):
    nfr = int(math.ceil(dur * FPS)) + 2
    if c.get('cap_style') == 'ref':
        import captions_ref as style
    else:
        style = cp
    caps = []
    for t0, t1, text, hl, accent, shout in c['caps']:
        caps.append(dict(t0=t0, t1=t1, img=style.make_chunk(text, hl, accent=accent), shake=shout))
    htxt, hhl = c['hook'][:2]
    haccent = c['hook'][2] if len(c['hook']) > 2 else 'red'
    hook = [dict(t0=0.05, t1=3.4, img=style.make_chunk(htxt, hhl, size=76, maxw=900, accent=haccent), fade_out=0.3)]
    cp.render_sequence(caps, nfr, FPS, os.path.join(work, 'caps'), CANVAS)
    cp.render_sequence(hook, nfr, FPS, os.path.join(work, 'hook'), CANVAS)


def detect_cuts(c):
    """Local times of the joins between parts (the camera is static, so there are no other shot changes)."""
    cuts, off = [], 0.0
    for k, (s, e) in enumerate(c['parts_local']):
        if k:
            cuts.append(round(off, 2))
        off += e - s
    return cuts


def focus_expr(keys, win, src_w):
    """Piecewise expression for the crop x (source pixels) from (time, centre fraction, pan seconds) keys."""
    def px(fx):
        return max(0.0, min(src_w - win, fx * src_w - win / 2))
    prev = px(keys[0][1])
    expr = f"{prev:.1f}"
    for t, fx, r in keys[1:]:
        cur = px(fx)
        if abs(cur - prev) < 0.5:
            continue
        if r <= 0:
            step = f"gte(t,{t:.3f})"
        else:  # smoothstep pan
            u = f"min(1,max(0,(t-{t:.3f})/{r:.3f}))"
            step = f"({u}*{u}*(3-2*{u}))"
        expr += f"+({cur - prev:.1f})*{step}"
        prev = cur
    return expr


def zoom_exprs(c, nframes):
    z = f"1+0.05*on/{nframes}"
    for t, a in c.get('punch', []):
        k = int(round(t * FPS))
        z += f"+{a}*exp(-pow((on-{k})/7,2))"
    xs = ys = ''
    for t in c.get('shake', []):
        k = int(round(t * FPS))
        xs += f"+gte(on,{k})*18*sin((on-{k})*2.1)*exp(-(on-{k})/7)"
        ys += f"+gte(on,{k})*14*cos((on-{k})*1.7)*exp(-(on-{k})/7)"
    return z, f"iw/2-(iw/zoom/2){xs}", f"ih/2-(ih/zoom/2){ys}"


def build_video(c, work, dur, out_mp4):
    parts = c['parts_local']
    n = len(parts)
    nframes = int(math.ceil(dur * FPS))
    z, x, y = zoom_exprs(c, nframes)
    sw, sh = src_size(c['src'])
    ch = int(round(sh / c.get('zoom', 1.25) / 2)) * 2
    cw = int(round(ch * 9 / 16 / 2)) * 2
    keys = c.get('focus') or [(0.0, 0.5, 0)]
    print(c['id'], f'source {sw}x{sh}, crop {cw}x{ch}, joins at', detect_cuts(c), '| reframe keys', [(round(t, 2), fx) for t, fx, _ in keys])
    f = []
    for i, (s, e) in enumerate(parts):
        f.append(f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS,fps={FPS_STR}[v{i}]")
    cat = ''.join(f'[v{i}]' for i in range(n))
    f.append(f"{cat}concat=n={n}:v=1:a=0[vc]")
    if c.get('layout') == 'stack':
        # stack layout for stream footage with HUD + two webcams: game on top, the streamer's webcam below, the other webcam as a small inset
        g, sc, kc = c['stack']  # (x, y, w, h) game crop; speaker cam crop (x, y, w, h); guest cam crop (x, y, w, h)
        gx, gy, gw, gh = g
        top_h = 1920 - int(round(1080 * sc[3] / sc[2] / 2)) * 2
        bot_h = 1920 - top_h
        f.append("[vc]split=3[vg][vs][vk]")
        f.append(f"[vg]crop={gw}:{gh}:{gx}:{gy},scale=1080:{top_h}:flags=lanczos[gp]")
        f.append(f"[vs]crop={sc[2]}:{sc[3]}:{sc[0]}:{sc[1]},scale=1080:{bot_h}:flags=lanczos[sp]")
        f.append(f"[vk]crop={kc[2]}:{kc[3]}:{kc[0]}:{kc[1]},scale=380:{int(round(380 * kc[3] / kc[2] / 2)) * 2}:flags=lanczos,"
                 f"pad=w=iw+8:h=ih+8:x=4:y=4:color=white[kp]")
        f.append("[gp][sp]vstack=inputs=2[st]")
        f.append(f"[st][kp]overlay=W-w-14:{top_h + 12}[stk]")
        f.append(f"[stk]scale=1350:2400:flags=lanczos,zoompan=z='{z}':x='{x}':y='{y}':d=1:s=1080x1920:fps={FPS_STR},setsar=1,"
                 f"unsharp=5:5:0.6:5:5:0.0,eq=contrast=1.05:saturation=1.12[zf]")
    else:
        f.append(f"[vc]crop=w={cw}:h={ch}:x='{focus_expr(keys, cw, sw)}':y=0:exact=1,scale=1350:2400:flags=lanczos,"
                 f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s=1080x1920:fps={FPS_STR},setsar=1,"
                 f"unsharp=5:5:0.6:5:5:0.0,eq=contrast=1.05:saturation=1.12[zf]")
    f.append(f"[zf][1:v]overlay=0:{HOOK_CY - CANVAS[1] // 2}[b2]")
    f.append(f"[b2][2:v]overlay=0:{c.get('cap_cy', CAP_CY) - CANVAS[1] // 2},format=yuv420p[vout]")
    run([FF, '-y', '-loglevel', 'error', '-ss', str(c.get('src_start', 0)), '-i', c['src'],
         '-framerate', FPS_STR, '-i', os.path.join(work, 'hook', '%05d.png'),
         '-framerate', FPS_STR, '-i', os.path.join(work, 'caps', '%05d.png'),
         '-filter_complex', ';'.join(f), '-map', '[vout]', '-t', f'{dur:.3f}',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', FPS_STR, '-an', out_mp4])


def mux(video, audio, out):
    run([FF, '-y', '-loglevel', 'error', '-i', video, '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
         '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    do_video, do_audio = '--no-video' not in sys.argv, '--no-audio' not in sys.argv
    os.makedirs(WORK_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    for c in CLIPS:
        if args and c['id'] not in args:
            continue
        t0 = time.time()
        work = os.path.join(WORK_DIR, c['id'])
        os.makedirs(work, exist_ok=True)
        dur = clip_dur(c)
        master = os.path.join(work, 'master.wav')
        info = {}
        if do_audio and '--video-only' not in sys.argv:
            master, info = build_audio(c, work)
        vid = os.path.join(work, 'video.mp4')
        if do_video:
            build_caption_frames(c, work, dur)
            build_video(c, work, dur, vid)
        if '--video-only' in sys.argv:
            print(c['id'], 'video only ->', vid)
            continue
        out = os.path.join(OUT_DIR, c['id'] + '.mp4')
        mux(vid, master, out)
        i, tp = loudness(out)
        print(c['id'], 'done', round(dur, 2), 's | final', i, 'LUFS', tp, 'dBTP |', round(time.time() - t0, 1), 's')
        json.dump(dict(info, final_lufs=i, final_tp=tp, duration=round(dur, 2)), open(os.path.join(work, 'qa.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()

