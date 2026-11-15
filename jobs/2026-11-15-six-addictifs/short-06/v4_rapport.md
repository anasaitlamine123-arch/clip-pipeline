# Short 06 (foudre) - v4

Fichiers
- Scène : C:/Users/Anas Ait Lamine/clip-pipeline/whatif/s_lightning_06_v4.py (copie de v3, v3 inchangée)
- MP4 : C:/Users/Anas Ait Lamine/clip-pipeline/jobs/2026-11-15-six-addictifs/short-06/v4.mp4 (22,0 s, rien copié dans renders/)
- Planche : short-06/v4_contact_sheet.png (11 images) ; images brutes dans short-06/v4_vals/ ; planche qa.py dans short-06/v4_qa/sheet.png

Changements (3 seulement)
1. Hook : « LIGHTNING? » passe de 165 à 140 px (trait 20), pop d'entrée de 15 % à 6 %. Mesuré sur la frame 0 : texte entre x 179 et 903 (trait compris environ 915), y 220-700. Tout est dans x <= 940 et y <= 1600.
2. Compteur : instants 300 K = 2,27 s, 5 800 K = 3,5 s, 15 000 K = 4,6 s, 30 000 K = 5,65 s (v3 : 2,27 / 3,73 / 4,86 / 5,65). Durées d'affichage : 1,2 s, 1,1 s, 1,05 s, puis 30 000 K jusqu'à 10,2 s. Ordre croissant, aucune valeur absente.
3. Fin : aucun texte résiduel trouvé à 21,43 s, ni dans v3 ni dans v4 (images extraites des MP4). Le seul texte sous « DARE? » est « COMMENT BELOW » (appel à commenter, y 1530), que j'ai gardé car la règle de fin l'exige jusqu'à la dernière image. Pas de chevauchement. Si le contrôle veut aussi le retirer, c'est une ligne à supprimer : à décider.

Valeurs relevées sur les images de v4.mp4
- 0,1 s et 1,0 s : hook seul (pas de compteur à cet instant : la foudre tombe à 2,2 s, donc 300 K n'est pas visible à 1 s).
- 2,6 s et 3,2 s : « 300 K ». 3,9 s : « 5,800 K ». 4,2 s : image blanche d'impact (coupe), 5,800 K pâle.
- 5,0 s et 5,5 s : « 15,000 K ». 6,0 s : « 30,000 K ».
- 13,0 s : cadran « SUN SURFACE 5,800 K » et « LIGHTNING 30,000 K », « 5X HOTTER ».
- 21,43 s : « WOULD YOU / DARE? » puis « COMMENT BELOW ».
Les instants 1 s / 5,5 s / 13 s du contrôle ne correspondent pas à la chronologie de la voix (1 s = accroche) : j'ai appliqué la consigne de fond (chaque valeur >= 0,8 s, croissante).

Contrôle
- qa.py : RESULT: PASS (12 contrôles : 1080x1920, 30 i/s, H.264, 22,0 s, AAC 48 kHz stéréo, -14,6 LUFS, true peak -3,9 dBFS, plus long plan fixe 0,8 s, images fixes 3 %).
- mesures.py : 0 échantillon écrêté, pic -3,95 dB. Coupes : 2,23 / 4,2 / 6,57 / 9,07 / 11,5 / 13,87 / 17,8 / 19,5 / 20,1 / 20,7 s ; écart max 3,93 s (13,87 -> 17,8 s), inchangé.
- Voix : 64 mots, 183 mots/min. Mixage finish() inchangé (-14 LUFS visé, mesuré -14,6).

Le son n'est pas écouté : seuls le niveau, le pic et l'écrêtage sont mesurés.
