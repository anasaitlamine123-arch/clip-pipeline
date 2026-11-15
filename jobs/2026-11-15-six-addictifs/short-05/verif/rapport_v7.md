# Vérification short-05 v7

Verdict : REFAIRE

- FAIL sous-titre hors règle : « YOUR OWN VOICE MOVES » est affiché au bas de l'image à 11,02 s, alors que la règle est aucun sous-titre de 10,8 à 11,9 s. Cause : la ligne 5 « Your own voice moves that fast too. » est encore captionnée (`if i < 6` dans la scène).
- Qa.py : RESULT PASS (13 contrôles). mesures.py : 22,03 s, 0 écrêtage, pic -3,95 dB, coupes à 2,5 / 4,0 / 6,13 / 8,97 / 10,4 / 13,73 / 16,0 / 18,27 s, plus grand écart 3,77 s (OK).
- Distance et vitesse cohérentes : 10,5 s = 10 MPH / 0 M en 0,1 s ; 11,02 s = 292 MPH / 30 M en 0,6 s (accélération depuis l'arrêt, pas de contradiction) ; 16,52 s = 767 MPH / 1 844 M en 6,1 s (formule 343 m/s OK). Seule baisse : le saut voulu à 10,4 s.
- Textes : 0,1 s, 11,02 s et 16,52 s dans x ≤ 940 et y ≤ 1600 ; l'arc vert ne touche pas le titre à 16,5 s.
- Non vérifié : le son (non écouté), la synchro mot à mot (non mesurée), la fin 20,9 s (image non lue).

## Pour le producteur
1. Sous-titre à 10,8–11,9 s (image 11,02 s, « YOUR OWN VOICE MOVES ») : dans la scène, passer `if i < 6` à `if i < 5` pour retirer la ligne 5 des sous-titres (le titre « YOUR VOICE MOVES THAT FAST » la porte déjà). Relancer qa.py et contrôler 11,02 s.
2. Rapport du producteur : 16,5 s annoncé « 1 833 M » ; l'image affiche 1 844 M (la formule donne 1 840 M). Corriger le chiffre du rapport, pas la vidéo.
