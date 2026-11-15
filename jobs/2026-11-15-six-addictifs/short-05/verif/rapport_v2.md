Notes lues : oui
Verdict : REFAIRE
FAIL 1 (compteur figé) : le compteur reste à 1 235 km/h de 9,0 s jusqu'à la fin (mesure : crops 9,0 / 10,0 / 11,5 / 13,0 / 14,5 s identiques ; planche : 1 235 sur les cases suivantes). Figé 4 s entre 9 et 13 s, seuil 1,5 s.
Contrôle qa.py : RESULT PASS (11/11, -14,2 LUFS, true peak -3,6 dBFS, 0 écrêtage, volume par 5 s : écart max 1,4 dB).
Hook : titre « RUN AT THE / SPEED OF SOUND? » lisible à 0,1 s, bord droit ≈ x 930 (≤ 940, marge faible) ; lisible à 2,0 s. PASS.
Rythme (estimé) : une seule coupe franche à 8,73 s ; plus de 3 s sans coupe dans le hook (signalé, non bloquant).
Synchro voix/sous-titres : non mesuré (pas de temps de mots fournis). Son : non écouté.
Brief : titre YouTube candidat « What if you ran… » diffère de l'accroche « run » ; à aligner au moment de la publication (écart mineur).

## Pour le producteur
1. Compteur, 9,0 s à 13,0 s (et jusqu'à 21 s) : le compteur reste à 1 235. Correction : après le tc de « 1,235 », afficher une autre mesure qui change (par exemple la conversion « 767 MPH » qui monte de 0 à 767 entre 9 s et 13 s), ou faire repasser le compteur sur une valeur différente dans cette fenêtre. Ne pas toucher au reste.
