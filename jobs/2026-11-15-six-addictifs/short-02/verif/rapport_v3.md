Verdict : REFAIRE

Notes lues : oui.
qa.py sur v3.mp4 : RESULT: PASS (13 contrôles, -14.0 LUFS, true peak -4.0 dBFS, 21.5 s, 1080x1920). Sortie : verif/qa.txt.
Mot "10 METERS" en cyan, images extraites :
- 11,5 s : PASS. Titre "ONLY 10 METERS" en cyan et "10 METERS THICK." en cyan en bas. Image : verif/v3_11.5s.png
- 12,0 s : PASS. Titre "10 METERS" en cyan et "10 METERS" cyan dans la ligne du bas. Image : verif/v3_12.0s.png
- 12,6 s : FAIL "10 METERS" absent. L'écran montre "BILLIONS" (gris, en fondu) et "THEY ARE MADE" ; le mot cyan a disparu entre 12,0 et 12,6 s. Image : verif/v3_12.6s.png

## Pour le producteur
1. Critère : "10 METERS" cyan visible à 12,6 s. Mesure : absent. Instant : 12,6 s. Correction : garder le titre "10 METERS" et la ligne "10 METERS THICK." jusqu'à au moins 12,6 s (ou, si le rythme prime, décaler "BILLIONS" de 0,6 s et le dire au directeur, car le brief ne fixe pas la durée d'affichage).
2. Non bloquant : à 12,0 s, l'espacement de la ligne "10  METERS THICK." est irrégulier (animation en cours). Vérifier une image plus tard si l'animation est voulue.
