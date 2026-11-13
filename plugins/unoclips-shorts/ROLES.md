# Équipe Shorts UNOCLIPS : version économe

Trois agents seulement, au lieu de huit. Chaque agent coûte son propre démarrage de contexte, donc moins d'agents = moins de tokens.

```
        DIRECTEUR (la session principale : scénario, décisions, présentation)
                 /                  \
        publication (haiku)     qualite (haiku)
                 \                  /
                 producteur (sonnet : image + son + montage)
```

## Règles
- Le **scénario** reste dans la session principale : pas de sous-agent pour écrire 6 phrases.
- Un seul sous-agent de production (image, son et montage ensemble) : il ne rechargera pas les fichiers en double.
- `qualite` et `publication` tournent en parallèle, après la production.
- **Personne ne publie sans l'accord écrit de l'utilisateur.**

## Déroulé
1. Directeur : lignes validées (scénario inline).
2. `producteur` : MP4 final.
3. En parallèle : `qualite` (contrôle) et `publication` (titres et description).
4. Directeur : présentation à l'utilisateur, puis upload en privé seulement après accord.

## Router de modèles (économique, sans Opus)

Par défaut : **Haiku 5.5**. Sonnet 5.5 seulement quand la tâche change du code ou demande du jugement créatif. Opus : jamais.

| Tâche | Modèle | Règle |
|---|---|---|
| Contrôle qualité (son, images, sous-titres) | Haiku 5.5 | Toujours. |
| Titres, description, hashtags | Haiku 5.5 | Toujours. |
| Montage et mux (ffmpeg) | Haiku 5.5 | Toujours. |
| Scénario (hook, lignes, fin) | Sonnet 5.5 | Une fois par vidéo, dans la session. |
| Code de rendu (image, son) | Sonnet 5.5 | Seulement si le code change. |
| Revue de code (`ponytail-review`) | Haiku 5.5 | Petits changements. Sonnet seulement pour une revue de plusieurs fichiers. |
| Audit du dépôt (`ponytail-audit`) | Sonnet 5.5 | Une fois par semaine. |

Le modèle de la session principale se change avec `/model`. Les agents gardent le modèle indiqué dans leur fichier.
