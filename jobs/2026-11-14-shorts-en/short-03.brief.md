# Brief short-03
job: 2026-11-14-shorts-en
mode: code
fiche: analyse/fiches/2026-11-14_whatif-science-code.md
concept: What if Everest sank to the ocean floor? Descente jusqu'à la fosse Challenger avec une jauge de pression en atmosphères qui monte ; le sommet de l'Everest resterait environ 2 km sous l'eau.
accroche (0-2 s, mot pour mot): At the bottom of the ocean, the pressure is over 1,000 times what you feel right now.
durée cible: 28 s  (77 mots ; le producteur règle TEMPO pour tenir 26 à 30 s ; la durée prime sur le débit)
script (anglais, une ligne par phrase de voix) :
  1. At the bottom of the ocean, the pressure is over 1,000 times what you feel right now.   [NASA (cartographie 2010, NOAA/UNH) : « more than 1,000 atmospheres » ; Live Science citant Guinness : plus de 1 000 fois la pression au niveau de la mer ; un podcast donne ~1 100 : on dit « over »]
  2. That place is Challenger Deep, about 10,935 meters down.   [étude NOAA 2021, Deep Sea Research Part I : 10 935 m ± 6 m ; autres mesures 10 829 à 10 984 m : on dit « about »]
  3. Mount Everest is about 8,849 meters tall.   [Chine/Népal, 8 déc. 2020 : 8 848,86 m]
  4. Sink it there, and its peak would still be about two kilometers underwater.   [calcul : 10 935 − 8 849 = 2 086 m ; « about two kilometers »]
  5. Pressure rises by about one atmosphere every ten meters.   [NOAA Ocean Explorer : « about one atmosphere for every 10 meters of water depth » ; NOAA Ocean Service : 33 ft ≈ 10,06 m]
  6. Go down far enough, and that adds up to over a thousand.   [calcul : 10 935 m ÷ 10 m ≈ 1 090, cohérent avec « over 1,000 »]
  7. At the surface, it's one. Down there, over a thousand.
sources (lues le 14 nov. 2026) :
  - https://repository.library.noaa.gov/view/noaa/33477 (10 935 m, NOAA 2021)
  - https://science.nasa.gov/?p=1115986 (plus de 1 000 atmosphères) et https://livescience.com/how-deep-is-the-mariana-trench (plus de 1 000 fois, Guinness)
  - https://oceanexplorer.noaa.gov/?p=1842 et https://oceanservice.noaa.gov/facts/pressure.html (1 atm tous les 10 m)
  - https://www.washingtontimes.com/news/2020/dec/8/china-nepal-say-everest-a-bit-higher-than-past-mea/ (Everest 8 848,86 m, AP)
  - Divergences : profondeur 10 829 à 10 984 m selon la mesure ; pression « plus de 1 000 » à environ 1 100 atmosphères ; chiffre prudent « over 1,000 » partout, pas de « 1,086 bar » (non retrouvé dans une source).
voix: en-US-BrianMultilingualNeural, TEMPO 1,08 au départ (débit de veille NON mesuré, pas de cible chiffrée ; ajuster pour tenir 28 s)
image: descente / jauge. Colonne d'eau verticale qui défile vers le bas, couleur qui passe du bleu clair au noir ; jauge ronde en haut « PRESSURE : 1 atm » qui monte en continu jusqu'à « 1,000+ atm » (valeurs intermédiaires 1 atm par 10 m, la règle NOAA) ; règle de profondeur sur le côté (0 m → 10,935 m) ; au fond, silhouette de l'Everest dessinée en code (8 849 m) qui descend, sa pointe s'arrête à 2 km sous la surface, ligne « about 2 km » ; fin : retour à « 1 atm » puis « 1,000+ atm » côte à côte. Aucun personnage ni sous-marin copié. Plan toutes les 2 à 3 s.
sous-titres: style BKB de la fiche : sans-serif gras blanc, contour noir, centré vers les 75 % de la hauteur, 1 à 3 mots par groupe ; chiffres en jaune (« 1,000 », « 10,935 », « 8,849 »). Bandeau haut dès la 1re image : « Deepest Ocean Pressure ».
musique: "Dark Fog" (Kevin MacLeod, tension sombre, non écouté) ; niveau environ 12 dB sous la voix (réglé par mesure) ; drop à vérifier avec music_probe.py (viser « over a thousand » de la phrase 6) ; si drop trop faible, placer à 0-2 s.
  Crédit pour la description : Music: "Dark Fog" by Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0 License. http://creativecommons.org/licenses/by/4.0/
bruitages (liste autorisée seulement) : bass-rumble-long en fond de la descente ; faller-2s-strong pendant la chute de l'Everest ; impact-heavy-hard quand sa base touche le fond ; tone-ding-high sur « 10,935 » ; cinematic-slam-big sur « over a thousand » (phrase 7).
scène: C:\Users\Anas Ait Lamine\clip-pipeline\whatif\s_everest_pressure_03.py
mp4: C:\Users\Anas Ait Lamine\clip-pipeline\renders\2026-11-14_everest-pressure_03.mp4
source (mode clip): sans objet
public: made_for_kids: non ; contains_synthetic_media: oui
publier: public
titre candidat: What If Everest Sank to the Ocean Floor?
hashtags: #shorts #ocean #sciencefacts #whatif #deepsea
originalité: jauge de pression et comparaison Everest/fosse dessinées en code ; pas de scène de personnage, ni les images, ni la voix, ni les textes de BKB ou Alternate Outcomes ; sujet jamais traité sur la chaîne.
