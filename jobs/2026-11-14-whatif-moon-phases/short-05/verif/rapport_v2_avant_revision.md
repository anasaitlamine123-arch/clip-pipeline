Verdict : PASS

Coffre lu : oui (rapport écrit par le directeur à partir de mesures directes ; deux passes de l'agent verification sont restées INCOMPLÈTES, voir qa.txt).
MP4 : renders/whatif_moon_phases_05_v2_final_14LUFS.mp4 (31,7 s, 1080x1920, 30 i/s, H.264 ; AAC 48 kHz stéréo)

Critères mesurés :
- qa.py : RESULT PASS, 13 contrôles (qa.txt)
- Loudness : I -14,0 LUFS ; LRA 1,9 ; true peak -3,9 dBFS
- Écrêtage : pic global -3,9 dBFS, aucun échantillon écrêté
- Silences : aucun silence > 0,8 s (silencedetect -50 dB)
- Écran noir : aucun (blackdetect 0,3 s)
- Image figée : aucune (freezedetect 1,5 s)
- Niveau par tranche de 5 s : -16,7 / -16,3 / -16,5 / -16,6 / -16,8 / -15,9 dB (moyenne) : pas de tranche perdue
- Coupes : aucune coupe franche (scene > 0,3) : l'animation de phases de lune est continue

Images (jobs/2026-11-14-whatif-moon-phases/short-05/verif/) :
- 0,1 s (hook) : titre « WHAT IF THE MOON NEVER CHANGED SHAPE? » lisible.
- 2,0 s : titre et sous-titre lisibles.
- 15,85 s (milieu) : sous-titre « MANY CALENDARS KEEP » lisible, pas de chevauchement texte/texte.
- Dernière image : « WHAT MONTH IS IT? » + « COMMENT YOUR MONTH BELOW » lisibles, question et appel à commenter présents.

Non vérifié : écoute (voix, musique, bruitages), synchro voix/sous-titres (non mesurée fiable), ordre des chiffres par rapport au brief.

## Pour le producteur
Aucune correction vidéo.
Optionnel (code, pas le rendu) : 1. whatif/s_moon_phases_05.py fonction wt (l. 92-96) : lever une erreur si le mot-clé manque. 2. chemin music.mp3 (l. 265) relatif au fichier de scène. 3. commentaire l. 265 illisible.
Mineur (visuel, à voir) : à 0,1 s le bas de « SHAPE? » touche le haut de la lune (y ≈ 600 px).
