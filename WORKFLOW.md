# Workflow UNOCLIPS (mis à jour le 14 nov. 2026)

**L'utilisateur écrit une phrase** (par exemple « fais 5 Shorts what if sur l'espace »). Le directeur (la session principale) lance le skill `equipe-shorts` : l'équipe de 5 agents fait le reste. Boucle : analyste → producteur (v1) → verification + utilisateur en parallèle → producteur (une révision, v2) → publication. Détails : `plugins/unoclips-shorts/skills/equipe-shorts/SKILL.md` et `plugins/unoclips-shorts/ROLES.md`.

## Les étapes (faites par l'équipe)
1. **Veille** (`analyste`) : `veille.py` + `observe.py` → fiche de format dans `analyse/fiches/`, N briefs dans `jobs/<job>/`.
2. **Production** (`producteur`, un par brief, en parallèle) : voix, sous-titres, musique, bruitages, mixage −14 LUFS stéréo 48 kHz → MP4 dans `renders/`.
3. **Contrôle et publication** (`publication`, dès qu'un MP4 est prêt) : `qa.py` doit donner PASS, puis upload privé, vérification, passage en public.
4. **Clôture** (directeur) : tableau à l'utilisateur, journal (`journal/` et Obsidian `CLAUDE/Journal Shorts UNOCLIPS.md`), leçons dans `references/lecons.md`.

## Skills du dépôt (chacun a un rôle)
- `analyste` : `claude-video` (analyse d'une source).
- `producteur` : `ponytail` (code le plus court), `claude-shorts` (recadrage, sous-titres animés), `clip-shorts-fast` (mode clip), `claude-video` (sous-titres, son).
- `publication` : `claude-video` (contrôle audio), `clip-shorts-fast` (règles de publication), `ponytail-review`.
- Une fois par semaine : `ponytail-audit`, `ponytail-debt`, `ponytail-gain` sur `whatif/` et `scripts/`.
- `streamer-clip-studio` (skill du compte) : rythme et montage en mode clip.

## Règles qui ne changent pas
- Originalité : on copie la recette, jamais le contenu.
- Musique libre de droits avec crédit ; bruitages de la liste autorisée (`references/audio.md`).
- Publication : seulement sur UNOCLIPS, seulement après PASS, jamais de suppression sans que l'utilisateur nomme les fichiers.
- Tout est dans ce dépôt. Réponses courtes, pas de relecture de fichiers déjà lus, pas de rendu inutile.
