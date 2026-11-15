import sys, os, numpy as np
sys.path.insert(0, "../../../whatif")
import engine
engine.TEMPO = 1.1
LINES = [
    "What if time stopped... but you weren't alone?",
    "Rain hangs in the air. Nobody moves. You can still breathe.",
    "Then you see him. Across the street. He just took a step.",
    "You run. The city stays frozen.",
    "His footsteps get faster.",
    "You turn the corner. He's already there.",
    "Would you have run?",  # added: brief asks for it, spoken at 26.0 s under the final card
]
G = [0.5, 0.4, 0.5, 0.5, 0.4, 0.5, 0.5]
V = "en-US-AndrewMultilingualNeural"
voice, T, D, W, total = engine.build_voice(LINES, G, voice=V)
G[5] = 26.0 - (T[5] + D[5])  # line 7 starts at 26.0 s
voice, T, D, W, total = engine.build_voice(LINES, G, voice=V)
print("T", [round(x, 2) for x in T], "D", [round(x, 2) for x in D])
words = sum(len(l.split()) for l in LINES)
print("words", words, "voice span s", round(T[-1] + D[-1] - T[0], 2), "wpm", round(words / ((T[-1] + D[-1] - T[0]) / 60)))
EV = [("time-clock", 0.0, 0.5), ("shimmer-long-soft", 1.0, 0.5), ("tone-ding-high", 13.0, 0.4),
      ("whoosh-fast-hard", 14.6, 0.5), ("impact-heavy-hard", 23.9, 0.6), ("bass-sub-drop-medium", 25.5, 0.6)]
engine.real_mix(voice, "Dark Fog.mp3", 0.0, EV, 30.0, "raw.wav", music_gain="auto", duck=0.55)
engine.finish("../../../remotion/out/timestop/silent_v3_r2.mp4", "raw.wav", "timestop_v3_r2.mp4")
