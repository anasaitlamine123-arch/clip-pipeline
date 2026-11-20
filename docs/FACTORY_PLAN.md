# Plan « YouTube Automation Factory » pour clip-pipeline

**Statut : plan uniquement.** Rien d'activé : aucun workflow, aucun token, aucune publication, aucun service payant.
Date : 2026-11-20. Source : cahier des charges V3.0 collé dans la session. Sa partie 5 (« YouTube Research Engine ») est absente du texte collé.

## 1. Ce que le dépôt fait déjà

| Module du cahier | Équivalent existant |
|---|---|
| Recherche et veille (agent 2) | `analyse/veille.py`, `analyse/observations/`, `analyse/fiches/` |
| Analyse de vidéo longue et découpage en Shorts (agent 6) | `plugins/unoclips-shorts/skills/claude-shorts/scripts/` (detect_content, snap_boundaries, transcribe, compute_reframe), `claude-video/scripts/segment_scorer.py`, `topic_segmenter.py` |
| Montage et rendu (agent 7) | `whatif/engine.py`, `whatif/common.py`, `job-code/tools/render_shorts_fast.py`, `remotion/` |
| Sous-titres | `job-code/tools/captions.py`, `claude-video/references/captions.md` |
| Contrôle qualité (agent 9) | `qa.py` (cité dans `WORKFLOW.md`), `renders/*_qa/qa.txt` |
| Publication (agent 10) | `job-code/tools/upload_batch.py`, `plugins/unoclips-shorts/agents/publication.md` |
| Orchestrateur (agent 1) | `plugins/unoclips-shorts/agents/chef.md`, skill `equipe-shorts` |
| Analyste et idées (agents 2 et 4) | `plugins/unoclips-shorts/agents/analyste.md` |
| Simulateur d'audience (agent 12) | `agents/verification.md`, `agents/utilisateur.md` (partiel) |
| Journal et leçons | `journal/`, `plugins/unoclips-shorts/skills/clip-shorts-fast/references/lessons.md` |

Les dossiers `src/`, `config/` et `queue/` du cahier feraient double emploi avec ces modules. Le plan est donc de les étendre, pas de les dupliquer.

## 2. Manques

- **Analytics** : aucune récupération des statistiques YouTube (YouTube Analytics API). L'agent 11 n'existe pas.
- **File d'attente et planification** : pas de `queue/`. `journal/` en tient lieu en partie.
- **Limites de ressources** : pas de `config/limits.json` (budget d'appels, nombre de relances, stockage).
- **Protection de `main`** : impossible sur ce plan GitHub pour un dépôt privé (l'API renvoie 403). La règle doit donc être respectée à la main : tout passe par une PR.

## 3. Points à trancher (rien de cela n'est fait)

1. **Publication automatique.** Le dépôt dit « rien n'est publié sans accord ». Le cahier demande la planification automatique. À choisir : validation par lot, ou publication automatique.
2. **Token YouTube.** À stocker comme secret de l'environnement cloud, jamais dans le dépôt. Approbation explicite requise (voir `CLOUD_PLAN.md`).
3. **Téléchargement de vidéos YouTube.** `.github/workflows/cloud-test.yml` télécharge une vidéo publique avec yt-dlp. Les conditions d'utilisation de YouTube interdisent en principe le téléchargement hors de leurs fonctions. Pour la recherche, passer par l'API (métadonnées, transcriptions). Pour le découpage, se limiter aux vidéos dont vous avez les droits.
4. **Médias suivis par git.** 73 fichiers média (mp4, mp3, wav) sont versionnés, alors que le `README.md` dit que les médias ne le sont pas. Liste à valider avant tout nettoyage. Rien n'a été supprimé.
5. **Licences audio.** `audio/SOURCES.md` couvre les CC0 et CC BY. `BIBLIOTHEQUE_CLIPPING` n'est pas vérifiée (voir `CLOUD_PLAN.md`).

## 4. Ordre proposé, si validé

1. Ajouter `config/limits.json` avec des valeurs à choisir.
2. Définir le format de `queue/` (JSON compact) et l'aligner sur `journal/`.
3. Ajouter un module d'analytics en lecture seule, après approbation du token.
4. Workflows GitHub Actions en `workflow_dispatch` uniquement (déclenchement manuel, pas de cron) tant que la publication n'est pas validée.

Rien de ce plan n'a été exécuté ni testé. C'est un document.