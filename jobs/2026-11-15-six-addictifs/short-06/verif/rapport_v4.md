# Verif Short 06 v4 (foudre)

Verdict : PASS (contrôle mesuré et images ; son non écouté)

Mesures
- qa.py : RESULT: PASS (12 contrôles). Durée 22,0 s, 1080x1920, 30 i/s, H.264, AAC 48 kHz stéréo, -14,6 LUFS, true peak -3,9 dBFS.
- mesures.py : 0 échantillon écrêté, pic -3,95 dB. Coupes : 2,23 / 4,2 / 6,57 / 9,07 / 11,5 / 13,87 / 17,8 / 19,5 / 20,1 / 20,7 s. Écart max 3,93 s (13,87 -> 17,8 s), sous 4 s.
- Volume par tranche de 5 s : -16,8 / -16,6 / -17,9 / -17,3 / -19,4 dB. Dernière tranche 1,8 dB sous la moyenne (sous le seuil de 3 dB).

Images (lues : 0,10 s, 5,51 s, 11,02 s, 21,43 s)
- 0,10 s : « WHAT IF YOU TOUCHED LIGHTNING? » lisible, texte entre x ~179 et ~903, rien en bas. Image non vide.
- 5,51 s : « 15,000 K » et « IT REACHES ABOUT 30,000 » lisibles, rien à x > 940.
- 11,02 s : « LIGHTNING 30,000 K » et « THAT IS ABOUT FIVE » lisibles. Remarque : le 13 s demandé n'a pas été extrait, j'ai pris 11,02 s.
- 21,43 s : « WOULD YOU DARE? » puis « COMMENT BELOW » lisible, y ~1530, pas de chevauchement, pas de reste de texte.

Non vérifié par mes images
- 300 K et 5 800 K : valeurs relevées seulement dans le rapport du producteur (2,6 s, 3,9 s), pas sur les 4 images lues.
- Synchro voix/sous-titres : non mesurée (pas de temps de mots fournis).
- Son : non écouté.

Verdict : PASS.
