Notes lues : oui
Verdict : REFAIRE
- FAIL titre hors zone de sécurité : « SPEED OF SOUND? » (hook) va jusqu'à x ≈ 990 à 0,1 s et x ≈ 972 à 2,0 s (limite x ≤ 940). Vu sur frames/f_00.10.png et f_02.00.png ; qa.py ne contrôle pas ce critère.
- qa.py RESULT: PASS (11 contrôles) : 1080x1920, 30 i/s, H.264, 22,0 s, AAC 48 kHz stéréo, −14,2 LUFS, true peak −3,9 dBFS, aucun silence > 0,8 s, aucun bruitage interdit.
- Mesures : clipped_samples = 0 ; volume par 5 s entre −17,2 et −19,1 dB (dernière tranche −1,3 dB sous la moyenne, sous le seuil de 3 dB).
- Rythme : cuts_s ne donne qu'une coupe à 8,7 s : plus de 3 s sans coupe dans le hook (compteur sous-compté, voir lecons.md). Signalé, non bloquant.
- Fin : « COMMENT BELOW » à y ≈ 1490 et question présente : OK. Hook : titre lisible à 0,1 s et 2,0 s, première image non vide : OK.
- Brief : durée 22,0 s pour 22 s visées, badge WHAT IF?, valeurs du compteur 0 / 94 / 605 / 1 235 km/h, conversion 767 mph : conformes.
- Non mesuré : synchro voix/sous-titres (pas de temps de mots), musique et bruitages (non écoutés).
- Revue du code (étape 7) : non faite dans ce passage.
Pour le producteur
1. Titre du hook (« RUN AT THE / SPEED OF SOUND? »), frames 0,1 s et 2,0 s : réduire la taille de police pour que la ligne la plus large tienne à x ≤ 940 (environ −6 % à −7 %, ou couper en trois lignes), puis rendre en v2.
Frames : jobs\2026-11-15-six-addictifs\short-05\verif\frames ; mesures : jobs\2026-11-15-six-addictifs\short-05\verif\mesures.json
