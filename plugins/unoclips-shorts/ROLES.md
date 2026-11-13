# Équipe Shorts UNOCLIPS : rôles et hiérarchie

Une pyramide. Le sommet décide, la base produit. Les rôles du même étage tournent en parallèle.

```
                 DIRECTEUR (chef d'équipe : la session principale)
                              |
            PUBLICATION & MARKETING  (publication-marketing)
                    /                    \
     SOUS-TITRES & TEXTES        QUALITÉ
     (sous-titres)               (testeur-son, testeur-image)
                    \                    /
        PRODUCTION (scenariste, image-producteur,
                    son-producteur, monteur)
```

## Règles communes
- Une vidéo passe par la base (production) avant les étages supérieurs.
- Les testeurs ne modifient rien : ils lisent, mesurent et rendent un rapport.
- **Personne ne publie sans l'accord écrit de l'utilisateur.** Le rôle publication-marketing prépare seulement.
- Chaque rapport court : ce qui est OK, ce qui ne l'est pas, la correction proposée.

## Production (base, en parallèle)
| Rôle | Fichier | Fait quoi | Modèle |
|---|---|---|---|
| scenariste | `agents/scenariste.md` | Concept, hook en 2 s, 5 à 7 phrases, boucle de fin | sonnet |
| image-producteur | `agents/image-producteur.md` | Rendu visuel avec `whatif/*.py` | sonnet |
| son-producteur | `agents/son-producteur.md` | Voix, bruitages réels, musique, mixage −14 LUFS | sonnet |
| monteur | `agents/monteur.md` | Assemblage audio + vidéo, MP4 final | haiku |

## Qualité (étage du milieu)
| Rôle | Fichier | Fait quoi | Modèle |
|---|---|---|---|
| testeur-son | `agents/testeur-son.md` | Niveau, crêtes, synchro des bruitages, silences | haiku |
| testeur-image | `agents/testeur-image.md` | Images clés, zone sûre, texte lisible, boucle | haiku |
| sous-titres | `agents/sous-titres.md` | Découpage et timing des sous-titres, fautes | haiku |

## Publication & marketing (sommet)
| Rôle | Fichier | Fait quoi | Modèle |
|---|---|---|---|
| publication-marketing | `agents/publication-marketing.md` | Titres, descriptions, hashtags, crédits musique, plan de publication. Ne publie jamais. | sonnet |

## Déroulé d'une vidéo
1. Le directeur lance `scenariste`.
2. `image-producteur` et `son-producteur` tournent en parallèle, puis `monteur`.
3. `testeur-son`, `testeur-image` et `sous-titres` tournent en parallèle.
4. `publication-marketing` prépare titres et description.
5. Le directeur te présente la vidéo et le plan. Tu valides. Seulement alors : upload en privé, puis public si tu le demandes.
