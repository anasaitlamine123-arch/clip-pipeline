# Factory : ce qui fonctionne (branche `factory-engine`)

Commandes, depuis la racine du dépôt (Python 3.12, aucune dépendance) :

```
python -m factory run                  # découverte des nouvelles vidéos des chaînes activées
python -m factory process <url>        # analyse d'une URL : plateforme, droits, garde de publication
python -m factory status               # historique par chaîne
python -m unittest discover -s tests -v
```

Dans Claude Code : `/factory` (sans URL) ou `/factory <url>`, défini dans `.claude/commands/factory.md`.

## Fonctionnel

- **Chaînes** : `config/channels.json`, cinq emplacements. Seule UNOCLIPS a un `channel_id` (vérifié via le connecteur YouTube). Les quatre autres sont des placeholders désactivés. Aucun identifiant n'est inventé.
- **Découverte** : métadonnées seulement, via yt-dlp sur la playlist « uploads » de la chaîne. Aucun téléchargement. Chaînes lues en parallèle, borné par `config/limits.json`. Une chaîne en erreur n'arrête pas les autres.
- **Anti-doublon** : `queue/processed.json`, clé `plateforme:identifiant`. Une vidéo vue sur deux chaînes n'est traitée qu'une fois. Écriture atomique.
- **Plateformes** : YouTube (watch, youtu.be, shorts, live), TikTok et Instagram Reels par URL. Les autres sont refusées.
- **Droits** : classes USER_OWNED, AUTHORIZED, LICENSED, PUBLIC_DOMAIN, LEGAL_EXCEPTION, UNKNOWN, PROHIBITED. Registre vide = UNKNOWN. AUTHORIZED ou LICENSED sans preuve écrite = UNKNOWN. Les permissions sont séparées (voir, analyser, télécharger, extraire, éditer, publier, usage commercial).
- **Publication** : `publish_gate` refuse tant que `config/publishing.json` ne contient pas `"auto_publish_authorized": true` (écrit par le propriétaire). Ce module n'envoie rien à YouTube.

## Non fait (volontairement)

- Téléchargement, découpe, sous-titres, rendu : pas encore branchés. Les outils existants du dépôt (`job-code/tools`, `whatif`, `remotion`) restent à relier.
- Publication : aucun envoi. Le connecteur YouTube existe dans la session, mais il n'est pas encore appelé par ce code.
- vidIQ : non autorisé, donc aucune statistique externe n'est utilisée.
- Modèles IA (Gemini ou autres) : non vérifiés, aucun adaptateur écrit.
- Garde de droits du dépôt : `config/rights.json` et `config/publishing.json` sont dans la PR #4, encore ouverte. Ce code les lit s'ils existent, sinon il applique UNKNOWN et la publication désactivée.

## Décisions à prendre par le propriétaire

1. Téléchargement de vidéos de tiers : les conditions de YouTube l'interdisent en principe. Limiter aux vidéos dont les droits sont inscrits dans le registre.
2. Publication automatique : à activer seulement par écrit, dans `config/publishing.json`.
3. Autres chaînes : remplacer les placeholders dans `config/channels.json` avec leurs identifiants réels.
