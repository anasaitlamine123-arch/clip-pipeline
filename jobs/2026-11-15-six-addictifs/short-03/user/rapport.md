# Rapport utilisateur : short-03 (What if Earth lost its magnetic field?)

- **Estimation** : estimé. Je vois 1 image par seconde (22 images) et lis des mesures (LUFS, crêtes, silences) ; je n'entends pas le Short. Le texte affiché suit l'ordre de la voix (7 phrases relues image par image).
- **Rétention** : je reste jusqu'à 21 s (fin) ; je swipe probablement entre 0:03 et 0:07.
- **Hook** (0 à 3 s) : 4/5. **Bien** : la question « WHAT IF EARTH LOST ITS FIELD? » est écrite en gros, lisible dès 0 s et complète à 1 s, et la voix la dit en même temps ; une question courte sur la Terre donne envie d'avoir la réponse.
- **Ennui** : 0:03 à 0:07, la bulle et le compteur (50 µT) ne bougent plus ; seule la légende change, et rien d'autre à voir avant l'arrivée du vent.
- **Fin / CTA** : 4/5. **Bien** : « Would you notice? » demande un avis personnel, et « COMMENT BELOW » en jaune apparaît à 19,5 s et reste à l'écran jusqu'à la fin (environ 1,7 s), donc lisible et dans la zone de sécurité.
- **Son** : intégré −14,2 LUFS (cible −14, mesuré), crête vraie −4,0 dBFS, LRA 1,8 LU, aucun blanc de plus de 0,3 s (seuil −40 dB). Voix perdue : non mesurable ici (pas de piste voix séparée dans le MP4) ; je ne peux pas dire si la voix passe sous la musique.
- **Décision** : OK (Hook 4/5, Fin 4/5).

## Pour le producteur
1. `0:03` : la bulle et le compteur sont figés environ 4 s. Correction : faire partir les traits de vent solaire pendant la phrase 2 (vers 0:03), au lieu de la phrase 3 (vers 0:07).
2. `0:16` : « 0 µT » n'est affiché qu'environ 0,5 s, en rouge sombre, presque illisible. Correction : tenir « 0 µT » en pleine opacité pendant 1,5 s (`whatif/s_magnetic_field_03.py`, ligne 287 : `T[5] - 0.1` → `T[5] + 1.2`) et décaler l'apparition du titre « MARS » de la même durée, pour éviter le chevauchement en haut.
