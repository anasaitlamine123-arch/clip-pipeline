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
