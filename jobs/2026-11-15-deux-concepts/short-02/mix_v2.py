"""Short 02 (gravity off): voice + captions_v2.json (for the Remotion scene) + music + SFX + -14 LUFS mux.
Run from this folder:  python mix.py            -> writes captions_v2.json and raw.wav
                       python mix.py final      -> also muxes silent.mp4 + audio into the final file
"""
import sys, json
sys.path.insert(0, "../../../whatif")
import engine
import numpy as np

engine.TEMPO = 1.1  # imposed by the brief
LINES = [
    "What if gravity switched off for seventeen seconds?",
    "Rain stops falling and hangs in the air.",
    "Loose objects lift off the ground, one by one.",
    "Earth's surface pulls about 9.8 metres per second, every second.",
    "Then it's your turn. You lift off the ground.",
    "Gravity returns, and everything drops at once.",
    "Would you float or fall? Tell me below.",
]
START = [0.35, 3.7, 6.5, 9.3, 13.8, 18.1, 22.5]  # v2: off at 1.5 s, lift-off 14 s, gravity back 18.5 s (17 s off), land 22 s, question 22.5 s
MUSIC = ("Mesmerizing Galaxy Loop.mp3", 0.0)
EV = [("bass-sub-drop-medium", 1.5, 0.6),
      ("shimmer-long-soft", 2.0, 0.35), ("shimmer-long-soft", 4.0, 0.3), ("shimmer-long-soft", 6.0, 0.3), ("shimmer-long-soft", 8.0, 0.3),
      ("pop-large-in", 14.0, 0.6), ("faller-2s-strong", 18.5, 0.5), ("impact-heavy-hard", 22.0, 0.6)]

_, T, D, _, _ = engine.build_voice(LINES, [0.3] * 7)
G = [START[i + 1] - START[i] - D[i] for i in range(6)] + [0.5]
assert min(G) > 0.15, ("a voice line is too long for its slot", [round(g, 2) for g in G])
voice, T, D, W, total = engine.build_voice(LINES, G)
assert all(abs(a - b) < 0.01 for a, b in zip(T, START)), (T, START)

# captions: groups of 2-4 words, each shown until the next group (or a short tail)
chunks = []
for w in W:
    for s in engine.chunk_words(w, max_words=99, max_chars=999):  # one group per sentence
        k = -(-len(s) // 4)  # ceil(n/4) groups of near-equal size (2-4 words)
        i = 0
        for j in range(k):
            n = len(s) // k + (j < len(s) % k)
            ch = s[i:i + n]; i += n
            chunks.append({"w": [x[0] for x in ch], "t0": ch[0][1], "t1": ch[-1][2] + 0.25})
for a, b in zip(chunks, chunks[1:]):
    if b["t0"] - a["t1"] < 0.3:
        a["t1"] = b["t0"]
tell = next(x[1] for x in W[6] if x[0].lower().startswith("tell"))
json.dump({"chunks": chunks, "q0": T[6], "tell0": tell}, open("../../../remotion/src/gravity/captions_v2.json", "w"))

words = sum(len(l.split()) for l in LINES)
span = T[-1] + D[-1] - T[0]
print("T", [round(x, 2) for x in T], "D", [round(x, 2) for x in D])
print("words", words, "voice span s", round(span, 2), "wpm", round(words / (span / 60)), "| 6 script lines:", sum(len(l.split()) for l in LINES[:6]))

engine.real_mix(voice, MUSIC[0], MUSIC[1], EV, 27.0, "raw_v2.wav", music_gain="auto", duck=0.55)
# music gain actually applied (same formula as real_mix, for the report)
v = np.zeros(int(27.0 * engine.SR), dtype=np.float32); v[:len(voice)] = voice[:len(v)]
m = engine._load_audio(MUSIC[0])[:len(v)]
print("music_gain", round(float(np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2))) * 10 ** (-12 / 20) / float(np.sqrt(np.mean(m ** 2))), 3))
if len(sys.argv) > 1 and sys.argv[1] == "final":
    engine.finish("silent_v2.mp4", "raw_v2.wav", "gravity_off_v2.mp4")
