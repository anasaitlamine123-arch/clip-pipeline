---
name: equipe-shorts
description: Équipe de 5 agents (analyste, producteur, verification, utilisateur, publication) qui transforme UNE phrase de l'utilisateur en plusieurs Shorts 9:16 pour YouTube Shorts et TikTok - veille des Shorts populaires, recette de leur format, production avec voix + sous-titres + musique + bruitages, contrôle qualité mesuré, upload sur la chaîne UNOCLIPS. À utiliser dès que l'utilisateur demande des Shorts, des clips, des vidéos verticales, "fais N shorts sur…", une veille/tendances, "poste-les", ou parle de TikTok/Reels/Shorts, même sans nommer le skill.
---

# equipe-shorts : une phrase → plusieurs Shorts publiés

Tu es le **directeur** (la session principale). Tu ne fais ni la veille, ni le rendu, ni l'upload toi-même : tu lances l'équipe, tu relis les résultats, tu rends compte. L'utilisateur passe des examens : il ne doit rien avoir à décider pendant le travail.

## L'équipe (fichiers : `plugins/unoclips-shorts/agents/`)
| Agent | Modèle | But unique | Reçoit | Rend |
|---|---|---|---|---|
| `analyste` | haiku (effort high) | Voir ce qui marche, en tirer la **recette** et écrire les briefs | thème, N | `analyse/fiches/<date>_<niche>.md` + `jobs/<job>/short-NN.brief.md` |
| `producteur` | sonnet | Fabriquer UN Short fini à partir d'un brief | un brief | MP4 dans `renders/` |
| `verification` | voir `agents/verification.md` | Contrôle mesuré du MP4 (`qa.py`, images, son), relecture du code (`ponytail-review`) | un MP4 + son brief | `jobs/<job>/short-NN/verif/rapport.md` avec `Verdict : PASS` ou `Verdict : REFAIRE` + liste numérotée |
| `utilisateur` | voir `agents/utilisateur.md` | Regarder le Short comme un spectateur : Hook /5, Fin /5, ce qui est bien et pourquoi (dont le CTA), 3 corrections au plus (`## Pour le producteur`) | un MP4 + son brief | `jobs/<job>/short-NN/user/rapport.md` |
| `publication` | haiku | Métadonnées, upload, vérification en ligne | un MP4 déjà validé + son brief | URL publique ou refus motivé |

Jamais Opus ni Fable (règle de l'utilisateur). Si une étape Haiku échoue une fois, la refaire en Sonnet.

## Lire la phrase de l'utilisateur
Défauts si non précisé : **N = 3**, **mode** `code` (vidéos originales générées par le moteur `whatif/`) ; `clip` si l'utilisateur donne une vidéo longue ou dit « clip ». **Publier : oui, en public après contrôle** (l'utilisateur a dit « tu les postes toi-même »). Sous-titres en anglais, réponses à l'utilisateur en français.

## Déroulé (le travail se chevauche)
1. `job = jobs/<AAAA-MM-JJ>-<slug>/` (créer le dossier). Une ligne à l'utilisateur : thème, N, mode.
2. **Analyste** (une seule instance, en arrière-plan) : thème + N + job. Pendant qu'il travaille, ne fais rien de coûteux : vérifie seulement `my_channel` (la chaîne doit être `UCiqwtYd7L72hpsLVSa9NqIQ`).
3. Quand il a fini : lis la fiche (30 s) et les briefs. Corrige seulement ce qui viole une règle dure (voir plus bas).
4. **Producteurs en parallèle** : un par brief, **3 au plus à la fois** (un seul PC). Pas de producteur sans brief : si `jobs/<job>/short-NN.brief.md` n'existe pas, le directeur l'écrit d'après `references/modeles.md` avant de lancer. Chacun travaille dans son propre dossier `jobs/<job>/short-NN/` (les scripts écrivent des fichiers temporaires dans le dossier courant : jamais deux producteurs dans le même).
5. **Boucle par Short** (rapide, peu de tokens : chaque agent écrit un rapport court, personne ne relit tout) :
   - a. Le producteur rend la **v1** MP4 + `qa.py` PASS.
   - b. **En parallèle** : `verification` (contrôle mesuré, `verif/rapport.md`) et `utilisateur` (regard de spectateur : ce qui est bien et pourquoi, dont le CTA, plus 3 corrections maximum, `user/rapport.md`).
   - c. Le producteur **révise une seule fois** (`producteur.md`, section « révision ») à partir seulement des sections « Pour le producteur » des deux rapports, et écrit `final.txt`. Pas de troisième tour.
   - d. `verification` contrôle le fichier de `final.txt` (si la v2 n'a pas été faite, c'est la v1 : pas de re-contrôle inutile).
   - e. `publication` : porte d'entrée de `publication.md` (PASS sur ce fichier), puis upload. Ne jamais publier une vidéo dont `verif/rapport.md` ne dit pas PASS.
   - Le rapport de l'utilisateur est lu et écrit dans le journal, mais il ne bloque pas la publication (choix du directeur : vitesse).
6. Un refus de publication (id de chaîne, quota, métadonnées) revient au bon agent, une seule fois. **Deux échecs sur un Short : l'abandonner et le dire** à l'utilisateur.
7. **Clôture** : un tableau court à l'utilisateur (Short, durée, URL, contrôle), puis le **rapport de fin de vidéo** : pourcentages de ressources (tokens par agent via `subagent_tokens`, « inconnu » si non mesurable), temps par étape (horodatages), qualité (qa.py, mesures.py, verdicts), et une solution pour la prochaine fois. Il va dans le journal Obsidian. Ligne dans `journal/sujets-realises.md` (fait par `publication`), entrée dans le journal Obsidian `CLAUDE/Journal Shorts UNOCLIPS.md`, et **mise à jour de ce skill** s'il y a une leçon (fichier `references/lecons.md`, une ligne par leçon + temps mesurés).

Prompt à donner à un agent : le chemin de son brief ou du job et rien d'autre. Il lit sa fiche d'agent et les références. Ne recopie jamais de fichiers dans le prompt.

## Règles dures (valables pour tous)
- **Originalité** : on copie la **recette** (accroche, durée, rythme, débit de voix, style de sous-titres, ambiance sonore, structure du titre, hashtags), jamais le contenu : ni images, ni voix, ni musique protégée, ni scénario mot pour mot d'un autre créateur. Mode `clip` : seulement les vidéos longues que l'utilisateur a nommées ou que la veille a trouvées, avec le crédit de la source dans la description.
- **Musique** : uniquement libre de droits (catalogue de `references/audio.md`) avec crédit dans la description. **Bruitages** : uniquement la liste autorisée de `references/audio.md`.
- **Mesure, pas d'oreille** : personne ne peut écouter. On mesure (`scripts/qa.py`) et on le dit. L'utilisateur écoute après coup.
- **Publication** : uniquement sur la chaîne UNOCLIPS (id vérifié avant chaque upload), via le MCP `youtube-studio-publisher`. Privé d'abord, public seulement si `qa.py` donne PASS et si le brief dit `publier: public`. Environ **6 uploads par jour au plus** (quota Google, à vérifier dans la console).
- **Suppressions** : rien n'est supprimé sans que l'utilisateur ait nommé les fichiers. Exception de `CLAUDE.md` global : la vidéo source téléchargée du job `clip` en cours.
- **Stockage** : tout dans le dépôt `clip-pipeline` (`renders/`, `jobs/`, `analyse/`). Pas de dépendance à la clé USB.
- **TikTok** : aucun outil de publication branché. La veille TikTok passe par le navigateur intégré (peut être refusée). L'équipe prépare le MP4 et le texte, l'upload TikTok reste manuel tant que l'utilisateur n'a pas branché un outil.

## Qui utilise quel skill du dépôt (chacun a un rôle)
- `claude-video` n'est **pas** un Skill invocable (pas de `SKILL.md` à sa racine : l'appel `Skill` échoue). Ses sous-skills se lisent avec `Read` sur `C:\Users\Anas Ait Lamine\.claude\skills\claude-video\skills\<nom>\SKILL.md`.
- `analyste` : `Read` de `C:\Users\Anas Ait Lamine\.claude\skills\claude-video\skills\video-analyze\SKILL.md` pour regarder une source.
- `producteur` : `ponytail` (code de rendu le plus court), `claude-shorts` (recadrage, sous-titres animés, transcription), `clip-shorts-fast` (mode `clip` : pipeline complet) ; en mode `clip`, `Read` de `video-caption` et `video-enhance-audio` (même dossier `claude-video\skills\`).
- `verification` : `ponytail-review` (invoqué par elle, plus par `producteur` ni `publication`).
- `utilisateur` : aucun skill ; il regarde et note.
- `publication` : `clip-shorts-fast` (règles de publication).
- Directeur, une fois par semaine : `ponytail-audit`, `ponytail-debt`, `ponytail-gain` sur `whatif/` et `scripts/`.
Ne charger que ce que l'étape demande (règle de l'utilisateur), mais aucun skill n'est laissé sans emploi.

## Outils du skill (`scripts/`)
- `veille.py` : Shorts populaires et récents (hashtags `#tag`, chaînes `@nom`, recherche), vues/jour, taille de chaîne, débit de voix, hashtags.
- `observe.py URL` : planche d'images + coupes/10 s + niveau sonore d'un Short de référence, sans le télécharger.
- `mesures.py MP4 [--out dossier]` : en un appel, les images aux instants clés (hook, milieu, fin − 0,6 s), les coupes, le volume par tranche de 5 s, l'écrêtage. Sortie JSON, aucune opinion. Utilisé par `verification`.
- `qa.py MP4 [--scene fichier.py]` : barrière qualité (1080×1920, H.264, AAC stéréo 48 kHz, −14 LUFS ±1, true peak ≤ −1 dBTP, silences, bruitages interdits). Code de sortie 0 = PASS.

Références : `references/modeles.md` (brief et fiche), `references/audio.md` (voix, musique, bruitages), `references/publication.md` (titres, description, hashtags, procédure d'upload), `references/lecons.md` (à tenir à jour).
