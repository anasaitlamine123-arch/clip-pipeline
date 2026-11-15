# Vérification short-05 v8 (son non écouté)

Verdict : REFAIRE

## FAIL
- « 767 » visible trop tôt : à 11,90 s (frame fresh_t11_9s.png) le compteur affiche déjà 767 MPH et le titre « IN MPH » est en fondu. Règle : 767 seulement à partir de 11,91 s. Écart : environ 1 image (0,01 s). Le texte à 11,8 s affiche 755.

## Contrôles OK
- qa.py : RESULT PASS (−14,2 LUFS, vrai pic −3,8 dBFS, 0 écrêtage, format et fps OK).
- Sous-titres 10,7 / 10,8 / 10,9 / 11,02 / 11,2 / 11,4 / 11,6 / 11,8 / 11,9 s : aucun bandeau de sous-titres visible en bas (seule la piste rouge).
- Zone : tous les textes sont à x ≤ 940 et y ≤ 1600 sur ces images. Pas de chevauchement ni mot coupé.
- Unités : vitesse en MPH seule (aucun km/h visible), distance en M seule. Cohérent avec la note de la scène (767 mph = 343 m/s).
- Coupes : écart maximal 3,73 s (dernière coupe 18,27 s à la fin 22,03 s). Pas plus de 4 s.
- Volume par tranche de 5 s : −17,1 à −17,6 dB, dernière tranche −19,2 dB (1,3 dB sous la moyenne, sous le seuil de 3 dB).

## Non mesuré / non vérifié
- Son : non écouté. Synchro voix/sous-titres : non mesurée (pas de temps de mots fournis).
- Hook (titre avant 2,0 s) et image de fin : non contrôlés dans cette passe.

## Pour le producteur
1. Compteur 767 : dans whatif/s_sound_speed_05_v8.py, retarder l'affichage de « 767 » et du titre « = 767 MPH » pour qu'il n'apparaisse qu'à partir de 11,91 s (ou 11,93 s comme la ligne 80 le prévoit). Vérifier avec un extrait à 11,90 s : le compteur doit encore afficher 755 ou moins.
