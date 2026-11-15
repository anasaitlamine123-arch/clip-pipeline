# Brief short-02
job: 2026-11-15-deux-concepts
mode: code
fiche: analyse/fiches/2026-11-15_deux-concepts.md
concept: La gravité s'éteint pendant dix secondes : la pluie et les objets flottent, une seule personne décolle du sol ; la gravité revient et tout tombe d'un coup.
accroche (0-2 s, mot pour mot): What if gravity switched off for seventeen seconds? | texte affiché en grand: WHAT IF? / GRAVITY OFF (Impact, dès 0 s)
durée cible: 30 s
rythme: aucun plan fixe > 1,5 s (la caméra dérive et tourne en continu ; un objet bouge au moins toutes les 1,5 s)
script (anglais, une ligne par phrase de voix):
  1. What if gravity switched off for seventeen seconds?
  2. Rain stops falling and hangs in the air.
  3. Loose objects lift off the ground, one by one.
  4. Earth's surface pulls about 9.8 metres per second, every second.
  5. Then it's your turn. You lift off the ground.
  6. Gravity returns, and everything drops at once.
fin: Would you float or fall? Tell me below. (dite ET affichée jusqu'à la dernière image)
voix: en-US-AndrewMultilingualNeural, TEMPO 1.1 (imposé par le directeur ; débit non mesuré, donc aucune cible chiffrée : mesurer après le premier rendu, sans sous-titres lus)
image: vue 3D à la première personne sur une rue urbaine, pluie en gouttes figées, voitures et objets en suspension pendant 2 à 10 s ; le personnage décolle à 14 s (le seul gros moment) ; retour de la gravité à 20 s, chute générale jusqu'à 25 s ; carte finale ; zone de sécurité : x ≤ 940, bas ≤ 1600
sous-titres: serif, blanc, mot-clé FLOAT en couleur (cyan) ; groupes de 2 à 4 mots ; lecture synchronisée sur la voix (minutage estimé, décalage possible 0,1 à 0,3 s)
musique: Mesmerizing Galaxy Loop (Kevin MacLeod, catalogue, ambiance ambiant spatial) + raison : une apesanteur calme avant le choc ; music_gain: auto (mesure) ; ne pas prendre Frozen Star (trop faible, -35,7 dBFS RMS) ; musique non écoutée
bruitages: bass-sub-drop-medium à 1 s (la gravité s'éteint) ; shimmer-long-soft de 2 à 10 s (flottement) ; pop-large-in à 14 s (le décollage, seul gros moment) ; faller-2s-strong à 20 s (retour de la gravité) ; impact-heavy-hard à 25 s (la chute) ; aucun autre
source (mode clip): aucune (mode code)
public: made_for_kids: non ; contains_synthetic_media: oui (scène 3D générée par code)
publier: public
titre candidat: What If Gravity Switched Off for 17 Seconds?
hashtags: #shorts #whatif #physics #science #facts
originalité: Pas de compteur de distance (le time-stop) : ici la pluie et les objets suspendus et un seul décollage ; le retour de la gravité est la chute de tout en même temps. Aucun élément de la veille (images, voix, musique) repris.
faits (vérifiés) :
  - Accélération de la pesanteur à la surface : environ 9,8 m/s² (valeur standard 9,80665 m/s² définie en 1901) ; source secondaire : https://www.wikiwand.com/simple/articles/Standard_gravity (aucune page NASA primaire trouvée par WebSearch ; à remplacer par une source primaire si possible)
  - Sans gravité, rien ne tombe : formulation au conditionnel dans la voix (« could ») si la source primaire manque
scène: remotion/src/gravity/GravityOff.jsx
mp4: C:/Users/Anas Ait Lamine/clip-pipeline/renders/2026-11-15_gravity_off_02.mp4
