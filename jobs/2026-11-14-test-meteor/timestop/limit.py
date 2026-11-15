import wave, subprocess, re, numpy as np
SR = 44100
with wave.open("mix_raw.wav", "rb") as w:
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
def lufs(sig):
    with wave.open("_t.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(sig, -1, 1) * 32767).astype(np.int16).tobytes())
    r = subprocess.run(["ffmpeg", "-nostats", "-i", "_t.wav", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])
def limit(sig, ceil=0.89):
    # gain reduction so no sample passes the ceiling (5 ms look-ahead window, smoothed)
    a = np.abs(sig); k = int(0.005 * SR)
    peak = np.maximum.reduce([np.roll(a, s) for s in range(-k // 2, k // 2 + 1)])
    need = np.minimum(1.0, ceil / np.maximum(peak, 1e-9))
    m = int(0.02 * SR)
    g = np.convolve(need, np.ones(m) / m, mode="same")
    g = np.minimum(g, need)
    return sig * g
best = None
for gain_db in np.arange(0, 12.1, 1.0):
    y = limit(x * 10 ** (gain_db / 20))
    L = lufs(y)
    pk = float(np.abs(y).max())
    print(f"gain +{gain_db:.0f} dB  -> {L:.1f} LUFS, peak {20*np.log10(pk):.2f} dBFS")
    if L >= -17.7:
        best = (gain_db, y); break
if best:
    with wave.open("mix_lim.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(best[1], -1, 1) * 32767).astype(np.int16).tobytes())
    print("saved mix_lim.wav at +", best[0], "dB")
else:
    print("target not reached")
