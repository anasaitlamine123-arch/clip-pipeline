Verdict : PASS

Notes lues : oui. qa.py (scène remotion/src/ocean/OceanDrain.jsx) : RESULT: PASS, -14,7 LUFS, pic -3,9 dBTP, 0 écrêtage.
Compteur (images 6,0 / 12,0 / 15,0 / 18,45 / 19,5 / 25,0 / 29,4 s) : 220, 1 836, 2 692, 4 565 (DEEP OCEAN), 7 061 (MARIANA TRENCH), 10 935, 10 935 m. Monotone, jamais de libellé ENTERING/AVERAGE, DEEP OCEAN seulement sous 6 000 m.
Fin à 29,4 s : « COMMENT BELOW. » bas ≈ 1 585 px (< 1 600), texte max x ≈ 828 (< 940). Hook « OCEAN DRAINED » lisible à 0,1 s.
Son (mesuré, non écouté) : tranche 25-30 s à -20,9 dB, soit 3,2 dB sous la moyenne (-17,7 dB) : signalé, pas FAIL.
Rythme : cuts_s vide (caméra continue, aucune coupe détectée dans le hook) : signalé, non mesuré comme FAIL.
Synchro voix/sous-titres : non mesurée (pas de temps de mots).
Écart de source : OceanDrain.jsx contient « DESCENDING », « AVERAGE OCEAN DEPTH », « ENTERING THE TRENCH » (interdits). Les libellés de v4 correspondent à OceanDrain_v2.jsx (ligne 275). Le producteur doit confirmer la source de v4 avant tout nouveau rendu.

## Pour le producteur
1. Source : remotion/src/ocean/OceanDrain.jsx, lignes 275-276. Ne pas rendre depuis ce fichier. Garder la logique de OceanDrain_v2.jsx (SHORELINE, DEPTH, DEEP OCEAN < 6 000 m, MARIANA TRENCH) ou la corriger pour retirer AVERAGE et ENTERING ; un seul fichier de scène à garder (décision de l'utilisateur pour la suppression).
2. Son 25-30 s : remonter la fin de 2 à 3 dB si la fin doit porter la voix (mesure, non écouté).
