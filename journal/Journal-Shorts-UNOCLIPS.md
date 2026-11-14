Ce journal est une archive. Le journal de référence est C:\Users\Anas Ait Lamine\Documents\Obsidian Vault\CLAUDE\Journal Shorts UNOCLIPS.md. Ne plus écrire ici.

# Journal Claude : Shorts UNOCLIPS

Chaîne : UNOCLIPS (`UCiqwtYd7L72hpsLVSa9NqIQ`). Règle de l'utilisateur : chaque action importante est notée ici. Les entrées les plus récentes sont en haut.

---

## 2026-11-14 (short-03, everest-pressure) : PUBLIC

- `renders/2026-11-14_everest-pressure_03.mp4` : qa.py PASS (29,1 s ; -14,0 LUFS ; TP -3,9 dBFS ; planche lue).
- Chaîne `UCiqwtYd7L72hpsLVSa9NqIQ` vérifiée ; pas de doublon.
- Upload privé `lN8Mu5sic10` puis `update_video` public (brief `publier: public`) ; `recent_uploads` confirme public. URL https://www.youtube.com/watch?v=lN8Mu5sic10
- Détail : `renders/2026-11-14_everest-pressure_03.publish.md`. Non écouté : musique, voix, bruitages.

---

## 2026-11-13

### Plugin YouTube Studio Publisher
- Copié du dossier USB `D:\CLAUDE_SETUP\YouTubeStudioPublisher\youtube-studio-publisher` vers `C:\Users\Anas Ait Lamine\youtube-studio-publisher` (la clé USB était absente).
- `.claude.json` : chemin du serveur `youtube-studio-publisher` remplacé par le chemin sur le PC. Sauvegarde : `.claude.json.bak-ytpublisher`.
- Vérifié : le serveur démarre en stdio, expose 8 outils (`setup_instructions`, `connect_youtube`, `my_channel`, `preview_upload`, `upload_video`, `recent_uploads`, `check_video`, `update_video`). `my_channel` renvoie UNOCLIPS. `recent_uploads` fonctionne.
- Non fait : tests unitaires (`pytest` absent, USB débranchée). Rien installé sur le PC.

### Vidéos What If (Lune et Trou)
- v2 publiées puis, sur demande de l'utilisateur, passées **en privé** (4 vidéos) :
  - Lune v2 `1Emlinc7-Eg`
  - Trou v2 `EqQ9inl3rtc`
  - doublons v1 `BdzPDdEQ5Hk` et `favm6Bsfha4`
- Vérifié avec `recent_uploads` : les 4 sont `private`. Les Shorts couleurs (`7hHptC_lHJ8`) et billes (`dIbh9pDDWjQ`) restent publics.
- Titre et description inchangés. Rien supprimé.

### Audio (réel, pas synthétisé)
- Bruitages : 32 WAV CC0 du kit wyzowl/sfx-kit (`sounds/<catégorie>/<id>.wav`, 48 kHz 24 bits).
- Musique : « Dark Fog » et « Impact Moderato », Kevin MacLeod, CC BY 4.0. Crédit à mettre dans la description.
- Voix : `en-US-AndrewMultilingualNeural` (Edge neural TTS). Pas de clé ElevenLabs.
- Niveau final : −14 LUFS. **Pas encore écouté par l'utilisateur** (seulement mesuré).

### GitHub
- Dépôt privé `anasaitlamine123-arch/clip-pipeline`.
- Commit `6321415` : scripts `whatif/` et `audio/SOURCES.md`, sans les fichiers audio (bloqués par `.gitignore`).
- Commit `1c9aacf` : ajout de `audio/sfx-kit-cc0/` (32 WAV) et `audio/music/` (2 MP3), avec exceptions dans `.gitignore`.

### Nettoyage
- Supprimés (temporaires, scratchpad) : `sfx/`, `music/`, `kit/`, clone `repo/`.
- Restent sur le PC : les rendus dans `C:\Users\Anas Ait Lamine\Videos\UNOCLIPS_code\whatif\`.

### En attente
- Copier le travail sur `D:\CLAUDE_SETUP\` quand la clé est branchée.
- Mettre à jour le skill `clip-shorts-fast` (leçons, temps mesurés). Il n'apparaît pas dans la liste des skills de cette session.
- Choisir le concept de la prochaine vidéo.
- Lancer les tests du plugin quand `pytest` peut être installé sur la clé.
- Serveur `claude-openai-bridge` toujours déconnecté (sans lien avec le plugin YouTube).

---

## 2026-11-13 (suite) : skills pour la prochaine vidéo
- Demande : utiliser tous les skills utiles, et noter chaque action dans Obsidian.
- Skills disponibles dans cette session et retenus : `streamer-clip-studio` (Shorts avec sous-titres, SFX et montage rythmé).
- Non disponibles dans cette session (à vérifier sur la clé USB) : `clip-shorts-fast`, `claude-shorts`, `claude-video`, `steal`, `claude-mem`.
- Graphify : pas de dossier `graphify-out/` dans `UNOCLIPS_code` ni dans `whatif`, rien à interroger.
- Rendu code : scripts `whatif/engine.py`, `moon.py`, `hole.py`.

---

## 2026-11-13 (suite 2) : skills économiques
- Demande : être plus économe sans perdre en qualité ; installer Ponytail et les autres skills dans le dépôt GitHub ; les utiliser à chaque vidéo.
- Ponytail trouvé : dépôt `DietrichGebert/ponytail`, licence MIT, version 5.3.3. Revu avant installation : ses hooks lancent du code à chaque session et peuvent lire les transcriptions. **Non installés** : seuls les fichiers `SKILL.md` (6 skills) ont été copiés.
- Dépôt `anasaitlamine123-arch/clip-pipeline`, commit `f10385a` : `skills/ponytail`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`, `ponytail-review`, `LICENSE-ponytail`, et `WORKFLOW.md` (ordre des skills à chaque vidéo).
- `~/.claude/skills` est un lien vers `D:\CLAUDE_SETUP\skills` (clé USB). La clé étant débranchée, rien n'a été copié localement. Les skills ne sont donc pas actifs dans cette session.
- Skills de la catalogue proposés à l'installation : `token-efficiency-audit` (MSApps) et `Concise Intuitive Answers`.
- Constat : Ponytail vise le code, pas le montage vidéo. Les économies sur les vidéos viennent surtout de réponses courtes et d'une lecture unique des fichiers.

---

## 2026-11-13 (suite 3) : skills fonctionnels depuis le dépôt privé
- Dépôt `anasaitlamine123-arch/clip-pipeline` confirmé **PRIVÉ**.
- Commit `a6e1089` : skills déplacés dans `plugins/unoclips-shorts/skills/` (ponytail, ponytail-audit/debt/gain/help/review, clip-shorts-fast, claude-shorts, claude-video) ; ajout de `plugins/unoclips-shorts/.claude-plugin/plugin.json` et de `.claude-plugin/marketplace.json` (marketplace `unoclips`).
- Clone local : `C:\Users\Anas Ait Lamine\clip-pipeline`.
- `~/.claude/skills` : l'ancien lien pointait vers `D:\CLAUDE_SETUP\skills` (clé absente). Remplacé par une jonction vers `C:\Users\Anas Ait Lamine\clip-pipeline\plugins\unoclips-shorts\skills`. Les 9 dossiers sont visibles.
- Non vérifié : chargement effectif par Claude Code (il faut relancer la session).
- Reste sur le USB : `clip-shorts-fast/scripts` appelle encore `D:\CLAUDE_SETUP\tools\pylibs` et `D:\CLAUDE_SETUP\CLIPS`.
- Vidéo « Sun vanished » rendue : `whatif\whatif_sun_final.mp4`, 20,8 s, non publiée (en attente d'accord).

---

## 2026-11-13 (suite 4) : équipe de sous-agents
- Commit de la structure : `plugins/unoclips-shorts/ROLES.md` et 8 fichiers dans `plugins/unoclips-shorts/agents/` (scenariste, image-producteur, son-producteur, monteur, testeur-son, testeur-image, sous-titres, publication-marketing).
- Pyramide : production en base (en parallèle), qualité au milieu, publication-marketing au sommet. La publication reste soumise à ton accord.
- Non vérifié : enregistrement des agents par Claude Code (à faire après relance de la session).

---

## 2026-11-13 (suite 5) : équipe allégée
- 8 agents remplacés par 3 : `producteur` (sonnet, image + son + montage), `qualite` (haiku, contrôle), `publication` (haiku, titres et description, ne publie pas).
- Le scénario reste dans la session principale.
- Commit suivant (`git log` du dépôt) ; non vérifié : enregistrement des agents par Claude Code (relance requise).

---

## 2026-11-13 (suite 6) : rendu plus rapide
- `engine.py` : téléchargement des phrases de voix en parallèle (8 threads), pour les phrases non cachées.
- `common.py` : `WHATIF_PREVIEW=1` passe à `veryfast` crf 24 pour les aperçus ; sans la variable, réglage final inchangé (crf 16, medium).
- Mesures (voix déjà en cache) : aperçu 13,5 s ; rendu final 15 s pour `sun.py` (20,8 s de vidéo). Le goulot est le dessin image par image en Python, pas l'encodage.
- Non mesuré : gain de la voix parallèle sur de nouvelles phrases.
- `whatif_sun_final.mp4` a été réécrit en qualité finale après le test d'aperçu.
- Commit dans `clip-pipeline` (whatif/).

---

## 2026-11-13 (suite 7) : organisation et simplification
- Audio lu directement dans `clip-pipeline\audio` (variable `UNOCLIPS_AUDIO` possible). Plus de copie dans le dossier temporaire.
- `engine.py` : code de synthèse inutilisé supprimé (`Sfx`, `mix_down`).
- `sun.py`, `moon.py`, `hole.py` pointent vers la même source audio.
- Vérifié : `sun.py` rend 20,77 s, moyenne −19,4 dB, crête −3,9 dB, en 22 s (voix en cache).
- README du dépôt réécrit : organisation et commandes. Commit `8198b50`.
- Dossier `skills/` du dépôt : ancien emplacement, remplacé par `plugins/unoclips-shorts/`.
- Non fait : suppression des anciens fichiers vidéo sur le PC (demande explicite requise).

---

## 2026-11-13 (suite 8) : archive du PC vers le dépôt
- `archive/pc-2026-11-13/` : 49 fichiers copiés depuis le PC : 18 MP4, 5 WAV, 6 PNG, 15 scripts Python, plugin YouTube (code, sans token). Environ 150 Mo.
- `.gitignore` : exception `!archive/**` (les MP4/WAV étaient ignorés au premier envoi, corrigé).
- Commit `87a6299` puis correction du `.gitignore`.
- **Non supprimé** : copies locales (`Videos\UNOCLIPS_code`, `youtube-studio-publisher`), en attente de confirmation de l'utilisateur.
- Le clone local `clip-pipeline` et la jonction `~/.claude/skills` sont nécessaires au fonctionnement des skills.

---

## 2026-11-13 (suite 9) : vidéo « What If you drove to the Moon? »
- Scénario dans la session (Sonnet 5.5), scène `whatif/drive.py`, rendu complet en 57 s (nouvelles phrases de voix à télécharger).
- 22,4 s, moyenne -19,7 dB, crête -3,2 dB. Contrôle des images clés (2, 6, 11, 16, 12,5, 14, 20, 21,5 s) : aucun chevauchement.
- Ranger : `renders/whatif_drive_final.mp4` et `renders/whatif_drive_final.publish.md` (titres et description). Rien publié.
- Faits vérifiés : 384 400 km, 160 jours à 100 km/h, 1 h pour 100 km, environ 26 900 L à 7 L/100 km.
- Pas d'agents lancés (coût plus élevé pour une vidéo de 22 s). Équipe et router appliqués en ligne : contrôle et texte faits par moi.
- Limite : le texte « 100 KM = SPACE » s'affiche au jour 95.

---

## 2026-11-13 (suite 10) : version détaillée de « drive to the Moon »
- Scène refaite dans `whatif/drive.py` : Terre texturée (continents, nuages, calottes, atmosphère), Lune avec cratères et mers, nébuleuse, étoiles scintillantes, route lumineuse avec lignes animées, voiture avec phares et flamme, panneau d'infos (jour, altitude puis distance, carburant, barre de progression, vitesse 100 km/h), étincelles à l'arrivée.
- Narration réordonnée : « 100 km = espace en 1 heure » arrive maintenant au début du trajet, quand l'altitude monte à 100 km. Le décalage signalé avant est corrigé.
- `engine.py` : sous-titres, espace entre mots augmenté et rebond réduit (le mot actif ne chevauche plus le mot précédent).
- Contrôle : 12 images clés, aucun chevauchement. Son mesuré, pas écouté.

---

## 2026-11-13 (suite 11) : version plus « watchable » de « drive to the Moon »
- Caméra qui suit la voiture (zoom 1,4), recul à l'arrivée pour montrer Terre, route et Lune.
- Lignes de vitesse pendant le trajet, flash à mi-chemin et à l'arrivée, pop-ups de jalons (« 36,000 KM: SATELLITES », « HALFWAY! »), étiquettes EARTH et MOON qui apparaissent seulement quand elles servent.
- Accroche avec zoom d'entrée. Rythme plus serré : voix plus rapide (TEMPO 1,14), pauses réduites (0,15 à 0,2 s). Durée 20,4 s -> 19,0 s.
- Fin : « FOLLOW FOR MORE » en dernier plan.
- Contrôle : 8 images clés, pas de chevauchement. Son mesuré (-19,6 dB moyenne, -3,5 dB crête), pas écouté.
- Non vérifié : image exacte du pop-up « HALFWAY! ».

---

## 2026-11-13 (suite 12) : version « addictive » de « drive to the Moon »
- Montage en coupes dures toutes les 1,6 s (plan serré sur la voiture, suivi, plan large, vue de la Lune), poussée lente dans chaque plan, flash blanc et tremblement à chaque coupe, whoosh ou pop à chaque coupe.
- Chiffres qui claquent au centre de l'écran, calés sur la voix : « 36,000 KM: SATELLITES », « HALFWAY! », « 190 MILLION WHEEL TURNS », « 540 GAS STOPS ».
- Narration resserrée en 6 phrases, avec une fin qui relance (« You still have to drive back »), et « +160 DAYS TO DRIVE BACK » en dernier plan.
- 19,7 s, son mesuré -19,4 dB moyenne, -3,4 dB crête, pas écouté. Hypothèses des chiffres notées dans `renders/whatif_drive_final.publish.md`.
- Limite : pas d'image du pop-up « 540 GAS STOPS ».

---

## 2026-11-13 (suite 13) : version « milestones » d'après un TikTok exemple
- Vidéo exemple téléchargée (80 s, via yt-dlp, dossier temporaire), analysée en images : compteur en direct, carte « NEXT: objet », verdict « Missed it / Nope », zoom arrière, fin à retournement. Copie temporaire à supprimer sur accord.
- Nouveau `whatif/drive_milestones.py` (44,4 s) : étapes avion 11 km, espace 100 km, station 400 km, GPS 20 200 km, mi-chemin, Lune ; route en échelle log ; retournement « aim where the Moon will be » ; « +160 DAYS TO DRIVE BACK ».
- Correction après contrôle d'images : noms sur la route retirés (chevauchaient les cartes).
- Son mesuré -19,8 dB moyenne, -1,5 dB crête, pas écouté.

---

## 2026-11-13 (suite 14) : version améliorée « drive to the Moon » (36,3 s)
- Réécrit `whatif/drive_milestones.py` : narration reprise de la proposition (10 phrases, voix à allure naturelle), accroche (voiture qui démarre, Lune visible, « DRIVE TO THE MOON? », « imaginary road, 100 km/h, no stops »), mise en scène par étape (avion qui passe, sortie d'atmosphère + ligne des 100 km, station spatiale, changement d'échelle vers la vraie échelle linéaire, barre 5 %, calendrier, gros plan à l'arrivée, « 160 DAYS. NONSTOP. », demi-tour, « NOW DRIVE BACK. », voiture qui revient au point de départ pour boucler).
- Tableau retiré : un petit compteur et un grand chiffre par étape ; carburant et roues supprimés ; « OF 160 » supprimé ; flash adouci (12 %).
- `engine.py` : `phrase_chunks`, `draw_caption2` (2 à 5 mots, mots clés jaunes), `master` (compression légère + loudnorm en deux passes).
- Son : -20,8 -> -15,0 LUFS, crête vraie -1,1 dBTP. Audio mesuré, non écouté.
- Ajouté `RENDU.md` (workflow de la commande « rendu »), `journal/sujets-realises.md`, mémoire `rendu-keyword-workflow`.
