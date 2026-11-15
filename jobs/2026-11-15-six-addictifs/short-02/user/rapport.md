# Rapport utilisateur : short-02 (What if Earth had rings like Saturn?)

- **Estimation** : mesuré (images 1/s, LUFS, true peak, LRA, 21,5 s, 1080×1920, 30 i/s) ; estimé (le plaisir et la rétention ; rien n'a été écouté, et voix et musique ne sont pas séparables dans le mix).
- **Rétention** : je reste jusqu'à 21,5 s ; je swipe probablement entre 3,5 s et 5 s, quand l'image ne bouge plus et que seul le texte change.
- **Hook** (0 à 3 s) : 4/5. **Bien** : la question « WHAT IF EARTH HAD RINGS? » est en gros, lisible dès 1 s, et l'anneau apparaît à 1 s ; **pourquoi** : une question concrète crée l'attente, et la réponse visuelle arrive tout de suite.
- **Ennui** : 0:03 à 0:05 : Terre et anneau identiques, seule la légende change (« SATURN'S RINGS STRETCH », « ABOUT 270,000 ») ; rien ne bouge pendant 2 s.
- **Ennui** : 0:18 à 0:21 : creux sans titre à 0:18, puis image figée de 0:19 à 0:21 où seule la légende jaune change ; l'écran final tient 2,5 s sans mouvement.
- **Fin / CTA** : 4/5. **Bien** : « LOOK UP OR HIDE? » pose un choix simple, et « COMMENT BELOW » apparaît en jaune à 0:20, lisible ; **pourquoi** : un choix binaire se répond en un mot, donc on commente sans effort.
- **Son** : −14,0 LUFS intégré (mesuré), true peak −4,0 dBFS, LRA 1,0 LU ; voix perdue non mesurable (un seul mix) ; fondu final d'environ 0,8 s, la voix s'arrêtant vers 20,7 s d'après l'énergie mesurée.
- **Décision** : OK (Hook 4/5, Fin 4/5).

## Pour le producteur
1. 0:03 à 0:05, Terre et anneau figés. Correction : dans `draw()` de `whatif/s_saturn_rings_02.py`, ajouter un zoom avant de 1,00 à 1,08 sur la Terre et l'anneau entre 3 s et 5 s ; le zoom global actuel (5 % sur 21 s) est invisible.
2. 0:18, titre absent, creux d'une seconde. Correction : afficher « LOOK UP OR HIDE? » sur le mot « look » (vers 0:18) au lieu de 0:19.
3. 0:19 à 0:21, écran final figé. Correction : appliquer `big()` (déjà défini dans le fichier) à « COMMENT BELOW » à son apparition (0:20) pour un pop visible.
