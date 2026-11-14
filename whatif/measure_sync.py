"""Synchro exacte, sans ecoute ni energie audio : on lit les temps du moteur (WORDS, ev).
Usage: python measure_sync.py [<mp4>] <scene.py>  (depuis jobs/<job>/short-NN ; le mp4 n'est pas lu)
Ecrit verif/timing.json et verif/sync.txt ; code de sortie 1 s'il y a un ecart."""
import sys, os, json, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import phrase_chunks

TOL, PAIR, PER_WORD = 0.10, 0.20, 0.25  # tenu <= 0,10 s ; paire < 0,2 s ; groupe < 0,25 s/mot = trop rapide
scene = os.path.abspath(sys.argv[-1])
spec = importlib.util.spec_from_file_location("scene", scene)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
r = m.build()
ev, total = r[3], r[4]
# build() varie selon les scenes : WORDS = le premier element apres `total` qui est une liste de lignes de (mot, t0, t1)
WORDS = next((x for x in r[5:] if x and isinstance(x[0], list) and x[0] and isinstance(x[0][0][0], str)), None)
if WORDS is None:
    sys.exit("ECART : build() ne renvoie pas WORDS, synchro non verifiable")

# instants de reference : debut de chaque mot, fin de chaque ligne (coupe/phrase)
anchors = sorted({t0 for ln in WORDS for _, t0, _ in ln} | {ln[-1][2] for ln in WORDS})
sfx = []
for sid, t, _g in sorted(ev, key=lambda e: e[1]):
    a = min(anchors, key=lambda x: abs(x - t))
    sfx.append({"sfx": sid, "t": round(t, 3), "ref": round(a, 3), "ecart": round(t - a, 3), "tenu": abs(t - a) <= TOL})
pairs = [{"a": x["sfx"], "b": y["sfx"], "dt": round(y["t"] - x["t"], 3)}
         for x, y in zip(sfx, sfx[1:]) if y["t"] - x["t"] < PAIR]
fast = []
for ln in WORDS:
    for g in phrase_chunks(ln):
        d = g[-1][2] - g[0][1]
        if d / len(g) < PER_WORD:
            fast.append({"groupe": " ".join(w[0] for w in g), "t": round(g[0][1], 3), "s_par_mot": round(d / len(g), 3)})
words = [w for ln in WORDS for w in ln]
voice = []
for s in range(0, int(total // 5) + 1):
    a, b = s * 5, min((s + 1) * 5, total)
    voice.append({"tranche": f"{a}-{b:g}", "voix_s": round(sum(max(0, min(t1, b) - max(t0, a)) for _, t0, t1 in words), 2)})

bad = [x for x in sfx if not x["tenu"]]
res = {"mots": len(words), "bruitages": sfx, "paires_rapprochees": pairs, "sous_titres_trop_rapides": fast,
       "voix_par_5s": voice, "ok": not (bad or pairs or fast)}
os.makedirs("verif", exist_ok=True)
json.dump(res, open("verif/timing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
out = ["SYNCHRO EXACTE (temps du moteur, pas une ecoute)",
       f"BRUITAGES : {len(sfx) - len(bad)}/{len(sfx)} a <= {TOL:.2f} s d'un mot ou d'une coupe"]
out += [f"  {x['sfx']} @ {x['t']:.2f} -> ecart {x['ecart']:+.2f} s : {'tenu' if x['tenu'] else 'ECART'}" for x in sfx]
out.append(f"PAIRES < {PAIR} s : " + (", ".join(f"{p['a']}+{p['b']} ({p['dt']} s)" for p in pairs) or "aucune"))
out.append(f"SOUS-TITRES < {PER_WORD} s/mot : " + (", ".join(f"'{f['groupe']}' @ {f['t']}" for f in fast) or "aucun"))
out.append("VOIX PAR 5 s : " + ", ".join(f"{v['tranche']} = {v['voix_s']} s" for v in voice))
out.append("Limite : coupes = fins de lignes ; les temps de mots sont ceux du moteur (repartition par longueur), "
           "pas ceux de la voix reelle. Ne remplace pas l'ecoute.")
out.append("RESULTAT : " + ("OK" if res["ok"] else "ECART"))
txt = "\n".join(out)
open("verif/sync.txt", "w", encoding="utf-8").write(txt + "\n")
print(txt)
sys.exit(0 if res["ok"] else 1)
