# Commande `rendu` : workflow des vidéos « What If » (code)

Référence de style : « Drive to the Moon » (`whatif/drive_milestones.py`, rendu `renders/whatif_drive2_improved.mp4`).
Quand l'utilisateur écrit `rendu` : produire une vidéo TERMINÉE (pas seulement un scénario). S'il donne un sujet, l'utiliser ; sinon proposer en une phrase deux concepts originaux, prendre le meilleur, tout réaliser. Ne pas publier sans demande.

## 1. Concept
Question comprise tout de suite, conséquence surprenante et montrable. Pas de sujet déjà dans `journal/sujets-realises.md`. Noter : question, accroche, étapes, révélation.

## 2. Histoire (35 à 45 s, anglais)
Image intrigante + phrase d'accroche dès le début. Chaque étape apporte une conséquence concrète. Finir en répondant vraiment à la question (révélation finale OU réponse immédiate puis explication surprenante). Voix à allure naturelle (ne pas accélérer).

## 3. Images
Choisir la forme : simulation, comparaison, changement d'échelle, chronologie, transformation, voyage. Ne pas recopier la route et la voiture pour chaque sujet ; garder l'identité (palette, « WHAT IF? », police Impact, fond espace). Un mouvement de caméra = une explication.

## 4. Contenu
Séparer faits, hypothèses du scénario, simplifications visuelles (les dire à l'écran si besoin, ex. « NOT TO SCALE »). Vérifier les chiffres (sources fiables). Tous les compteurs viennent d'une seule fonction du code. Pas de fausse précision ; une conséquence incertaine = « could / might ».

## 5. Code
Moteur existant : `whatif/engine.py` (voix, sous-titres `phrase_chunks` + `draw_caption2`, mixage `real_mix`, mastering `master`), `common.py` (Canvas/FFPipe), une scène par fichier. Séparer script (`LINES`, `GAPS`), données (constantes, `KF`), scènes (`draw`), réglages. Débogage rapide : `python scene.py --frames 1.0,5.0` (PNG), `--dry` (durée). Ne pas réécrire le moteur.

## 6. Textes et son
Sous-titres par unités de sens (2 à 5 mots), blanc contour sombre, jaune sur le mot clé. Un seul grand chiffre à la fois. Zone sûre TikTok/Shorts : sous-titres autour de y=1390, centre x=520, largeur ≤ 800 ; rien d'important à droite (x>940, y>900) ni en bas (y>1600) ; compteur sous la barre du haut. Voix claire, musique discrète (gain 0,26, baisse sous la voix), peu d'effets liés aux événements. Mastering : `master()` vise -15 LUFS, true peak ≤ -1,2 dBTP (cible de mixage, pas une exigence des plateformes).

## 7. Conclusion
Réponse satisfaisante, puis courte chute. Boucle vers le début si naturelle. Pas d'écran vide, pas de demande d'abonnement.

## 8. Contrôle et livraison
1080×1920, 30 i/s. Vérifier : images clés (contact sheet), son (LUFS, true peak, silences), sous-titres, chiffres, fin des phrases. Livrer : MP4 dans `renders/`, source dans `whatif/`, `renders/<nom>.publish.md` (titre, description, hypothèses, limites), ligne dans `journal/sujets-realises.md` et dans le journal. Je ne peux pas écouter l'audio : je le mesure et je le dis.

## Économie
Réutiliser composants et analyses, ne charger que les skills utiles (`ponytail`, `clip-shorts-fast` pour la publication), comptes rendus courts, aucun sous-agent inutile. Si un outil manque : dire précisément le blocage et ce qui est déjà fait.
