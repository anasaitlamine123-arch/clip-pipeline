Verdict : REFAIRE
FAIL cadre : flèche jaune de la pièce à x ≈ 942 px (limite 940) à 12,98 s (image du milieu).
Hook OK : titre « DROP A COIN FROM THE ISS » lisible à 0,1 s et 2,0 s. Fin OK : « COMMENT BELOW » à 25,37 s.
qa.py : RESULT PASS (-14,5 LUFS, pic -3,8 dBFS, 0 écrêtage ; volume par tranche de 5 s à ±0,5 dB de la moyenne).
Rythme (estimé) : cuts_s vide sur 26 s, aucune coupe franche dans le hook ; les textes changent à 2,0 s et 6,5 s.
Synchro voix/sous-titres : non mesurée (temps de mots non fournis).
Brief : livré iss_v2.mp4 (brief : iss_final.mp4) ; scène v2 (brief : s_iss_coin_03.py) ; 26,0 s (cible 25 s) ; mot « SIDEWAYS » en jaune non vu sur les 4 images.
Revue du code (ponytail-review) : aucun bug grave ; lean -2 lignes (lerp inutilisé l.43, vdur l.309) ; musique relative au dossier courant (l.292, l.304).

## Pour le producteur
1. Cadre à 12,98 s, flèche de la pièce : whatif/s_iss_coin_03_v2.py l.261, remplacer `110 * p` par `96 * p` ; la pointe passe sous 940 px. Relancer le rendu puis qa.py.
2. Facultatif (signal, non bloquant) : aucune coupe franche sur 26 s ; le hook reste sur le même plan. Ajouter une coupe ou un zoom visible vers 2,5 s si voulu.

Ce qui reste à écouter : voix, musique, bruitages (faller, tone-ding, time-clock), synchro voix/sous-titres.
