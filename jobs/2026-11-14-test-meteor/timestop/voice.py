import sys, json, wave, numpy as np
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
]
GAPS = [0.5, 0.4, 0.5, 0.5, 0.4, 0.5]
voice, T, D, WORDS, total = engine.build_voice(LINES, GAPS, voice="en-US-AndrewMultilingualNeural")
SR = engine.SR
with wave.open("voice.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(voice, -1, 1) * 32767).astype(np.int16).tobytes())
json.dump({"T": [round(float(x), 3) for x in T], "D": [round(float(x), 3) for x in D],
           "total": round(float(total), 3),
           "words": [[(w, round(a, 3), round(b, 3)) for (w, a, b) in ws] for ws in WORDS]},
          open("timing.json", "w"), ensure_ascii=False, indent=1)
print("T", [round(x, 2) for x in T], "D", [round(x, 2) for x in D], "total", round(total, 2))
