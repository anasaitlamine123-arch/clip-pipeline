"""Quick look at candidate music tracks: tempo (autocorrelation of the onset envelope) and the biggest loudness jump
(the 'drop') in the first 60 s. Usage: python music_probe.py file1.mp3 file2.mp3 ..."""
import subprocess
import sys

import numpy as np

FF = r'C:\Users\Anas Ait Lamine\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.EXE'
SR = 11025


def load(path, seconds=90):
    r = subprocess.run([FF, '-v', 'error', '-t', str(seconds), '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                       capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def probe(path):
    x = load(path)
    if len(x) < SR * 10:
        return None
    hop = SR // 20  # 50 ms
    n = len(x) // hop
    rms = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9
    db = 20 * np.log10(rms)
    # tempo: autocorrelation of the positive loudness difference
    onset = np.maximum(0, np.diff(db))
    onset -= onset.mean()
    ac = np.correlate(onset, onset, 'full')[len(onset) - 1:]
    lags = np.arange(len(ac)) * 0.05
    best, best_bpm = -1, 0
    for bpm in range(70, 181):
        lag = 60.0 / bpm
        i = int(round(lag / 0.05))
        if i < len(ac) and ac[i] > best:
            best, best_bpm = ac[i], bpm
    # drop: biggest rise of the 1 s average over the previous 2 s average in the first 60 s
    w1, w2 = 20, 40
    seg = db[:1200]
    gains = []
    for i in range(w2, len(seg) - w1):
        gains.append((seg[i:i + w1].mean() - seg[i - w2:i].mean(), i * 0.05))
    gains.sort(reverse=True)
    top = [(round(t, 1), round(g, 1)) for g, t in gains[:1]]
    return best_bpm, top, round(float(db.mean()), 1)


if __name__ == '__main__':
    for p in sys.argv[1:]:
        try:
            res = probe(p)
        except Exception as e:  # noqa: BLE001
            res = f'error {e}'
        print(p.split('\\')[-1], res)
