# Brief short-01
job: 2026-11-14-test-meteor
mode: code
fiche: analyse/fiches/2026-11-14_timestop.md
concept: Une ville sous la pluie s'arrête. Une silhouette, elle, continue d'avancer.
accroche (0-2 s, mot pour mot): "What if time stopped... but you weren't alone?" | texte affiché en grand: WHAT IF TIME STOPPED...
  (limite : la phrase dite finit à 3,67 s ; les 2 premières secondes portent « What if time stopped », le reste suit)
durée cible: 30 s
rythme: la caméra bouge en continu ; la pluie est figée dès 1,0 s ; aucun plan fixe > 1,5 s.
script (anglais, une ligne par phrase de voix, aucun chiffre réel, donc pas de WebSearch):
  1. What if time stopped... but you weren't alone?
  2. Rain hangs in the air. Nobody moves. You can still breathe.
  3. Then you see him. Across the street. He just took a step.
  4. You run. The city stays frozen.
  5. His footsteps get faster.
  6. You turn the corner. He's already there.
fin: "Would you have run?" — dite ET affichée jusqu'à la dernière image. ATTENTION : cette ligne n'existe pas dans timestop/voice.py ; le producteur doit l'ajouter (ex. à 26,0 s, sous la carte finale, qui commence à 25,5 s) ou le directeur doit valider une autre fin.
voix: en-US-AndrewMultilingualNeural, TEMPO 1.1 (débit mesuré sur cette scène : 135 mots/min). Le 190 mots/min de audio.md n'est pas visé : la scène est calée sur NARR (TURN_T 22,0 s, HIT_T 23,9 s) ; changer TEMPO sans recaler la scène désynchronise l'image et la voix.
image: première personne 3D (remotion/src/timestop/TimeStopV2.jsx). Ville sous la pluie, voitures et pluie figées à 1,0 s ; silhouette qui avance dès 13,6 s, s'arrête à 3,6 m vers 20,5 s ; HUD « DISTANCE TO UNKNOWN » + valeur en mètres lue sur distanceM (même timeline que la caméra) ; carte finale « Time stopped. He didn't. » à 25,5 s. Vérifier sur planche : chiffre affiché = distanceM à 3 instants (début, 20 s, fin), pas de valeur qui saute.
sous-titres: composant Caption (TimeStopV2.jsx, L396), position top 64 %, marges 8 %. Police et couleur non relevées ici : à lire dans le fichier et contrôler sur planche. Zone de sécurité : x ≤ 940, bas ≤ 1600.
musique: "Dark Fog" (Kevin MacLeod, catalogue « tension, mystère ») + raison : ambiance sombre ; NON ÉCOUTÉ. Pas de « Frozen Star » : niveau trop faible (−35,7 dBFS RMS, leçon du 14 nov.). music_gain: auto (≈ 12 dB sous la voix, à mesurer sur le mix).
bruitages: time-clock à 0,0 s ; shimmer-long-soft à 1,0 s (arrêt du monde) ; tone-ding-high à 13,0 s (« MOVEMENT DETECTED ») ; whoosh-fast-hard à 14,6 s (la course) ; impact-heavy-hard à 23,9 s (« he is already there ») ; bass-sub-drop-medium à 25,5 s (carte finale). Tous dans la liste autorisée de audio.md.
scène: remotion/src/timestop/TimeStopV2.jsx (le producteur remplit le chemin exact à la fin).
mp4: rempli par le producteur, chemin absolu dans renders/ en barres obliques. Un fichier existe déjà dans timestop/ (timestop_v2_final.mp4) : ne pas l'écraser, produire _v3.
source (mode clip): sans objet.
public: made_for_kids: non ; contains_synthetic_media: oui (voix Edge TTS, scène 3D générée)
publier: non (job TEST : pas de publication)
titre candidat: What if time stopped... but you weren't alone?
hashtags: #shorts #whatif #scifi
originalité: histoire, personnage et ville inventés pour cette scène ; on reprend seulement la structure (accroche question, décompte de distance, carte finale). Aucune image, voix ou musique d'un autre créateur.
scène: remotion/src/timestop/TimeStopV3.jsx (entrée remotion/src/timestop/entry_v3.jsx ; mix jobs/2026-11-14-test-meteor/short-01/mix_v3.py)
mp4: C:/Users/Anas Ait Lamine/clip-pipeline/renders/2026-11-14_timestop_01.mp4
