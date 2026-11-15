# Leçons (une ligne par leçon, à tenir à jour à la fin de chaque fournée)

## 14 nov. 2026 : construction de l'équipe
- Veille : la page hashtag Shorts de YouTube (`youtube.com/hashtag/<tag>/shorts`) est la bonne source ; la recherche filtrée ne contient qu'environ 5 Shorts sur 60 résultats. yt-dlp est bloqué sur TikTok (« No working app info »). `veille.py` : 24 candidats analysés en 21 s.
- Regarder sans télécharger : `yt-dlp` donne l'URL du flux, `ffmpeg` lit les images et le son directement (`observe.py`, 5 s). Les vues des pages hashtag sont arrondies (3,5 M, 618 K) ; les vues exactes viennent de l'extraction complète.
- Windows : la console est en cp1252, d'où `sys.stdout.reconfigure(encoding="utf-8")` dans les scripts, sinon crash sur les emojis des titres.
- `finish()` écrit `final_audio.wav` dans le dossier courant : deux producteurs dans le même dossier se marcheraient dessus. Un dossier par Short.
- `qa.py` : un rendu mastering à −14 LUFS passe ; les anciens rendus (−20 LUFS, mono 44,1 kHz) échouent, comme prévu. Les scènes `sun`, `moon`, `hole` et `drive_milestones` utilisent des bruitages désormais interdits (`sting`, `riser`, `boom`) : elles échouent le contrôle `--scene`.
- Débit de voix : les « What If » récents les plus vus parlent vers 190 mots/min (mesuré sur les sous-titres automatiques) ; notre `TEMPO` 1,08 est à calibrer avec la formule de `audio.md`.
- Musique : 22 morceaux de Kevin MacLeod sont téléchargeables (3 en 404). Ambiances non écoutées.
- Quota YouTube : environ 6 uploads par jour avec le quota par défaut (non vérifié).

## 14 nov. 2026 : premiers essais de l'équipe (agents joués par des sous-agents)
- `publication` a **refusé** un rendu correct en son et en image parce que sa scène utilise `boom-hit-strong`, `riser-2s-strong`, `sting-minimal-short` : le contrôle `--scene` fonctionne. Sans `--scene`, le même fichier passe tous les contrôles et `preview_upload` répond ok (aucun upload fait).
- YouTube répond **HTTP 429** aux sous-titres automatiques quand on enchaîne les requêtes : lire les sous-titres un par un, seulement pour les meilleurs, avec pause ; le statut (`ok`, `none`, `429`) s'affiche, jamais de silence. Sans sous-titres lus, le débit de voix n'est pas mesuré et aucune cible de débit n'est proposée. Un Short sans voix a `none`.
- `recent_uploads` ne donne ni vues ni statistiques et montre les anciennes versions (v1/v2) : pour les vues, `veille.py UCiqwtYd7L72hpsLVSa9NqIQ`. Vues réelles d'UNOCLIPS (14 nov.) : meilleur Short 8 837 vues, la plupart entre 900 et 3 000 ; les « What If » sont privés, donc absents.
- Les agents enregistrés n'ont que les outils de leur liste : les outils différés (MCP, WebSearch) se chargent avec `ToolSearch`, donc `ToolSearch` doit être dans leur liste.
- Un heredoc bash avec apostrophes et accents échoue : écrire ces fichiers avec l'outil `Write`.
- Un brief ou un job « TEST » n'est jamais publié, quoi que dise `publier:`.
- Références observées : −6,7 à −15,8 LUFS (plus fortes que notre −14), 0 à 2,6 coupes par 10 s, durée médiane 22 s (18 Shorts).

- Premier vrai producteur (brief 02, étoile à neutrons) : MP4 de 21,7 s, `qa.py` PASS en 11 contrôles, −14,3 LUFS, rendu complet en 31 s. Il a **corrigé le brief** là où il aurait trompé (pas de montagne : comparaison de masse fausse ; ajout de « NOT TO SCALE »). Il a mesuré 173 mots/min avec TEMPO 1,08 et réglé 1,18 pour viser 190.
- Un morceau très faible (Frozen Star, −35,7 dBFS RMS) rend un `music_gain` fixe inutilisable : régler le gain par mesure (≈ 12 dB sous la voix). `music_probe.py` renvoie le début du son comme « drop » sur un morceau qui part du silence.
- Le MP4 final était resté dans le dossier du job (chemin relatif) : toujours le chemin absolu de `renders/`.
- Bug moteur à corriger un jour (fichier partagé, non touché) : `build_voice` ajoute le dernier `GAPS` à la durée totale ; `finish()` écrit `final_audio.wav` sous un nom fixe (sans risque tant que chaque Short a son dossier).
- Style : les Shorts dessinés en code (Cairo) sont plats ; les plus vus de la veille sont en 3D réaliste. L'écart de qualité visuelle est réel : ce que l'équipe sait faire aujourd'hui, c'est de l'infographie animée propre, pas du CGI.

- Producteur Short 01 (Terre arrêtée) : MP4 23,3 s, `qa.py --scene` PASS 11/11, −14,0 LUFS, 12 min en tout (rendu complet 30-35 s). Il a relevé les contradictions du brief (accroche ≠ script ligne 1, TEMPO vs 190 mots/min, nom de scène avec tirets) : règles de priorité ajoutées. `qa.py` mesure bien le true peak (`ebur128=peak=true`, ffmpeg l'imprime « dBFS »).
- Limite du moteur : minutages de mots estimés, pas mesurés (décalage possible 0,1-0,3 s). Personne n'a écouté les Shorts : à faire par l'utilisateur avant le premier lot public.

## 14 nov. 2026 : premier vrai lot (3 Shorts en anglais, publiés)
- La barrière `publication` a **refusé deux fois** le Short 01 sur un défaut que `qa.py` ne voit pas : présent au lieu du futur (« reaches » pour une date à venir), puis chiffres à l'écran en avance sur la voix. Un « doute visuel = FAIL » est utile : le garder.
- Cause des chiffres en avance : la scène lisait les lignes de voix avec un décalage d'un cran (numéros du brief mal alignés). Règle producteur : caler chaque chiffre sur le début du mot dit, vérifier sur une planche à 1 image/s.
- Un fait daté (jour-lumière de Voyager le 18 nov. 2026) se dit au futur et se publie avant la date.
- `check_video` reste « processing » plusieurs minutes après l'upload : réessayer avec pauses avant de passer en public.
- Un message de producteur sur le niveau de musique peut être mal lu : « −32 dB » était un niveau absolu, pas l'écart à la voix. Toujours demander l'écart voix/musique mesuré sur le mix.
- Le producteur n'écrase jamais un fichier de `renders/` : une correction donne `_v2`, `_v3`.
- La veille du jour écrase `analyse/veille/<date>_<slug>.md` si le nom est identique : donner un slug différent par veille.
- Débit réel mesuré des trois Shorts : 160 à 181 mots/min (TEMPO 1,16 à 1,22) ; la durée cible prime sur le TEMPO du brief.
- Publiés : What If Everest (`lN8Mu5sic10`), All of Earth's Water (`T5hR0nq2Uy0`), How Slow Is the Speed of Light (`_VHsnWTUKF0`). Rien n'a été écouté.

## Ce qui a coûté cher (lot « trois concepts », 14 nov. 2026)
- Trois tours de révision au lieu d'un : titre hors zone de sécurité (x > 940) et flèche à 2 px de la limite ont été vus seulement au contrôle final. Correction : vérifier la zone de sécurité dans chaque scène dès la v1 (x ≤ 940, bas ≤ 1600), pas en fin de chaîne.
- Jauge affichée pendant sa descente (12,5 kPa au lieu de 6,3 kPa dans le script). Correction : n'afficher que la valeur finale, ou un saut net.
- Copie vers `renders/` refusée par le classificateur de permissions pour un sous-agent. Correction : le directeur copie les finaux ; le sous-agent écrit seulement son chemin dans `final.txt`.
- Tokens des sous-agents mesurés dans leurs rapports : analyste ≈ 84 k, producteur v1 ≈ 100 à 110 k, révision ≈ 50 à 60 k, verification ≈ 45 à 65 k, utilisateur ≈ 57 à 65 k. Correction : pour un Short de 25 s, viser une seule révision et une passe de contrôle ; le reste est du coût.
- TEMPO calé à l'aveugle : 1,08 donnait 28 à 29 s pour 25 s visées. Correction : calculer le TEMPO à partir de la durée mesurée du premier rendu (23,7 s de voix pour 82 mots dans le Short Terre).
- Veille « style addictif » : compteur de coupes sous-compté (0 coupe sur un Short qui change toutes les 2 à 4 s) ; à corriger avant de se fier aux « coupes par 10 s ». Sous-titres YouTube en 429 : une seule passe espacée.
- Publication refusée pour quota (uploadLimitExceeded) : rien à faire avant le lendemain ; prévoir la publication en tâche planifiée et l'annoncer.

## Temps mesurés
- `veille.py` (3 hashtags, 24 vidéos, captions) : 21 s. `observe.py` : 5 s. `qa.py` : quelques secondes.
- Rendu d'une scène What If de 20 s : 15 à 40 s (le dessin image par image est le goulot).
