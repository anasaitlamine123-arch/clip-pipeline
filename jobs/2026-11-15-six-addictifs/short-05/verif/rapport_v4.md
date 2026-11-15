Verdict : REFAIRE

Notes lues : oui.
qa.py (v4.mp4) : RESULT: PASS (22,0 s, 1080x1920, -14,2 LUFS, -3,6 dBTP, 0 écrêtage). Mesures son : aucune tranche de 5 s à plus de 3 dB sous la moyenne. Son non écouté.

FAIL 1 : jauge figée à 767 MPH de 13,0 s à la fin (21,4 s). Mesure : valeur identique sur 13,0 / 16,5 / 21,4 s, soit environ 8 s sans changement (critère : palier max 1,5 s). Images : verif/frames/g_13.0.png, f_16.52.png, f_21.43.png.
FAIL 2 : jauge incohérente entre 10,5 s et 11,0 s. À 10,5 s : 1 097 KM/H (environ 682 mph). À 11,0 s : 980 MPH, puis 863 MPH à 11,5 s, puis 767 MPH à 13,0 s. Le titre du haut affiche encore « 1,235 KM/H » à 11,0 s. Aucune de ces valeurs MPH n'est dite par la voix à 11,0 s. Images : verif/frames/g_10.5.png, g_11.0.png, g_11.5.png.
FAIL 3 : sous-titre « THAT IS ABOUT 767 MILES » affiché dès 11,0 s (aussi à 11,5 s). La voix dit 767 à partir de 11,91 s : sous-titre en avance d'environ 0,9 s. Synchro voix/sous-titres : non mesurée au mot près (pas de temps de mots fournis), ce FAIL repose sur l'instant de 11,91 s donné dans la consigne.

Contrôles OK : première image non vide (0,1 s, titre lisible) ; hook lisible avant 2,0 s ; titre du hook à x ≤ 940 (environ 928 px, estimé à l'œil) ; fin avec question et « COMMENT BELOW » (21,4 s) ; rien en bas au-delà de y 1600 ; durée 22,0 s pour 22 s visées.
Limites : compteur de coupes = 1 seule coupe (8,7 s), donc « un changement toutes les 2 à 4 s » non confirmé par la mesure. Scène whatif/s_sound_speed_05.py : son code ne montre que l'affichage en KM/H ; la valeur MPH visible dans le MP4 n'y figure pas. Le MP4 ne correspond peut-être pas à cette scène : à vérifier.

## Pour le producteur
1. Jauge, 13,0 s à 21,4 s : la valeur ne doit pas rester à 767 pendant plus de 1,5 s. Correction : faire évoluer la jauge (valeur qui continue de bouger, ou une seule transition nette puis une évolution visible).
2. Jauge, 10,5 s à 13,0 s : une seule unité, en km/h, avec une descente continue de 1 097 à 767 mph convertie, sans saut. Retirer « 980 MPH », « 863 MPH » ; le titre « 1,235 KM/H » doit correspondre à la jauge à chaque instant.
3. Sous-titre « THAT IS ABOUT 767 MILES » : le faire apparaître à 11,91 s, pas avant.
4. Vérifier que la scène whatif/s_sound_speed_05.py produit bien le MP4 final (la version MPH n'apparaît pas dans le code lu) puis relancer qa.py et mesures.py.

Rends :
Verdict : REFAIRE (3 FAIL : jauge figée, jauge incohérente, sous-titre en avance).
Rapport : jobs/2026-11-15-six-addictifs/short-05/verif/rapport_v4.md ; contrôle mesuré : jobs/2026-11-15-six-addictifs/short-05/verif/qa.txt.
Reste à écouter : musique Chase, bruitages (tone-ding à 1 235, whoosh à la coupe) et synchro voix/sous-titres.
