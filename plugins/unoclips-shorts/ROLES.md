# Équipe Shorts UNOCLIPS : 5 agents qui travaillent en même temps

Une phrase de l'utilisateur → plusieurs Shorts publiés. Mode d'emploi complet : skill `equipe-shorts` (`skills/equipe-shorts/SKILL.md`). Mise à jour du 14 nov. 2026 (deux agents ajoutés ensuite : `verification` et `utilisateur`) : l'agent `qualite` est remplacé par un contrôle intégré à `publication` (copie dans `archive/agents/qualite.md`) et un agent `analyste` est ajouté (voir « Ce qui a changé »).

```
 DIRECTEUR (session principale) : lit la phrase, lance, relit, rend compte
        |
   analyste (haiku, high) ──► fiche de format + N briefs
                              |
              producteur ×N en parallèle (sonnet, 3 au plus) ──► un MP4 chacun
                              |
              verification (haiku, low) ──► mesures + liste de ce à refaire (retour au producteur)
                              |
              utilisateur (haiku, high) ──► regard d'un spectateur : rétention, hook
                              |
              publication ×N (haiku, low), lancée dès qu'un MP4 est prêt ──► Short public
```

| Agent | But unique | Fichier |
|---|---|---|
| `analyste` | Voir ce qui marche (chiffres + images), écrire la recette et les briefs | `agents/analyste.md` |
| `producteur` | Fabriquer UN Short fini à partir d'un brief | `agents/producteur.md` |
| `verification` | Analyse mesurée d'un Short rendu (image, son, rythme), liste exacte de ce que le producteur doit refaire ; ne modifie rien | `agents/verification.md` |
| `utilisateur` | Regarde le Short comme un spectateur moyen, dit où il swipe et ce qui ferait rester ; ne modifie rien | `agents/utilisateur.md` |
| `publication` | Contrôle mesuré indépendant (`qa.py`), texte, upload, vérification | `agents/publication.md` |

## Pourquoi ils travaillent vraiment en même temps
- Un producteur par brief, chacun dans son dossier (`jobs/<job>/short-NN/`) : pas de collision de fichiers.
- `publication` démarre sur le premier MP4 terminé pendant que les autres producteurs continuent.
- L'analyste de la fournée suivante peut tourner pendant ce temps.
- Aucun agent n'écrit dans un fichier partagé : les rapports reviennent au directeur.

## Règles
- On copie la **recette**, pas le contenu (voir le skill).
- **Publication automatique autorisée par l'utilisateur** (14 nov. 2026) : public après contrôle réussi, sur la chaîne UNOCLIPS uniquement. Refus de publier si `qa.py` ne donne pas PASS.
- Chaque agent a son modèle dans son fichier. Jamais Opus.
- Rapports courts (5 à 10 lignes), jamais de copie de fichiers dans la conversation.

## Modèles
Règle : le directeur choisit le modèle et l'effort à chaque lancement (paramètres `model` et `effort`), dans la plage de l'agent selon la difficulté de la tâche. Jamais Opus ni Fable. Détail dans `skills/equipe-shorts/SKILL.md`.

| Tâche | Plage (facile → difficile) |
|---|---|
| Scène de rendu, montage (`producteur`) | Haiku 5.5 (effort low–medium) → Sonnet 5.5 (effort high) |
| Veille, fiche, briefs (`analyste`) | Haiku 5.5 effort low → Haiku 5.5 effort high |
| Mesures et liste à refaire (`verification`) | Haiku 5.5 effort low → Haiku 5.5 effort high |
| Regard de spectateur (`utilisateur`) | Haiku 5.5 effort low → Haiku 5.5 effort high |
| Contrôle, titres, description, hashtags, upload (`publication`) | Haiku 5.5 effort low → Haiku 5.5 effort medium |
| Directeur | modèle de la session (Sonnet) |
| Audit hebdomadaire du code (`ponytail-audit`, `ponytail-debt`, `ponytail-gain`) | Sonnet 5.5, une fois par semaine |

## Ce qui a changé le 14 nov. 2026
- `qualite` (Haiku) → intégré à `publication`, avec `scripts/qa.py` (mesures réelles) au lieu d'une lecture.
- `analyste` ajouté : la veille et la recette étaient demandées par l'utilisateur et n'avaient aucun agent.
- `publication` publie (avant : jamais). Producteur : brief + QA obligatoire.
- Enregistrement des agents : jonction `.claude/agents` vers ce dossier (à vérifier après relance de la session).
