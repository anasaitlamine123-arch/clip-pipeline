# Rapport utilisateur : short-02 (gravity_off, 30 s)

- **Estimation** : estimé pour l'image (une planche par seconde, 0 à 31 s, où 30 et 31 s sont des copies de 29 s, plus les images pleine taille à 0, 1 et 2 s) ; mesuré pour le son (ebur128) ; le son et la synchro ne sont ni écoutés ni mesurés au-delà des niveaux.
- **Rétention** : je reste jusqu'à 14 s (premier vrai changement visuel : le décollage). Je swipe probablement entre 9 et 13 s (« Earth's surface pulls about… 9.8 m/s² » sur une rue presque figée) ou entre 17 et 19 s (silence sur image sombre).
- **Hook** (0 à 3 s) : 3/5. **Bien** : le titre WHAT IF GRAVITY OFF est en gros blanc, lisible dès 0 s, et la question vocale commence à 0,35 s, donc on sait en une seconde de quoi parle le Short. Limite : image très sombre, et les sous-titres fins se perdent sur les bandes du passage piéton (0 à 2 s).
- **Ennui** :
  - 0:09 à 0:13 : cinq secondes de texte scientifique sur une rue presque figée ; rien ne décolle encore.
  - 0:17 à 0:19 : pause de 2,6 s sans voix ni texte, image sombre ; c'est là que je peux swiper.
  - 0:23 à 0:26 : pause de 3 s sans voix ni texte, juste avant la question finale.
- **Fin / CTA** : 4/5. **Bien** : « WOULD YOU FLOAT OR FALL? » en gros jaune (FLOAT en cyan) puis « TELL ME BELOW. », dits à la voix (26,0 à 29,5 s) et affichés jusqu'à la dernière image ; la question appelle une réponse personnelle, donc un commentaire, et elle se lit sur téléphone. Le CTA est présent et lisible.
- **Son** : mesuré : −14,5 LUFS intégré (cible −14, écart 0,5 LU), true peak −3,9 dBFS, plage de dynamique 4,4 LU ; la fin descend à environ −35 LUFS momentanés (29,9 s). Les mesures ne séparent pas la voix de la musique : voix perdue ou non, je ne peux pas le dire.
- **Décision** : OK (avec les trois corrections ci-dessous ; ni Hook ni Fin sous 3/5).

## Pour le producteur
1. **0:17 à 0:20** : pause de 2,6 s sans voix ni texte, sur une image sombre. Correction : avancer BACK de 1,5 s (`remotion/src/gravity/GravityOff.jsx`, ligne 11, actuellement 20,0 s) et refaire le minutage de la voix avec `mix.py` pour que « Gravity returns » suive.
2. **0:23 à 0:26** : silence de 3 s, puis le carton « Gravity is back. » (`GravityOff.jsx`, ligne 499) apparaît à 26 s. Ce texte n'est pas dans le script (ligne 6 : « Gravity returns, and everything drops at once. »). Correction : faire apparaître ce carton à 23,0 s (fin de « drops at once. ») ou le supprimer ; à 26 s, ne garder que « WOULD YOU FLOAT OR FALL? ».
3. **0:14 à 0:15** : le décollage se lit comme une inclinaison de caméra (horizon penché, aucun repère de hauteur). Correction : pendant 14 à 15 s, faire reculer le sol ou un objet au premier plan pour donner une échelle de hauteur, sans changer l'heure du bruitage pop-large-in (14 s).
