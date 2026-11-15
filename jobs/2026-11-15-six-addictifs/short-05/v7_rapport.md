# Short 05 (vitesse du son), v7

Le son n'est pas écouté ; tout ce qui suit est mesuré ou lu sur les images.

## Fichiers
- Scène : C:/Users/Anas Ait Lamine/clip-pipeline/whatif/s_sound_speed_05_v7.py (copie de v6, v6 intacte)
- MP4 : C:/Users/Anas Ait Lamine/clip-pipeline/jobs/2026-11-15-six-addictifs/short-05/v7.mp4 (22,0 s, rien copié dans renders/)
- Images : short-05/v7_frames/ (t_0.1, t_2.5, t_4.0, t_10.4, t_10.5, t_11.02, t_16.5, t_21.0 ; planche montage.png ; check3.png = 16,05 / 18,3 / 10,4 s)
- qa : short-05/v7_qa.txt, v7_qa/sheet.png ; mesures : v7_mesures.json, v7_mesures/

## Changements
1. Distance : choix = remise à zéro du compteur à la bascule 10,4 s, puis croissance à la vitesse MPH affichée (intégrale exacte de la rampe, puis 343 m/s à 767 MPH). Avant 10,4 s, il reste cohérent avec km/h (343 m/s). Le temps du compteur repart de 0 aussi.
2. Bascule : montée MPH inchangée (0 puis continue, jamais de descente après). La grosse valeur passe de 1 235 KM/H à 0 MPH avec flash, titre « IN MPH » et jauge vide : lisible sur 10,4 s (0 MPH) et 10,5 s (10 MPH). Aucun retour arrière ensuite.
3. Coupes (flash + nouveau cadrage) : ajoutées à 2,5 s (T[1]), 8,97 s (arrivée du 1 235, pour casser l'écart 6,1 à 10,4 s qui faisait 4,3 s), 13,73 s, 16,0 s et 18,27 s. Détection ffmpeg : 2,5 / 4,0 / 6,13 / 8,97 / 10,4 / 13,73 / 16,0 / 18,27 s. Écarts max : 3,33 s (10,4 à 13,73) ; dernier plan 18,27 à 22,03 = 3,77 s. Rien au-dessus de 4 s. Bruitage whoosh-fast-hard (liste autorisée) ajouté à 16,0 et 18,27 s.
4. Chevauchement : « YOUR VOICE / MOVES THAT FAST » remontés à y = 262 / 362 (taille 112 / 100), « COULD YOU OUTRUN / YOUR OWN VOICE? » à y = 262 / 362 (taille 84 / 90). Sur les images à 16,05, 16,5, 18,3 et 21 s il reste un espace libre au-dessus de l'arc ; x dans 140 à 940, y <= 1600. Deux ajustements liés : l'effet de rebond des titres se fait autour de y = 330 (avant, autour du haut de l'écran, il poussait le texte vers le bas), et l'ancien titre disparaît 0,05 s après la coupe au lieu de 0,2 s, à 16,0 s (« SAME SPEED ») et à 18,27 s (« MOVES THAT FAST »), car il touchait l'arc pendant le flash.

## qa.py : RESULT: PASS (13 contrôles)
-14,2 LUFS, true peak -3,8 dBFS, AAC stéréo 48 kHz, plus long plan fixe 0,0 s, aucun bruitage interdit. mesures.py : 22,03 s, 0 échantillon écrêté, pic -3,95 dB.

## Valeurs lues sur les images
- 0,1 s : 0 KM/H, titre « RUN AT THE SPEED OF SOUND? » lisible.
- 2,5 s : 117 KM/H (flash de coupe). 4,0 s : 280 KM/H, « 343 M/S » (flash).
- 10,4 s : 0 MPH, « 0 M IN 0.0 S » (flash). 10,5 s : 10 MPH, « 0 M IN 0.1 S ».
- 11,02 s : 292 MPH, « 30 M IN 0.6 S ». Moyenne 50 m/s sur la rampe, la vitesse instantanée est 130 m/s : cohérent avec une accélération, plus d'écart avec 340 m/s.
- 16,52 s : 767 MPH, « 1 844 M IN 6.1 S » (corrigé ; mon extraction à 16,5 s lisait 1 833 M, écart de 0,02 s à 343 m/s). 21 s : 767 MPH, « 3 376 M IN 10.6 S » (soit 318 m/s en moyenne depuis la bascule, rampe comprise).

## Risques
- Le son n'a pas été écouté ; la synchro des coupes avec la voix est mesurée sur les images seulement.
- La remise à zéro de la jauge à 10,4 s reste un saut visible (voulu, annoncé par « IN MPH »).
