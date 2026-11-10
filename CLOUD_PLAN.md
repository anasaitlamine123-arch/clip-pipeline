# Plan : « clip » sans PC ni clé USB

Objectif : écrire « clip » depuis le téléphone, et que le travail tourne dans le cloud.

## Ce qui est prêt en local
- `skills\` : clip-shorts-fast, claude-shorts, claude-video (sans caches graphify).
- `job-code\tools\` : scripts de rendu, sous-titres, config, upload.
- `analyse\` : rapport et scripts d'analyse.
- Aucun média, aucun token, aucun secret dans ce dossier.

## Ce qu'il manque (et qui doit l'approuver)
1. **Dépôt privé** (GitHub) : créer le dépôt et pousser ce dossier. À approuver par toi, car ça publie du code sur un service externe.
2. **Environnement cloud** avec ffmpeg, whisper.cpp, yt-dlp, Python. À créer par toi dans l'app, ou à approuver si je le lance.
3. **Musiques et effets sonores** : ils viennent de la clé (`audio\`, `BIBLIOTHEQUE_CLIPPING\`). Il faut vérifier chaque licence avant de les mettre dans un dépôt ou un cloud. Les NCS vont bien ; les autres, à vérifier.
4. **Token YouTube** : à mettre comme secret dans l'environnement cloud, pas dans le dépôt. Ça donne accès à ta chaîne à un service externe : approbation explicite nécessaire.
5. **Test de téléchargement** depuis le cloud : YouTube peut bloquer les IP des serveurs. À tester avant de compter dessus.

## Ordre proposé
1. Tu approuves le dépôt privé ; je pousse le dossier `CLIP-CLOUD` (sans secrets).
2. Test du téléchargement depuis le cloud, sur un court extrait.
3. Test du rendu d'un Short de bout en bout.
4. Seulement après : token en secret, puis publication.

## Ce que je ne ferai pas sans ton accord écrit
- pousser le dépôt ;
- envoyer le token ;
- mettre des médias dans le cloud.
