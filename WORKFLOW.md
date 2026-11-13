# Workflow vidéo UNOCLIPS (à suivre pour chaque Short)

Objectif : des Shorts de qualité avec le moins de tokens possible.

## Skills à utiliser à chaque vidéo
1. `ponytail` : écrire le code de rendu le plus court qui marche (aucune abstraction inutile). Vérifier avec `ponytail-review` avant de finir.
2. `ponytail-debt` / `ponytail-audit` : repérer le code inutile dans `whatif/` et `audio/` une fois par semaine.
3. `ponytail-gain` : mesurer le gain après chaque vidéo (tokens, temps).
4. `clip-shorts-fast` : règles de publication (privé puis public, made for kids, sous-titres, bruitages réels, musique, −14 LUFS). Dossier `scripts/` pour le pipeline.
5. `claude-shorts` et `claude-video` : sous-titres animés, recadrage, transcription.
6. `streamer-clip-studio` (skill installé sur le compte) : rythme et montage.

## Étapes
1. Concept court avec un hook dans la première seconde.
2. Script des lignes (`whatif/engine.py` : `build_voice`, `chunk_words`).
3. Audio réel : bruitages de `audio/sfx-kit-cc0/`, musique de `audio/music/` (crédit dans la description).
4. Rendu avec le code de `whatif/` (moon.py / hole.py servent de modèles).
5. Contrôle de qualité : une image par seconde, niveau sonore, boucle de fin.
6. Publication : toujours privé d'abord, puis public après accord de l'utilisateur. Made for kids : oui.
7. Mise à jour du journal Obsidian `CLAUDE/Journal Shorts UNOCLIPS.md`.

## Règle de coût
- Réponses courtes, pas de relecture de fichiers déjà lus, pas de rendu inutile.
