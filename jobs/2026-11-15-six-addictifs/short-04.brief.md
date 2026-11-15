# Brief short-04 : What if you could stand on Jupiter?
job: 2026-11-15-six-addictifs
mode: code
fiche: analyse/fiches/2026-11-14_style-addictif.md
concept: Jupiter n'a pas de sol, seulement des nuages. Sa gravité fait peser une personne de 70 kg comme 177 kg. Le spectateur voit un poids qui monte.
accroche (0-2 s): dite : "What if you could stand on Jupiter?" | affichée : "WHAT IF YOU STOOD ON JUPITER?"
durée cible: 22 s
rythme: un changement visuel toutes les 2 à 4 s ; aucun plan fixe > 1,5 s ; texte court par plan, 2 à 4 mots, bas au milieu, zone de sécurité (x ≤ 940, bas ≤ 1600)
compteur: poids affiché en kg : 70 → 100 → 150 → 177 (au moins 3 valeurs avant 15 s)
script (anglais, une ligne par phrase de voix):
  1. What if you could stand on Jupiter?
  2. There is no solid ground, only clouds.
  3. Gravity there is about two and a half times Earth's.
  4. A 70-kilogram person would feel like 177 kilograms.
  5. The pressure keeps rising as you sink deeper.
  6. Every move would take a lot more effort.
  7. Would you float, or sink? Comment below.
mots en surbrillance : "two and a half", "177 kilograms"
fin: "Would you float, or sink? Comment below." (dite ET affichée jusqu'à la dernière image)
voix: en-US-AndrewMultilingualNeural, TEMPO 1.18 (cible 180 mots/min ; calibrer sur la durée mesurée, la durée cible prime)
image: comparaison : silhouette d'une personne avec un poids qui monte ; bandes de nuages de Jupiter dessinées en code, coupe qui montre des nuages sans sol. Aucune photo de Jupiter.
sous-titres: style de la fiche ; mots en couleur : "177 kilograms" (rouge)
musique: Impact Moderato (Kevin MacLeod, incompetech.com, CC BY 4.0) ; ton épique ; music_gain: auto. Non écoutée.
bruitages: time-stopwatch sur le poids ; impact-deep-hard au palier 177 ; bass-rumble-medium pendant la descente ; whoosh-fast-hard à la coupe vers la coupe transversale
faits (sourcés, à relire avant rendu) :
  - Gravité : environ 24,8 m/s², soit environ 2,5 g (sources secondaires : https://www.universetoday.com/articles/jupiter-compared-to-earth). La ligne « surface gravity » de la fiche NASA (https://nssdc.gsfc.nasa.gov/planetary/factsheet/jupiterfact.html) n'a pas été lue : à vérifier avant rendu.
  - Pas de surface solide : Jupiter est une planète gazeuse. Le niveau de référence est celui des nuages (1 bar). Écrire « no solid ground ».
  - Calcul (non sourcé, à marquer comme calcul) : 70 kg × 2,53 ≈ 177 kg. Si la fiche NASA donne 2,5 g, écrire « about 175 kilograms ».
  - Pression : elle augmente avec la profondeur (principe physique, pas de chiffre).
originalité: personne dessinée en code, aucune image de Jupiter. Le compteur de poids est une métaphore de la gravité, pas une mesure.
publier: prive
titre candidat: What if you could stand on Jupiter?
hashtags: #shorts #jupiter #space #physics #science
module: whatif/s_jupiter_stand_04.py
limites: le chiffre 2,5 g vient de sources secondaires ; musique et bruitages non écoutés ; débit non mesuré.

scène: whatif/s_jupiter_stand_04.py
mp4: C:/Users/Anas Ait Lamine/clip-pipeline/jobs/2026-11-15-six-addictifs/short-04/v1.mp4
