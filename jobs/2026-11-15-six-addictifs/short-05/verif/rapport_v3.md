Verdict : REFAIRE

FAIL 1 (compteur fige) : 1 235 km/h identique a 9,0 s, 10,0 s et 10,5 s, soit fige au moins 1,5 s (probablement depuis la coupe a 8,73 s). Le compteur ne bouge plus jusqu'a 11,0 s.
FAIL 2 (valeur contraire a la voix) : a 11,0 s la voix et le sous-titre disent "about 767 miles" et le titre affiche "= 767 MPH", mais le compteur lit 59 MPH ; a 11,5 s il lit 447 MPH. Le 767 n'est atteint qu'entre 12,5 et 13 s.
Passe : qa.py RESULT PASS (13 controles, -14,2 LUFS, true peak -3,6 dBFS, 0 ecretage). Titre du hook lisible a 0,1 s et 2,0 s, bord droit estime vers x 930 (<= 940). Fin avec la question "Could you outrun your own voice?" a 20,9 s.
Compteur qui change entre 9 et 13 s : oui (1 235 -> 59 -> 447 -> 767), mais le gel de 9 a 10,5 s est trop long.
Rythme : une coupe mesuree a 8,73 s seulement ; plus de 3 s sans coupe dans le hook : non (hook sans coupe, 0 a 8,7 s = 8,7 s, signale).
Synchro voix/sous-titres : non mesuree. Son : non ecoute.

## Pour le producteur
1. Compteur, 9,0 a 10,5 s : le 1 235 km/h reste affiche environ 1,5 s ou plus. Correction : faire defiler le compteur des le debut du plan (ou couper net a 9,0 s) pour qu'il ne reste pas immobile plus de 1,5 s.
2. Bascule km/h vers MPH, 10,9 a 11,0 s : le compteur repart de 59 MPH au lieu de partir d'une valeur coherente. Correction : soit un defilement continu, soit un saut net vers la valeur de conversion.
3. Titre "= 767 MPH" et voix "about 767 miles", 11,0 a 12,5 s : le compteur n'a pas encore atteint 767 (59 puis 447 MPH). Correction : faire arriver le compteur a 767 avant la fin de la phrase "about 767 miles" (environ 11,0 s), ou retarder le titre "= 767 MPH" jusqu'a ce que le compteur ait fini.
