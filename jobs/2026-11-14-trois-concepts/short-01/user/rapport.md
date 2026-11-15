**Estimation** : mesuré (LUFS, crête, images à 1 s et 0,5 s, durée 26,3 s) ; estimé (rétention, notes, impressions de spectateur). Non écouté : voix, musique, bruitages.
**Rétention** : je reste jusqu'à 21 s (les flèches de l'est, les villes et la jauge qui tombe à zéro me gardent) ; je swipe probablement entre 22 s et 26 s (fin sur un globe fixe avec le même titre).
**Hook** (0 à 3 s) : 4/5. **Bien** : « WHAT IF THE EARTH STOPPED SPINNING? » est en grand dès 0 s et se lit en une seconde ; **pourquoi** : une question que tout le monde se pose donne tout de suite une raison de rester pour la réponse.
**Ennui** : 0:19 à 0:21 : les flèches vers les pôles ne bougent pas pendant 3 s, seul le sous-titre change.
0:22 à 0:26 : le globe est fixe avec le même titre « HOLD ON, OR FLY? » pendant 4 s, sans image nouvelle au moment du CTA.
**Fin / CTA** : 4/5. **Bien** : « Would you hold on, or fly? Comment below. » reste en jaune et lisible jusqu'à la dernière image ; **pourquoi** : un choix binaire se répond en un mot, et « COMMENT BELOW » dit quoi faire.
**Son** : mesuré : −14,1 LUFS intégrés (cible −14, bon), crête −3,9 dBFS (pas d'écrêtage), LRA 2,3 LU (dynamique très plate). Voix perdue sous la musique : non mesurable (pas de pistes séparées), non écouté.
**Décision** : OK (hook 4/5, fin 4/5).

## Pour le producteur
1. 0:19 à 0:21 (ligne 7, « Speed falls toward the poles ») : les flèches restent fixes. Correction : dans `whatif/s_earth_stop_01.py`, raccourcir les flèches blanches de l'équateur (longues) vers les pôles (courtes) pendant la ligne 7, pour que l'image change pendant ces 3 s.
2. 0:22 à 0:26 (CTA) : globe fixe pendant 4 s. Correction : faire tourner le globe d'environ 30° (variable `th`) sur 0:22 à 0:26, pendant que « HOLD ON, OR FLY? » reste affiché.
