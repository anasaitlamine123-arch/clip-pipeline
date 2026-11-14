# Fiche : science animée par le code, Shorts en anglais (2026-11-14, job 2026-11-14-shorts-en)
Sources : `veille.py UCiqwtYd7L72hpsLVSa9NqIQ --max-age 365 --top 15` (39 trouvés, 15 analysés) ; `veille.py "#whatif" "#sciencefacts" "#physics" "#scalecomparison" "#datavisualization" --max-age 90 --top 24 --hooks` (184 trouvés, 19 analysés ; sauvé dans analyse/veille/2026-11-14_whatif.md, qui REMPLACE la veille du matin du même nom, déjà résumée dans `2026-11-14_whatif-espace.md`) ; Shorts observés (observe.py + sheet.png + frame2.png de BKB) :
- https://www.youtube.com/shorts/qjznxPtWCxk (BKB, 3D « What If », 32 s) : MODÈLE PRINCIPAL
- https://www.youtube.com/shorts/sOSvxzJPfEU (Alternate Outcomes Animations, simulation « What if » avec compte à rebours, 45 s)
- https://www.youtube.com/shorts/U8d5QKXGcEs (facto Ayush, explication avec vidéos réelles/IA, 21 s)
- https://www.youtube.com/shorts/5_goySD1b5k (NeoShortx, 24 s) : extrait de télévision réutilisé, PAS un modèle de recette ; compté seulement pour son niveau sonore.
Limites : débit de voix NON mesuré (sous-titres automatiques en 429 sur observe.py, relancé une fois après 2 minutes : toujours 429 ; Alternate Outcomes n'a pas de voix : `none`) ; musique et bruitages non écoutés ; police et position des textes lues sur planche et sur une image de 540 px (BKB), tailles approximatives ; TikTok non analysé (page `tiktok.com/tag/whatif` ouverte dans le navigateur intégré : page vide, aucun contenu lisible) ; 4 Shorts observés ; veille limitée à 19 Shorts analysés sur 184 trouvés.

## Constat chaîne UNOCLIPS (veille.py, vues réelles)
- Meilleur Short : 8 837 vues (9 s, extrait Kai Cenat) ; médiane des 15 analysés : 1 381 vues, 19 s, 0,9 % de likes ; les 7 meilleurs sont tous des extraits de streamers (Kai, Speed), entre 1 552 et 8 837 vues.
- Formats d'énigmes en code : « Can You Find the ODD ONE? » 1 101 vues (17 s) ; « PICK A DOOR » 527 vues (17 s). Aucun Short « What If » public : AUCUNE donnée de vues sur ce format chez nous.
- Chaîne très petite (environ 27 abonnés, déduit de vues ÷ « x chaîne ») : on ne peut pas compter sur la base d'abonnés, seulement sur le format et l'accroche. Sujets déjà faits non repris : Soleil, Lune, trou, trajet vers la Lune, Terre qui s'arrête, étoile à neutrons.

## Ce qui marche (chiffres)
- Durée : médiane 23 s (19 Shorts de la veille ; 20,5 s sur la veille du matin) ; observés : 32 / 24 / 21 / 45 s. Cible : 28 à 34 s (dans la fourchette 20-45 s).
- Vues/jour des meilleurs (veille) : 2 000 102 (compilation « Ranking Best Physics Moments »), 551 444 (NeoShortx, extrait TV), 532 323 (facto Ayush), 464 117 (DariaFX, simulation 13 s). Modèles de notre recette : BKB 5 274 325 vues, 135 239 vues/jour, 394 fois la chaîne ; Alternate Outcomes 4 030 815 vues, 118 376/jour, 511 fois.
- « x chaîne » élevés (petites chaînes qui explosent) : DariaFX 2 132, Kryopt 2 051, I AM ALBART 1 690, MYSTIC FACT 1 050, ArtikAnimates 837 : un visuel de simulation/échelle suffit, la notoriété de la chaîne n'est pas nécessaire.
- Débit de voix : non mesuré ici (429). La mesure du matin dans `audio.md` (« vers 190 mots/min ») n'est pas confirmée par cette veille : aucune cible de débit chiffrée n'est donnée aux briefs. À la place, chaque brief fixe une durée cible et un nombre de mots ; le producteur règle `TEMPO` pour tenir cette durée (le débit résultant, mots ÷ durée, est calculé par lui et noté dans le journal).
- Coupes par 10 s : BKB 4,4 (14 coupes) ; facto Ayush 4,3 (9) ; Alternate Outcomes 3,3 (15) ; NeoShortx 0 (extrait TV, hors recette). Médiane des 3 modèles : 4,3 coupes/10 s, soit un changement de plan toutes les 2,3 s environ.
- Niveau sonore : BKB −13,6 ; NeoShortx −11,8 ; facto Ayush −5,2 ; Alternate Outcomes −15,6 LUFS (écart 2,1 / 0,9 / 1,1 / 8,3 LU). Avec les 3 mesures du matin (−11,6 / −9,7 / −6,7), médiane des 7 : −11,6 LUFS. Notre master −14 est dans la fourchette basse mais pas hors norme (BKB : −13,6).
- Titres : médiane 48 caractères ; 21 % avec « ? » ; 42 % avec hashtag ; ouvertures fréquentes : « Ranking best physics… » (2), « What happens at… », « How resonance… », « Why will… ».
- Hashtags : #physics (11), #shorts (10), #whatif (3), #sciencefacts (2), #didyouknow (2), #amazingfacts (2) ; (#usa, #kids : hors sujet). Propres à la niche, relevés sur BKB : #WhatIf, #3DAnimation ; à garder : #sciencefacts, #space, #ocean, #earth.

## Recette (ce qu'on reprend)
1. Accroche : un fait chiffré ou une comparaison choc dans la première phrase, qui est aussi le texte de la 1re image. Exemples observés : « How Much Meat Is on Earth? » (titre BKB) ; « What if you woke up 6 feet underground? » (texte dès la 1re image, Alternate Outcomes) ; « Why Will an Umbrella Always Fail as a Parachute? » (titre facto Ayush).
2. Structure (BKB, 32 s) : 0-2 s question ou chiffre ; 2-25 s une chaîne de comparaisons à l'échelle (masse empilée sur une balance, immeubles, Mont Fuji, foule de 8 milliards) ; fin : image de personnage + dernier mot. Alternate Outcomes : compte à rebours en haut (« AIR RUNS OUT IN 37:22 ») qui donne la tension.
3. Image : 3D ou simulation de comparaisons à l'échelle sur fond uni ; un nouveau plan toutes les 2 à 3 s ; un compteur chiffré à l'écran (balance qui affiche une masse, horloge, jauge).
4. Sous-titres : BKB : sans-serif gras blanc avec contour noir, centré, vers les 75 % de la hauteur, 1 à 3 mots par groupe (« animal on earth », « of meat », « 8 billion people »), aucun mot en couleur sur la planche ; Alternate Outcomes : phrase entière en serif italique blanc, en bas, plus compteur en haut. Choix pour nous (hypothèse) : style BKB, 1 à 3 mots, un mot-chiffre en jaune, compteur dessiné en code.
5. Voix : BKB : voix d'homme (non mesurée). Nos voix : Andrew (Short 1), Ava (Short 2), Brian (Short 3), toutes de `audio.md`.
6. Musique : non mesurée. Catalogue : Mesmerizing Galaxy Loop, Wallpaper, Dark Fog (voir briefs). Niveau : environ 12 dB sous la voix.
7. Bruitages : non mesurés ; hypothèse : un son à chaque changement d'échelle ou de palier du compteur, liste autorisée seulement.
8. Fin : saut d'échelle ou chiffre final qui boucle sur l'accroche (Alternate Outcomes : la chute finale est un autre danger). Aucune question finale observée.

## Ce qu'on ne copie pas
- Les images 3D de BKB (mer de viande, Mont Fuji, personnages), la mise en scène du cercueil et la voix de Alternate Outcomes, les vidéos de parapluie de facto Ayush, l'extrait TV de NeoShortx ; leurs titres et textes mot pour mot. On copie : comparaisons à l'échelle, compteur à l'écran, un plan toutes les 2-3 s, groupes de 1 à 3 mots.

## Concepts originaux (3)
1. How slow is the speed of light? Voyage de la lumière sur une échelle de temps (Lune 1,3 s, Soleil 8 min 20 s, Neptune environ 4 h, Voyager 1 : 1 jour-lumière le 18 nov. 2026, Proxima 4,24 ans) ; différent : accroché à un événement daté de NASA, jamais fait chez nous (le trajet vers la Lune était en voiture).
2. All of Earth's water in one ball (échelle) : boule de 1 385 km à côté de la Terre et de la Lune, puis boule d'eau douce de 56 km ; différent : comparaison Terre/Lune dessinée en code, chiffres USGS.
3. What if Everest sank to the ocean floor? (descente + jauge de pression) : Fosse Challenger 10 935 m, Everest 8 849 m, pression ×1 000 ; différent : jauge atmosphères qui monte, pas de personnage ni de scène macabre.
