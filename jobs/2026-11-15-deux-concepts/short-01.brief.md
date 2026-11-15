# Brief short-01
job: 2026-11-15-deux-concepts
mode: code
fiche: analyse/fiches/2026-11-15_deux-concepts.md
concept: Une marche à vue d'homme sur le fond marin après une vidange nocturne de l'océan ; le compteur de profondeur remonte.
accroche (0-2 s, mot pour mot): What if the ocean drained in one night? | texte affiché en grand: WHAT IF? / OCEAN DRAINED (Impact, dès 0 s)
durée cible: 30 s
rythme: aucun plan fixe > 1,5 s (la caméra avance ou se penche en continu ; un changement de relief toutes les 2 à 4 s)
script (anglais, une ligne par phrase de voix):
  1. What if the ocean drained in one night?
  2. By morning, you could walk across the seafloor.
  3. The average ocean is about 3.7 kilometers deep.
  4. Keep walking, and the depth counter starts climbing.
  5. The deepest trench, the Mariana, is about 11 kilometers down.
  6. Would you dare walk to the bottom?
fin: Would you dare walk to the bottom? Comment below. (dite ET affichée jusqu'à la dernière image)
voix: en-US-AndrewMultilingualNeural, TEMPO 1.1 (imposé par le directeur ; débit non mesuré, donc aucune cible chiffrée : mesurer après le premier rendu, sans sous-titres lus)
image: vue 3D à la première personne, fond marin en plaines de sable, crêtes, bord de fosse au loin ; compteur de profondeur en mètres à gauche (HUD, même place que le compteur du time-stop) qui monte pendant la marche ; n'afficher que la valeur courante, sans saut de valeur ; zone de sécurité : x ≤ 940, bas ≤ 1600
sous-titres: serif, blanc, mot-clé DRAINED en couleur (cyan) ; groupes de 2 à 4 mots ; lecture synchronisée sur la voix (minutage estimé par le moteur, décalage possible 0,1 à 0,3 s)
musique: Dark Fog (Kevin MacLeod, catalogue, ambiance tension) + raison : une vidange nocturne est un suspense ; music_gain: auto (mesure, ≈ 12 dB sous la voix) ; musique non écoutée
bruitages: bass-rumble-long à 0 s (la vidange) ; whoosh-medium-medium à 6 s (premier pas sur le fond) ; tone-ding-high à 16 s (le compteur passe 3 km) ; impact-deep-hard à 24 s (« about 11 kilometers ») ; aucun autre
scène: à remplir par le producteur (proposition : remotion/src/oceandrain/ ; ne pas réutiliser timestop.jsx)
mp4: à remplir par le producteur (chemin absolu dans renders/, barres obliques)
source (mode clip): aucune (mode code)
public: made_for_kids: non ; contains_synthetic_media: oui (image 3D générée par code)
publier: public
scène: remotion/src/ocean/OceanDrain.jsx (id OceanDrain dans remotion/src/index.jsx ; mix et minutage voix : jobs/2026-11-15-deux-concepts/short-01/mix.py)
mp4: C:/Users/Anas Ait Lamine/clip-pipeline/renders/2026-11-15_ocean_drain_01.mp4
titre candidat: What If the Ocean Drained in One Night?
hashtags: #shorts #whatif #ocean #science #facts
originalité: Le time-stop est une rue figée avec un compteur de distance ; ici c'est un fond marin qui s'ouvre sous les pas, avec un compteur de profondeur qui monte. Le volume de l'eau (All of Earth's Water Fits in This Ball) n'est pas repris : seule la marche au fond et la profondeur comptent.
faits (vérifiés) :
  - Profondeur moyenne de l'océan : environ 3 682 m selon NOAA (« about 3.7 kilometers » ; une autre source donne 3 688 m) ; https://oceanexplorer.noaa.gov/facts/ocean-depth.html (lien trouvé par WebSearch, page NOAA vue dans les résultats, pas ouverte)
  - Point le plus profond : environ 10 935 m selon NOAA Ocean Explorer ; un sondage de 2010 donne environ 10 994 m ; d'où « about 11 kilometers » (lien : même page NOAA)
  - Volume de l'océan : 1,335 milliard de km³ (NOAA NGDC) ; non utilisé dans le script
