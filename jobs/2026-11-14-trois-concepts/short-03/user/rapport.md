- **Estimation** : mesuré (durée 25,97 s, 1080×1920, −14,5 LUFS intégrés, vrai pic −3,8 dBFS, planches 1 image/s) ; estimé (rétention, ennui, lecture du texte). Son non écouté.
- **Rétention** : je reste jusqu'à 26 s ; je swipe probablement entre 17 s et 21 s (la pièce est presque immobile pendant « air drag » et « 400 km »).
- **Hook** (0 à 3 s) : 4/5. **Bien** : le titre « DROP A COIN FROM THE ISS » est gros et lisible dès 0 s, avec l'ISS reconnaissable à l'image ; **pourquoi** : le sujet est compris sans son ni lecture d'une phrase, donc on a une raison de rester.
- **Ennui** :
  - 0:08–0:10 : « KILOMETRES A SECOND. » reste deux secondes et la pièce ne bouge pas ; rien de neuf pendant le chiffre.
  - 0:17–0:21 : « AIR DRAG SLOWLY LOWERS » puis « 400 KILOMETRES UP » ; la pièce est presque au même endroit de 0:18 à 0:21, c'est le passage le plus lent.
- **Fin / CTA** : 4/5. **Bien** : « DID YOU EXPECT THAT? / COMMENT BELOW » reste lisible en gros jaune pendant les 4 dernières secondes ; **pourquoi** : la question oui/non donne un commentaire facile à écrire.
- **Son** : −14,5 LUFS intégrés (0,5 dB sous la cible −14), vrai pic −3,8 dBFS (pas d'écrêtage), LRA 1,5 LU (niveau très stable) ; ces mesures ne séparent pas voix et musique, donc la voix perdue ou non reste non vérifiée ; débit vocal non confirmé (brief 1,08, défaut de la scène 1,25).
- **Décision** : OK (hook 4/5, fin 4/5).

## Pour le producteur
1. **0:17–0:21** : la pièce descend à peine (presque fixe de 0:18 à 0:21) pendant « air drag » et « 400 km ». Correction : dans `whatif/s_iss_coin_03.py`, faire continuer la chute de la pièce pendant les lignes 6 et 7 pour qu'elle bouge à chaque seconde.
2. **0:08–0:10** : « KILOMETRES A SECOND. » tenu deux secondes, pièce immobile. Correction : faire glisser la pièce légèrement vers la droite pendant 0:08–0:10 ; ne pas changer le timing de la voix.
