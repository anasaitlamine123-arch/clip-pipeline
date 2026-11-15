# Brief short-01 : What if you landed on Venus?
job: 2026-11-15-six-addictifs
mode: code
fiche: analyse/fiches/2026-11-14_style-addictif.md
concept: Un atterrisseur sur Vénus : la surface est plus chaude que le plomb ne fond. Le spectateur voit un chiffre monter et un bloc de plomb fondre.
accroche (0-2 s): dite : "What if you landed on Venus?" | affichée : "WHAT IF YOU LANDED ON VENUS?"
durée cible: 22 s
rythme: un changement visuel toutes les 2 à 4 s ; aucun plan fixe > 1,5 s ; texte court par plan, 2 à 4 mots, bas au milieu, zone de sécurité (x ≤ 940, bas ≤ 1600)
compteur: thermomètre en °C : 20 → 327 → 464 (au moins 3 valeurs avant 15 s)
script (anglais, une ligne par phrase de voix):
  1. What if you landed on Venus?
  2. The air pressure is about 92 times Earth's.
  3. The surface reaches about 464 degrees Celsius.
  4. That is hot enough to melt lead.
  5. Lead melts at about 327 degrees.
  6. Your lander would have to survive all of that.
  7. Would you survive? Comment below.
mots en surbrillance : "464", "lead"
fin: "Would you survive? Comment below." (dite ET affichée jusqu'à la dernière image)
voix: en-US-AndrewMultilingualNeural, TEMPO 1.18 (cible 180 mots/min ; calibrer sur la durée mesurée du premier rendu, la durée cible prime)
image: simulation : disque de Vénus dans des nuages jaunes ; thermomètre ; jauge de pression ; bloc de plomb qui fond. Dessin en code, aucune image NASA.
sous-titres: style de la fiche ; mots en couleur : "464" et "lead" (jaune)
musique: Volatile Reaction (Kevin MacLeod, incompetech.com, CC BY 4.0) ; ambiance tension ; music_gain: auto. Non écoutée.
bruitages: tone-ding-high à chaque chiffre qui s'affiche ; time-clock sur le thermomètre ; impact-heavy-hard quand le plomb fond ; whoosh-fast-hard à chaque coupe
faits (sourcés, à relire avant rendu) :
  - Pression de surface : environ 92 bar (NASA Venus fact sheet, https://nssdc.gsfc.nasa.gov/planetary/factsheet/venusfact.html). Vu dans le résultat de recherche ; secondaire : environ 93 fois la pression terrestre (science.nasa.gov).
  - Température moyenne de surface : 737 K, soit environ 464 °C (même fiche NASA). Une source secondaire donne 735 K : écrire « about 464 ». 
  - Point de fusion du plomb : 327,5 °C (Britannica, https://britannica.com/EBchecked/topic/333514). Wikipedia : 327,46 °C.
originalité: pas de séquence réelle de Vénus, pas de voix ni de musique d'un autre créateur. Le plomb sert à traduire 464 °C en image.
publier: prive
titre candidat: What if you landed on Venus?
hashtags: #shorts #venus #space #science #physics
module: whatif/s_venus_landing_01.py
limites: musique, bruitages et débit de voix non mesurés ; minutages de mots estimés (décalage 0,1 à 0,3 s possible).
scène: whatif/s_venus_landing_01.py
mp4: C:/Users/Anas Ait Lamine/clip-pipeline/jobs/2026-11-15-six-addictifs/short-01/v1.mp4
