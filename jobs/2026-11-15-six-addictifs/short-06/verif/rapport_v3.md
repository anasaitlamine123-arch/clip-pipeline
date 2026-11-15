# Vérification short-06 v3 (What if you touched a lightning bolt?)

Verdict : REFAIRE

Mesures (qa.py, RESULT: PASS, 12 contrôles) : 1080x1920, 30 i/s, H.264, 22,0 s, AAC 48 kHz stéréo, -14,6 LUFS, true peak -3,9 dBFS, 0 échantillon écrêté, aucun silence > 0,8 s, plus long plan fixe 0,8 s.

Points à refaire :
1. Hook 0,1 s : « LIGHTNING? » dépasse x 940 (bord droit du ? vers x 955, mesure visuelle). Correction : réduire le titre ou le décaler pour que x ≤ 940.
2. Compteur avant 15 s : 30 000 K vu à 11,02 s. 300 K, 5 800 K et 15 000 K NON confirmés sur les 4 images lues (0,1 ; 11,02 ; 15,0 ; 21,43 s). Correction : vérifier sur des images à 1 s, 5,5 s et 13 s que chaque valeur est présente et lisible.
3. Fin 21,43 s : reste de texte flou sous « DARE? » (possible chevauchement avec « WOULD YOU »). À vérifier sur une image agrandie avant de corriger.

Rythme : coupes à 2,2 / 4,2 / 6,6 / 9,1 / 11,5 / 13,9 / 17,8 / 19,5 / 20,1 / 20,7 s. Écart max sans coupe : 3,9 s (13,9 → 17,8 s), sous 4 s mais proche. Pas de plan fixe > 1,5 s.

Zone : aucun texte ni cadran en bas (y > 1600) sur les images lues ; cadran « 30,000 K » à x 570-895 : OK.

Son : niveau, true peak et écrêtage mesurés. Volume par tranche de 5 s : écart max 1,8 dB (tranche 20 s), sous 3 dB. Son NON écouté : rien dit sur voix, musique ou bruitages.

Synchro voix/sous-titres : non mesuré (temps de mots non fournis).

## Pour le producteur
1. Hook 0,1 s : titre « LIGHTNING? » dépasse x 940 (≈ x 955). Corriger : x ≤ 940.
2. Compteur avant 15 s : 300 K, 5 800 K, 15 000 K non confirmés. Vérifier ou rendre lisibles.
3. Fin 21,43 s : texte résiduel sous « DARE? ». Vérifier, corriger si confirmé.
