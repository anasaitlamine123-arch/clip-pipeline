Notes lues : oui

Verdict : REFAIRE

FAIL 1 : texte « 10 meters » absent de l'image (brief : mot en surbrillance cyan, script ligne 4). Mesure : aux 11,2 s seul « BUT THEY ARE ONLY ABOUT » est affiché, et à 13,0 s « BILLIONS / THEY ARE MADE ». Aucun « 10 METERS » vu. Fenêtre à vérifier : 11,3 à 12,9 s.

Contrôle mesuré (qa.py, voir qa_v2.txt) : RESULT PASS, 13 contrôles sur 13. −14,0 LUFS, true peak −4,0 dBFS, aucun silence > 0,8 s, aucun bruitage interdit, scène s_saturn_rings_02_v2.py.
Non mesuré : synchro voix/sous-titres (pas de temps de mots), rythme (cuts_s vide : compteur sous-compté, la planche montre un changement toutes les 2 s environ).
Volume : tranche 20-21,5 s à −20,3 dB, moyenne −17,3 dB, écart 3,0 dB (seuil 3 dB). Limite : signalé, à écouter (fin qui s'éteint probablement).
Images OK : 5,0 s (« 270,000 KM », lisible, x ≤ 940) ; 19,9 s (« LOOK UP OR HIDE? / COMMENT BELOW », appel à commenter présent, bas ≤ 1600) ; hook 0-2 s lisible sur la planche.
Images : 18,0 s « WOULD YOU LOOK UP, » en gris pendant un fondu, lisibilité faible (non bloquant).
Brief : durée 21,5 s pour 22 s visées (ok), badge WHAT IF? présent, police OK, ordre des idées respecté sauf « 10 meters ».
Non fait ici : revue de code ponytail-review sur la scène.
Non écouté : musique, bruitages, voix.

## Pour le producteur
1. Critère « surbrillance cyan du brief » (« 10 meters ») : absent à 11,2 s et 13,0 s. Correction : afficher « 10 METERS » en cyan sur la phrase 4 (fenêtre 11,3 à 12,9 s, à caler sur le mot dit) puis vérifier une image à 12,0 s. Ne rien réécrire d'autre.
