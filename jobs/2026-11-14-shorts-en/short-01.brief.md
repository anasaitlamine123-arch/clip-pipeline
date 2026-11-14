# Brief short-01
job: 2026-11-14-shorts-en
mode: code
fiche: analyse/fiches/2026-11-14_whatif-science-code.md
concept: How slow is the speed of light? Un point de lumière traverse l'espace sur une échelle de temps : Lune 1,3 s, Soleil 8 min 20 s, Neptune environ 4 h, puis Voyager 1 qui atteint un jour-lumière le 18 nov. 2026, et Proxima Centauri à 4,24 années-lumière.
accroche (0-2 s, mot pour mot): Light is the fastest thing there is.
durée cible: 34 s  (89 mots ; le producteur règle TEMPO pour tenir 32 à 36 s ; la durée prime sur le débit)
script (anglais, une ligne par phrase de voix) :
  1. Light is the fastest thing there is.
  2. It crosses the distance to the Moon in 1.3 seconds.   [NASA : 1,3 s, distance moyenne 384 400 km]
  3. Sunlight takes about eight minutes and twenty seconds to reach Earth.   [NASA : « about eight minutes and 20 seconds »]
  4. To reach Neptune, it needs about four hours.   [NASA : « four light-hours and 10 light-minutes »]
  5. Now meet Voyager 1, launched in 1977.   [lancement 5 sept. 1977 : sources secondaires (PopSci, EarthSky), non rouvertes sur le site NASA ; l'année 1977 seule est dite]
  6. After nearly fifty years, it will reach one light-day from Earth on November 18, 2026.   [NASA : 18 nov. 2026, 5:16:07 EST ; « nearly fifty years » : 1977 à 2026 = 49 ans]
  7. One day for light. Nearly fifty years for Voyager.
  8. The nearest star, Proxima Centauri, is about four point two four light-years away.   [NASA : « about 4.24 light-years » ; NASA Imagine donne 4,25 et 4,22 ailleurs : on dit « about »]
  9. At Voyager's speed, that trip would take over 73,000 years.   [NASA Imagine : vitesse 17,3 km/s, « over 73,000 years » ; la page Voyager donne 61 000 km/h environ, cohérent]
sources (lues le 14 nov. 2026) :
  - https://science.nasa.gov/mission/voyager/voyager-1/voyager-1-what-is-a-light-day/ (1,3 s ; 8 min 20 s ; Neptune ; Proxima 4,24 al ; 18 nov. 2026)
  - https://imagine.gsfc.nasa.gov/features/cosmic/nearest_star_info.html (17,3 km/s ; plus de 73 000 ans)
  - Divergences : Proxima 4,22 à 4,25 années-lumière selon la page ; la date du jour-lumière varie de 1 à 2 jours selon les médias (13 au 18 nov.), on garde la date NASA ; autre source pour la vitesse « presque 38 000 mph » : cohérent avec 17,3 km/s.
voix: en-US-AndrewMultilingualNeural, TEMPO 1,08 au départ (débit de veille NON mesuré, pas de cible chiffrée ; ajuster pour tenir 34 s)
image: voyage / chronologie. Fond noir, une ligne horizontale à échelle logarithmique ; un point blanc (la lumière) la parcourt avec une traînée ; étiquettes qui s'allument à chaque étape avec un compteur gras (1,3 s / 8:20 / 4 h / 1 day). Plan 5-7 : petite sonde dessinée en code qui avance très lentement, bandeau « 1 LIGHT-DAY, Nov 18, 2026 ». Fin : compteur « 4.24 light-years » puis « 73,000 years » qui défile. Plan toutes les 2 à 3 s (cible veille : environ 4 coupes/10 s).
sous-titres: style BKB de la fiche : sans-serif gras blanc, contour noir, centré vers les 75 % de la hauteur, 1 à 3 mots par groupe ; chiffres en jaune (« 1.3 », « 8 minutes », « 73,000 years »). Bandeau haut dès la 1re image : « How Slow Is Light? ».
musique: "Mesmerizing Galaxy Loop" (Kevin MacLeod, espace ambiant, non écouté) ; niveau environ 12 dB sous la voix (le producteur règle le gain par mesure) ; drop à vérifier avec music_probe.py, sinon placée à 0-2 s.
  Crédit pour la description : Music: "Mesmerizing Galaxy Loop" by Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0 License. http://creativecommons.org/licenses/by/4.0/
bruitages (liste autorisée seulement) : time-stopwatch sur « 1.3 seconds » ; whoosh-fast-hard à chaque changement d'échelle (Lune → Soleil → Neptune → Voyager) ; tone-ding-high sur « eight minutes » et « one light-day » ; impact-deep-hard sur « 73,000 years » ; shimmer-long-soft sur la dernière seconde.
scène: whatif/s_lightspeed_01.py
mp4: C:\Users\Anas Ait Lamine\clip-pipeline\renders\2026-11-14_lightspeed_01_v3.mp4
source (mode clip): sans objet
public: made_for_kids: non ; contains_synthetic_media: oui
publier: public
titre candidat: How Slow Is the Speed of Light?
hashtags: #shorts #space #sciencefacts #voyager1 #whatif
originalité: échelle de temps de la lumière dessinée en code, accrochée à un événement daté (Voyager 1, 18 nov. 2026) ; aucune image, voix, musique ni texte repris de BKB, Alternate Outcomes ou autres références ; sujet jamais traité sur la chaîne.
