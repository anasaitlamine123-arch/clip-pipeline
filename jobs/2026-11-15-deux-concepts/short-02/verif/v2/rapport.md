Verdict : REFAIRE

Notes lues : oui. qa.py : RESULT PASS (11 contrôles). Mesures : -14,3 LUFS, true peak -3,8 dBFS, 0 écrêtage, 0 coupe détectée.

FAIL 1 (cohérence « seventeen ») : la voix dit « Gravity returns » à 18,1 s (captions_v2.json), soit une coupure off de 1,9 s à 18,1 s = 16,2 s. Le brief place le bruitage faller-2s-strong à 20 s : 1,9 s d'écart avec la voix. Aucune mesure directe du son dans le MP4 : écart issu du fichier de sous-titres et du brief. Correction : aligner le retour de gravité (voix et bruitage) sur 17 s exactes après la coupure, ou corriger le mot à « sixteen » si la coupure reste à 16,2 s.

FAIL 2 (durée) : 27,0 s rendus pour 30 s cibles au brief (écart -3 s). Correction : soit rallonger la carte finale d'environ 3 s, soit noter l'écart au brief.

Écart mesuré (non bloquant) : tranche 25-27 s à -24,4 dB, soit 6,8 dB sous la moyenne (-17,6 à -16,5 dB sur les autres tranches). Correction : remonter le volume de la chute finale ou de la musique.

Images (0,1 / 2,0 / 14,0 / 18,5 / 22,0 / 26,0 s) : texte lisible, x ≤ 940 et bas ≤ 1600 partout. Titre « WHAT IF GRAVITY OFF » lisible dès 0,1 s (hook OK). Pas de chevauchement. Pas de sous-titre à 22,0 s (intervalle normal, la voix reprend à 22,5 s).

Revue du code (ponytail-review) : non lancée dans cette passe (demande limitée au MP4).
Non mesuré : synchro voix/sous-titres (pas de temps de mots mesurés), musique, bruitages, qualité sonore. Le fichier de scène n'est pas identifié de façon sûre : le brief cite GravityOff.jsx, il existe aussi GravityOff_v2.jsx.

## Pour le producteur
1. Cohérence « seventeen » (voix 18,1 s, bruitage 20 s au brief) : aligner retour de gravité et bruitage sur la même seconde, à 17 s après la coupure ; vérifier sur une planche d'images.
2. Durée 27,0 s pour 30 s cibles : rallonger la fin de 3 s ou acter l'écart au brief.
3. Tranche 25-27 s à -24,4 dB (6,8 dB sous la moyenne) : relever le volume de la chute finale.
