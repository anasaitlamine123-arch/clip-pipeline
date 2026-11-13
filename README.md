# clip-pipeline (privé)

Pipeline de création de Shorts UNOCLIPS. Dépôt privé, sans médias ni secrets.

## Organisation
- `whatif/` : vidéos « What If » générées par code.
  - `engine.py` : voix (Edge TTS, cache), sous-titres, mixage audio, rendu.
  - `common.py` : dessin, encodage ffmpeg (`WHATIF_PREVIEW=1` pour un aperçu rapide).
  - `sun.py`, `moon.py`, `hole.py` : une vidéo par fichier (`LINES` = narration, `build()` = scène).
- `audio/` : bruitages CC0 (`sfx-kit-cc0/`) et musiques CC BY (`music/`). Sources et crédits dans `audio/SOURCES.md`.
- `plugins/unoclips-shorts/` : skills (Ponytail, clip-shorts-fast, claude-shorts, claude-video) et équipe d'agents (`agents/`, rôles dans `ROLES.md`).
- `skills/` : ancien emplacement, à ne plus utiliser.
- `WORKFLOW.md` : étapes à suivre pour chaque vidéo.

## Faire une vidéo
```bash
cd whatif
python sun.py --dry        # calcule la durée seulement
python sun.py              # rendu final (crf 16)
WHATIF_PREVIEW=1 python sun.py   # aperçu rapide
```
Les chemins audio sont `audio/` du dépôt, ou la variable `UNOCLIPS_AUDIO`.

## Règles
- **Rien n'est créé sur le PC pour stockage** : tout ce qui est produit (vidéos, journal, fichiers) est versionné dans ce dépôt.
- `journal/` : journal de bord des Shorts (remplace le coffre Obsidian pour les nouvelles entrées).
- `renders/` : vidéos finies (MP4).
- Rien n'est publié sans accord de l'utilisateur. Les vidéos sont d'abord privées.
- Les vidéos et les fichiers audio ne sont pas versionnés (`.gitignore`), sauf les sources audio CC0/CC BY.
