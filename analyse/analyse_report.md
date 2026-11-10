# Analyse : 20 clips de streamers faits par des clippeurs (test)

Source : 20 vidéos courtes (11 à 91 s) trouvées par recherche YouTube, surtout autour d'iShowSpeed (Tower of Hell, Geometry Dash, Squid Game, War Thunder...). Téléchargées en 720p max dans `D:\CLAUDE_SETUP\ANALYSE\clips\`. Mesures dans `stats.csv` / `stats.json`. Planches de contact (12 images par clip) dans `sheets\`.

Limite : c'est un test. Je n'ai pas écouté les sons, et je n'ai regardé que 8 planches sur 20 à l'œil. Les chiffres de coupe viennent d'un détecteur de changement de plan (seuil 0,30), qui rate les changements de sous-titres.

## Mesures (20 clips)

- Durée : 11 à 91 s, médiane ~35 s. Format : 1280x720 la plupart (certains 854x472 et 1036x720).
- Coupes (changements de plan détectés) : de 0 à 54 par clip ; les plus rythmés font 0,7 à 1,3 coupe par seconde (ig8cXkYfQMM, 605z1quEpwE, IqXzSMARCHs, qDNGqCdOXjs). Beaucoup de clips font 0 à 2 coupes : un seul plan, le rythme vient du zoom, des sous-titres et du son.
- Loudness intégrée : de -0 à -30 LUFS, très dispersée. Un clip (ig8cXkYfQMM) est à 0 LUFS, donc écrêté. Les autres sont entre -3 et -30. Pas de norme commune chez les clippeurs ; notre -12 LUFS reste raisonnable.

## Ce qui se voit sur les planches

1. **Le streamer reste visible en permanence** : webcam en gros plan ou en incrustation dans un coin, jeu en plein écran derrière (Tower of Hell, Geometry Dash, War Thunder). C'est notre mise en page empilée, en plus simple.
2. **Gros plan de réaction** sur les pics (cris, grimaces) avec zoom rapide, puis retour au jeu. C'est le schéma le plus fréquent.
3. **Effets de montage** : noir et blanc (IqXzSMARCHs, 9Fr-ihuFE_U, un clip « VHS »), fond rose ou couleur forte, cadres de sous-titres.
4. **Sous-titres** : sur les clips où on en voit, ils sont en majuscules blanches ou jaunes, avec une police de jeu (Geometry Dash : « THAT WAS A PRETTY HARD JUMP », « NEW BEST! » en jaune). Les clips plus « news » mettent un titre en bas de l'écran avec un petit logo.
5. **Watermarks** : beaucoup mettent leur nom de chaîne en petit (activesufi, ShowSpeed). Nous n'en mettons pas.

## Conséquences pour nos Shorts

- Garder la webcam visible et le plan de réaction sur chaque pic. C'est déjà le cas.
- Netteté : les sous-titres doivent être dessinés plus net (c'est le point « reclip » de l'utilisateur).
- Rythme : nos clips ont plus de sous-titres que de coupes. Pour rester au niveau des plus rapides, ajouter un zoom ou une coupe au moins toutes les 2 secondes sur les pics.
- Son : viser -12 LUFS, et ne pas écrêter (pas 0 LUFS comme certains clips populaires).
