"""Ocean drain: voice + captions timing (narr.json for the Remotion scene), then the final mix.
python mix.py        -> voice + narr.json only
python mix.py mix    -> also mux with ../../../remotion/out/ocean/silent.mp4 into ocean_drain.mp4"""
import sys, json, wave
sys.path.insert(0, "../../../whatif")
import engine
engine.TEMPO = 1.1
LINES = [
    "What if the ocean drained in one night?",
    "By morning, you could walk across the seafloor.",
    "The average ocean is about 3.7 kilometers deep.",
    "Keep walking, and the depth counter starts climbing.",
    "The deepest trench, the Mariana, is about 11 kilometers down.",
    "Would you dare walk to the bottom?",
]
STARTS = [0.35, 3.8, 8.4, 13.4, 18.4, 24.4]  # chosen so the sfx moments of the brief land on the words
V = engine.VOICE
_, _, D, _, _ = engine.build_voice(LINES, [0.5] * 6, voice=V)
G = [STARTS[i + 1] - (STARTS[i] + D[i]) for i in range(5)] + [3.0]
assert min(G) > 0.3, G
voice, T, D, W, total = engine.build_voice(LINES, G, voice=V)
chunks = [{"t0": c[0][1], "t1": c[-1][2], "words": [{"w": w, "t0": a, "t1": b} for w, a, b in c]}
          for i in range(len(LINES)) for c in engine.phrase_chunks(W[i], max_words=4, max_chars=22)]
w11 = next(a for w, a, b in W[4] if w == "11")
json.dump({"chunks": chunks, "starts": T, "durs": D, "finalT": T[5] - 0.1, "t11": w11},
          open("../../../remotion/src/ocean/narr.json", "w"), indent=1)
words = sum(len(l.split()) for l in LINES)
span = T[-1] + D[-1] - T[0]
print("T", [round(x, 2) for x in T], "D", [round(x, 2) for x in D], "11 at", round(w11, 2))
print("words", words, "voice span s", round(span, 2), "wpm", round(words / (span / 60)))

if len(sys.argv) > 1 and sys.argv[1] == "mix":
    EV = [("bass-rumble-long", 0.0, 0.5), ("whoosh-medium-medium", 6.0, 0.5),
          ("tone-ding-high", 16.0, 0.4), ("impact-deep-hard", w11, 0.6)]
    engine.real_mix(voice, "Dark Fog.mp3", 0.0, EV, 30.0, "raw.wav", music_gain="auto", duck=0.55)
    engine.finish("../../../remotion/out/ocean/silent.mp4", "raw.wav", "ocean_drain.mp4")
