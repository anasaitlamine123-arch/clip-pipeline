# Verification short-03 v2 (What if Earth lost its magnetic field?)

Notes lues : oui
Verdict : REFAIRE

- FAIL compteur (brief : 50 → 40 → 25 → 0, au moins 3 valeurs avant 15 s) : 40 µT n'apparaît jamais. Images 6, 9, 12 s = 50 µT ; 15 s = 25 µT. Planche : 50, puis 25, puis 0. Avant 15 s : 2 valeurs seulement.
- FAIL compteur (0 µT attendu visible) : à 18 s l'image montre « MARS » sans compteur. La planche montre 0 µT vers 17 s (« MARS MIGHT HAVE LOST ») : instant exact à confirmer.
- OK qa.py : RESULT PASS, 13/13. Durée 22,0 s ; −14,2 LUFS ; true peak −3,9 dBFS ; 0 échantillon écrêté ; 0 coupe détectée (cuts_s vide, compteur de coupes non fiable).
- OK hook : titre « WHAT IF EARTH LOST ITS FIELD? » lisible à 0,1 s et avant 2,0 s.
- OK fin : « WOULD YOU NOTICE? COMMENT BELOW » à 21,4 s.
- OK libellé « ILLUSTRATIVE, NOT A FORECAST » présent sur le compteur.
- Non mesuré : synchro voix/sous-titres (pas de temps de mots). Son non écouté.

## Pour le producteur
1. Compteur, 40 µT manquant : ajouter la valeur 40 entre 50 et 25, par exemple 50 jusqu'à 4 s, 40 de 4 à 8 s, 25 de 8 à 12 s.
2. Compteur, 25 → 0 : garder 0 µT lisible à 18 s (aujourd'hui « MARS » seul à cet instant) ; 0 µT de 16 à 19 s au moins.
3. Compteur : vérifier à 6, 9, 12, 15 et 18 s que la valeur affichée est celle du tableau (50, 40, 25, 25, 0).

Rends : Verdict REFAIRE. Rapport : jobs/2026-11-15-six-addictifs/short-03/verif/rapport_v2.md ; contrôle : jobs/2026-11-15-six-addictifs/short-03/verif/qa_v2.txt (images : verif/counter_v2/, verif/frames_v2/). Non écouté : son et synchro.
