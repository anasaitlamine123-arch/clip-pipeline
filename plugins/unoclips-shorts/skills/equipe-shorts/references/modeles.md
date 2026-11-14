# Modèles : fiche de format et brief

Deux fichiers, rien d'autre. Courts : un agent les lit en entier à chaque fois.

## 1. Fiche de format (écrite par `analyste`) : `analyse/fiches/<AAAA-MM-JJ>_<niche>.md`

```
# Fiche : <niche> (<date>)
Sources : <commandes veille.py utilisées> ; Shorts observés : <3 à 5 URLs>
Limites : <ce qui n'a pas pu être mesuré : TikTok, musique exacte, etc.>

## Ce qui marche (chiffres)
- Durée : médiane X s (fourchette a-b). Vues/jour des meilleurs : ...
- Débit de voix : médiane X mots/min  → TEMPO à régler
- Coupes : X par 10 s ; niveau sonore des références : X LUFS (écart X LU)
- Titres : forme, longueur, % avec « ? », ouvertures fréquentes
- Hashtags : les 5 les plus fréquents + 3 propres à la niche

## Recette (ce qu'on reprend)
1. Accroche : formule + 3 exemples réels (premiers mots) 
2. Structure : seconde par seconde (0-2 accroche, ..., fin)
3. Image : style, cadrage, effets à l'écran (jauges, sources, chiffres)
4. Sous-titres : police, couleur, taille, position, groupes de mots, mot en couleur
5. Voix : sexe, ton, débit → voix Edge TTS proposée
6. Musique : ambiance + niveau relatif → morceau du catalogue
7. Bruitages : densité, moments → ids autorisés
8. Fin : boucle / chute / question

## Ce qu'on ne copie pas
- <images, texte, voix, musique identifiés dans les références>

## Concepts originaux (N)
1. <question ou idée>, pourquoi elle marche, ce qui la rend différente
```

## 2. Brief d'un Short (écrit par `analyste`, lu par `producteur`, `publication`) : `jobs/<job>/short-NN.brief.md`

```
# Brief short-NN
job: <AAAA-MM-JJ-slug>
mode: code | clip   (code = défaut : vidéo originale générée ; clip = seulement si l'utilisateur ou la veille nomme une vidéo longue à découper)
fiche: analyse/fiches/<...>.md   (OBLIGATOIRE, jamais « aucune » : sans fiche, l'analyste en écrit une d'abord)
concept: <une phrase>
accroche (0-2 s, mot pour mot): <phrase dite> | texte affiché en grand: <mots à l'écran dès 0 s>   (OBLIGATOIRE, les deux non vides ; la phrase dite est identique à la ligne 1 du script ; s'il y a un écart, le script prime)
durée cible: <s>  (Shorts : 20 à 45 s ; jamais plus de 60)
rythme: aucun plan fixe > 1,5 s   (OBLIGATOIRE : l'image change, bouge ou zoome au moins toutes les 1,5 s)
script (anglais, une ligne par phrase de voix, avec les chiffres vérifiés + source):
  1. ...
fin: <question ou appel à commenter, mot pour mot ; dite ET affichée jusqu'à la dernière image>   (OBLIGATOIRE, non vide ; c'est la dernière ligne du script)
voix: <voix Edge>, TEMPO <x> (cible <x> mots/min)
image: <forme : simulation | comparaison | échelle | chronologie | transformation | voyage ; éléments>
sous-titres: <style de la fiche ; mot(s) en couleur>
musique: <morceau du catalogue> + raison ; music_gain: auto
bruitages: <ids autorisés> aux moments <mots/instants>
scène: <chemin de la scène ; rempli par le producteur à la fin, lu par publication pour `qa.py --scene`>
mp4: <chemin absolu dans renders/, écrit avec des barres obliques (C:/Users/.../renders/x.mp4) ; rempli par le producteur>
source (mode clip): <URL + moments> ; crédit à mettre
public: made_for_kids: oui|non ; contains_synthetic_media: oui|non
publier: public | prive
titre candidat: <≤ 60 caractères>
hashtags: <3 à 5>
originalité: <ce qui diffère des références>
```

Règles : un brief où `accroche` (dite + affichée), `fin`, `rythme` ou `fiche` est vide ou « aucune » est refusé par le producteur et renvoyé à l'analyste ; un seul gros moment par Short ; accroche dans les 2 premières secondes ; faits vérifiés (une conséquence incertaine = « could / might ») ; pas de fausse précision.
