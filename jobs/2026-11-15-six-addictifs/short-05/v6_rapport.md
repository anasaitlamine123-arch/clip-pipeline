Notes lues : oui (leçon appliquée : n'afficher qu'un compteur monotone avec saut net, et tenir la zone de sécurité dès la scène).

# Short 05 v6 (vitesse du son) : rapport

Fichiers
- Scène : C:/Users/Anas Ait Lamine/clip-pipeline/whatif/s_sound_speed_05_v6.py (copie de v5 ; v5 et la scène de base non touchées)
- MP4 : C:/Users/Anas Ait Lamine/clip-pipeline/jobs/2026-11-15-six-addictifs/short-05/v6.mp4 (rien copié dans renders/)
- Images : short-05/v6_frames/ (t_0.1, t_4.0, t_10.5, t_11.5, t_13, t_21 + montage.png), planche : short-05/v6_qa/sheet.png, mesures : short-05/v6_mesures.json, qa : short-05/v6_qa.txt

Changements
1. Compteur : km/h monte 0 → 1 235 (atterrit à 8,95 s, dans le mot « 1,235 » de la voix, 8,71-9,13 s), tient 1,45 s, puis à 10,4 s coupe flash et bascule en MPH : 0 → 767 en courbe lisse, atterrit à 11,91 s (« 767 » de la voix) et tient 767 jusqu'à la fin. Plus de valeur qui redescend.
2. Sous-titre « KILOMETERS PER HOUR » coupé à 10,4 s (la dernière image du chunk ne dépasse plus le passage à MPH). À 10,5 s, plus de sous-titre ; « THAT IS ABOUT 767 MILES » arrive à 11,93 s comme avant.
3. Décision d'unité : km/h jusqu'à 1 235 km/h (brief), MPH à partir de 10,4 s. Écart résiduel : la voix dit encore « hour » jusqu'à 10,58 s, soit 0,18 s après le passage à MPH.
4. Coupes nettes (flash blanc 0,12 s + cadrage 1,10 avec décalage) à 4,0 s, à 6,12 s (T[2], ajoutée : sans elle l'écart 4,0 → 8,97 faisait 4,9 s) et à 10,4 s. Bruitage whoosh-fast-hard ajouté à 4,0 s (id autorisé, gain 0,3).
5. Question finale : tailles 105/110 → 90/94 px, rebond 0,18 → 0,10. Bord droit mesuré sur la v6 à t = 21 s : x ≈ 885 (≤ 940), « COMMENT BELOW » y ≈ 1500 (≤ 1600).
- Petit décalage voulu : le flash/ding du 1 235 passe de 8,71 à 8,95 s pour que la valeur figée ne dépasse pas 1,5 s (1,45 s).

Résultat qa.py : RESULT: PASS (13 contrôles) : 1080x1920, 30 i/s, H.264, 22,0 s, AAC 48 kHz stéréo, −14,2 LUFS, true peak −3,9 dBFS, plan fixe 0,0 s, part fixe 0,00, aucun bruitage interdit.

Valeurs lues (mesures.py + images)
- cuts_s : 4,0 / 6,13 / 8,97 / 10,4. Écarts : 0 → 4,0 = 4,0 s ; 4,0 → 6,13 ; 6,13 → 8,97 ; 8,97 → 10,4. Après 10,4 s : aucune coupe détectée jusqu'à 22 s (11,6 s ; non demandé, non modifié).
- clipped_samples 0, pic −3,85 dB ; volume par 5 s : −17,6 / −17,4 / −17,5 / −17,1 / −19,1 dB.
- Images : 0,1 s : 0 KM/H, titre lisible ; 4,0 s : 280 KM/H (flash) ; 10,5 s : 10 MPH ; 11,5 s : 628 MPH ; 13 s : 767 MPH ; 21 s : 767 MPH, question dans la zone sûre. Chaque unité affichée est cohérente avec le script de voix (1 235 km/h puis 767 mph).

Non vérifié : le son n'est pas écouté (voix, musique, bruitages, synchro) ; mesures seulement.
Limites à connaître : le compteur 0 → 767 MPH repart de 0 au moment de la coupe (choix pour rester sans retour arrière) ; le sous-titre « HOUR » est coupé 0,18 s avant la fin du mot parlé.
