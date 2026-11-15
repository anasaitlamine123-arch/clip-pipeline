Verdict : REFAIRE

FAIL 1 : texte hors zone sûre (x > 940). Mesure : « VANISHED? » du titre va jusqu'à x ≈ 955 px. Instant : 0,1 s.
FAIL 2 : chiffre affiché ≠ script. Mesure : jauge « 12.5 kPa » à l'écran, script et brief 6,3 kPa. Instant : 12,98 s (valeur en cours de descente, la légende dit « ABOUT »).
Signal : aucune coupe détectée sur 26 s (rythme estimé ; hook sans coupe, pas de plan figé > 2 s mesuré).
Mesuré OK : qa.py RESULT PASS (-14,0 LUFS, TP -4,0 dBFS, 0 écrêtage), volume par tranche de 5 s dans ±0,4 dB, fin avec « COMMENT BELOW ».
Écart brief : durée 26,0 s (cible 25 s) ; brief pointe air_final.mp4 alors que le fichier est air_v2.mp4 ; style bandeau blanc en haut non vu.
Non mesuré : synchro voix/sous-titres (pas de temps de mots), son (non écouté).

## Pour le producteur
1. Titre, 0,1 s : réduire « WHAT IF ALL THE AIR VANISHED? » pour que tout reste à x ≤ 940.
2. Jauge, 12,9 s : n'afficher « 6.3 kPa » qu'à la fin de la descente, ou masquer la valeur intermédiaire pendant la légende (scène : ligne 274).
3. Facultatif : ramener la durée à 25 s et mettre à jour le chemin mp4 dans le brief.
