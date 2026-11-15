Verdict : REFAIRE

Notes lues : oui
- qa.py : RESULT PASS (1080x1920, H.264, AAC 48 kHz, -14,2 LUFS, true peak -4,0 dBFS, 0 silence > 0,8 s, première image non noire).
- mesures.py : clipped_samples 0, peak -3,99 dB, cuts_s vide (compteur de coupes peu fiable, non retenu).
- Images : hook 0,1 s et 2,0 s lisibles, milieu 10,58 s propre, fin 20,57 s avec « WOULD YOU NOTICE? COMMENT BELOW ». Rien à x > 940 ni en bas.
- FAIL 1 (brief, compteur) : 0 µT absent des images lues (fin 20,57 s sans compteur) et 40 µT non vu sur la planche (50 puis 25 seulement). Brief : 50 > 40 > 25 > 0, au moins 3 valeurs avant 15 s. Le code (whatif/s_magnetic_field_03.py, ligne 205) prévoit les 4 valeurs ; à confirmer sur les images 6 à 19 s.
- FAIL 2 (brief, durée) : 21,2 s pour 22 s visées (écart de 0,8 s).
- Signalé (son, mesuré) : tranche 20-21,2 s à -24,3 dB contre une moyenne d'environ -17 dB (7 dB sous). Fin en creux, à écouter.
- Non mesuré : synchro voix/sous-titres (pas de temps de mots fournis), musique et bruitages (non écoutés).
- Revue de code (ponytail-review) : pas de constat grave dans la scène.

## Pour le producteur
1. Compteur, 6 à 19 s : afficher 40 µT et 0 µT aux instants prévus (ligne 205 de la scène), puis contrôler les images 6, 9, 12, 15, 18 s. Ne pas passer 50 → 25 sans 40.
2. Durée : allonger d'environ 0,8 s pour atteindre 22 s (pause avant « Comment below », sans nouveau plan fixe > 1,5 s).
