- **Estimation** : mesuré pour le son (LUFS, true peak) et le mouvement (écart entre images) ; estimé pour le rythme, l'ennui et les légendes ; non écouté (voix, bruitages, synchro).
- **Rétention** : je reste jusqu'à 21 s ; je swipe probablement entre 22 s et 25 s (marche arrêtée, compteur bloqué à 10 935 m), et je reste jusqu'au bout seulement si la question m'accroche.
- **Hook** (0 à 3 s) : 4/5. **Bien** : « What if the ocean drained in one night? » avec OCEAN DRAINED en gros dès 0 s, et le compteur de profondeur qui tourne dès la première image. **Pourquoi** : une question sur un fait impossible donne une raison de rester, et le mouvement montre tout de suite que la scène avance.
- **Ennui** : 2 à 4 s : aucune légende pendant que la voix dit « By morning, » (le texte n'apparaît qu'à 4 s ; estimé).
- **Ennui** : 21 à 29 s : compteur bloqué à 10 935 m depuis 21 s ; à partir de 25 s le fond est presque figé (écart entre images environ deux fois plus faible qu'avant, mesuré), il ne reste que du texte.
- **Fin / CTA** : 4/5. **Bien** : « Would you dare walk to the bottom? » en jaune, gros, de 24 s jusqu'à la dernière image, avec « COMMENT BELOW. » en cyan. **Pourquoi** : une question qui demande un avis invite à répondre en commentaire, et le texte reste lisible jusqu'au bout.
- **Son** : −14,7 LUFS intégrés (cible −14 ±1), true peak −3,9 dBTP, plage dynamique 5,1 LU, pas de silence de plus de 0,8 s (qa.py). Voix perdue sous la musique : non mesurable ici (les mesures ne séparent pas voix et musique dans le MP4) ; à écouter.
- **Décision** : OK (hook et fin à 4/5 ; la correction 1 est une erreur factuelle à régler avant la mise en ligne).

## Pour le producteur
1. `0:18` : l'étiquette « AVERAGE OCEAN DEPTH » s'affiche à 4 565 m. Elle est fausse : la moyenne est de 3 682 m, et la voix la dit à 0:10. Correction : supprimer ce libellé à 0:18 ; garder « MARIANA TRENCH » à 10 935 m, qui est juste.
2. `0:21` à `0:29` : la marche s'arrête à 0:21 (compteur bloqué à 10 935 m), contraire à la règle du brief (aucun plan fixe > 1,5 s ; qa.py ne le voit pas). Correction : garder un léger déplacement de caméra jusqu'à 0:29 (avance lente du sol et de la pente), sans changer la valeur finale du compteur.
3. `0:02` à `0:04` : la légende « By morning, » n'apparaît qu'à 0:04, donc rien à lire pendant la voix. Correction : caler « By morning, » sur le début de la ligne 2 (vers 0:02, estimé). Et l'impact `impact-deep-hard` est prévu à 0:24, soit 2 s après « about 11 kilometers » (lu vers 0:20) : le déplacer à 0:20 (à vérifier à l'écoute).
