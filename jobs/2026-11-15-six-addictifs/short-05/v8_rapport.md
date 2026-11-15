# Short 05, v8

Le son n'est pas écouté ; tout est mesuré ou lu sur les images.

## Fichiers
- Scène : C:/Users/Anas Ait Lamine/clip-pipeline/whatif/s_sound_speed_05_v8.py (copie de v7, v7 intacte)
- MP4 : C:/Users/Anas Ait Lamine/clip-pipeline/jobs/2026-11-15-six-addictifs/short-05/v8.mp4 (22,0 s, rien dans renders/)
- Sorties : short-05/v8_qa.txt, v8_mesures.json, v8_mesures/, v8_frames/ (bands.png = bandeau des sous-titres de 10,7 à 12,0 s, t_11.02.png, t_16.5.png)

## Changement (un seul)
`if i < 6` devient `if i < 5` : la ligne 6 (« Your own voice moves that fast too. ») n'est plus sous-titrée. Le titre « YOUR VOICE / MOVES THAT FAST » reste à l'écran à sa place.

## qa.py : RESULT: PASS (13 contrôles)
-14,2 LUFS, true peak -3,8 dBFS, plus long plan fixe 0,0 s. mesures.py : 22,03 s, 0 écrêtage, mêmes coupes qu'en v7 (2,5 / 4,0 / 6,13 / 8,97 / 10,4 / 13,73 / 16,0 / 18,27 s).

## Contrôle des sous-titres
- 11,02 s : aucun sous-titre, on lit 292 MPH, « 30 M IN 0.6 S », titre « IN MPH ».
- Bandeau y 1260 à 1680 relevé à 10,7 / 10,8 / 10,9 / 11,02 / 11,2 / 11,4 / 11,6 / 11,8 / 11,9 s : vide. « THAT IS ABOUT 767 MILES » apparaît à 12,0 s (début voulu à 11,93 s).
- À noter : la v7 n'avait déjà aucun sous-titre à 11,02 sur mon image. « YOUR OWN VOICE MOVES » apparaissait vers 16 à 18 s, pas à 11 s. Il n'y a donc plus de sous-titre sur toute la ligne 6 (16 à 18,2 s environ), et c'est ce qui disparaît en v8.

## Chiffre corrigé
16,52 s : « 1 844 M IN 6.1 S » (lu sur f_16.52.png de v8_mesures ; l'image extraite à 16,5 s dit 1 833 M, écart de 0,02 s). v7_rapport.md corrigé.
