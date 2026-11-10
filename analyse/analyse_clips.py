"""Measure 20 clipper Shorts: duration, size, cut rate, loudness, peak, audio streams.
Output: D:\\CLAUDE_SETUP\\ANALYSE\\stats.json and stats.csv"""
import csv
import glob
import json
import os
import re
import subprocess

BIN = r'C:\Users\Anas Ait Lamine\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin'
FFMPEG = os.path.join(BIN, 'ffmpeg.exe')
FFPROBE = os.path.join(BIN, 'ffprobe.exe')
CLIPS = r'D:\CLAUDE_SETUP\ANALYSE\clips'
OUT = r'D:\CLAUDE_SETUP\ANALYSE'


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return p.stdout + p.stderr


def probe(path):
    data = json.loads(subprocess.run([FFPROBE, '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path],
                                     capture_output=True, text=True, encoding='utf-8').stdout)
    v = next((s for s in data['streams'] if s['codec_type'] == 'video'), {})
    a = [s for s in data['streams'] if s['codec_type'] == 'audio']
    num, den = (v.get('avg_frame_rate') or '0/1').split('/')
    fps = float(num) / float(den) if float(den or 1) else 0
    return {
        'duration': round(float(data['format']['duration']), 2),
        'width': v.get('width'), 'height': v.get('height'), 'fps': round(fps, 2),
        'audio_streams': len(a), 'audio_codec': a[0].get('codec_name') if a else None,
    }


def cuts(path, dur):
    txt = run([FFMPEG, '-hide_banner', '-i', path, '-vf', "select='gt(scene,0.30)',showinfo", '-an', '-f', 'null', '-'])
    times = [float(m) for m in re.findall(r'pts_time:([0-9.]+)', txt)]
    return len(times), round(len(times) / dur, 2) if dur else 0


def loudness(path):
    txt = run([FFMPEG, '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-vn', '-f', 'null', '-'])
    # the summary block is the last occurrence
    integ = re.findall(r'I:\s+(-?[0-9.]+|-inf) LUFS', txt)
    lra = re.findall(r'LRA:\s+([0-9.]+) LU', txt)
    peak = re.findall(r'Peak:\s+(-?[0-9.]+) dBFS', txt)
    return {
        'lufs': float(integ[-1]) if integ and integ[-1] != '-inf' else None,
        'lra': float(lra[-1]) if lra else None,
        'true_peak_db': float(peak[-1]) if peak else None,
    }


def main():
    rows = []
    for path in sorted(glob.glob(os.path.join(CLIPS, '*.mp4'))):
        vid = os.path.splitext(os.path.basename(path))[0]
        info = probe(path)
        n, rate = cuts(path, info['duration'])
        info.update({'id': vid, 'cuts': n, 'cuts_per_sec': rate})
        info.update(loudness(path))
        rows.append(info)
        print(vid, info['duration'], info['width'], info['height'], 'cuts', n, rate, 'LUFS', info['lufs'], flush=True)
    with open(os.path.join(OUT, 'stats.json'), 'w', encoding='utf-8') as f:
        json.dump(rows, f, indent=2)
    keys = list(rows[0].keys())
    with open(os.path.join(OUT, 'stats.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    main()
