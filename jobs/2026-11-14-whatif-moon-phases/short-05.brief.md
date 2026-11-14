# Brief short-05
job: 2026-11-14-whatif-moon-phases
mode: code
fiche: aucune (sujet WHAT IF ; recette reprise du moteur whatif/ et du job 2026-11-14-city-no-night ; pas de veille chiffrée faite pour ce sujet)
concept: What if the Moon never changed shape? Thought experiment on the lunar phase cycle and the calendars built on it.
accroche (0-2 s, mot pour mot): What if the Moon never changed shape?
durée cible: 30 à 34 s (jamais plus de 60)

script (anglais, une ligne par phrase de voix, avec chiffres vérifiés + source):
  1. What if the Moon never changed shape?  [question, 0-2 s]
  2. It can't, not with its orbit. But imagine it could.  [calcul : une Lune fixe en phase exigerait un angle Soleil-Lune-Terre fixe, or l'orbite le fait tourner]
  3. Right now, the Moon cycles from new to full about every 29.5 days.  [NASA, https://science.nasa.gov/moon/moon-phases : cycle « about once a month (every 29.5 days) » ; Science Notes donne 29,53 j]
  4. Half of it is always lit by the Sun. We only see the changing part.  [NASA Space Place, https://spaceplace.nasa.gov/moon-phases/ : le Soleil éclaire toujours une moitié de la Lune ; les phases viennent de notre point de vue]
  5. Many calendars keep count with that cycle.  [qualitatif]
  6. The Islamic calendar uses 12 moon months, so its year is only 354 or 355 days.  [Britannica, https://britannica.com/print/article/295700 : année de 354 ou 355 jours]
  7. No changing shape means no monthly clock in the sky.  [calcul : conséquence de 3 et 5 ; hypothèse de fiction]
  8. Would you still know what month it is, just by looking up?  [question de fin]

voix: en-US-AndrewMultilingualNeural (voix déjà utilisée sur la chaîne), TEMPO 1.18 (réglage de s_city_no_night_04.py, point de départ ; non mesuré pour ce script). Cible : 180 mots/min (hypothèse ; audio.md : les Shorts les plus vus parlent vers 190). La durée cible prime : ne pas accélérer si le Short est déjà sous 30 s. Le producteur mesure les mots/min réels et règle TEMPO.
image: simulation (moteur whatif/, cairo). Lune au centre, rayon de lumière du Soleil, cycle des phases en accéléré. Compteur « 29.5 DAYS ». Au moment « never changed » : la Lune reste figée (gros moment, un seul). Fin : grille de calendrier 12 mois, « 354 OR 355 DAYS ». Fond sombre, couleurs du moteur (jaune pour le Soleil, bleu pour le froid).
sous-titres: style du moteur WHAT IF (blanc, contour noir, grands mots) ; mots-clés en jaune : never, shape, 29.5, half, calendar, 354. Groupes de 2 à 5 mots (phrase_chunks).
musique: "Mesmerizing Galaxy Loop" (Kevin MacLeod, incompetech, CC BY 4.0), ambiance spatiale ; choisi d'après audio.md (non écouté : hypothèse). Niveau : music_gain 0.16 (mesuré), duck 0.55. Crédit à mettre dans la description.
bruitages: whoosh-medium-medium (début, 0.5 s) ; time-clock (compteur 29.5, ligne 3) ; impact-deep-hard (la Lune se fige, ligne 2) ; shimmer-long-soft (dernière phrase). Tous dans la liste autorisée.
scène: whatif/s_moon_phases_05.py (à créer par le producteur ; lu par publication pour qa.py --scene)
mp4: renders/whatif_moon_phases_05_final_14LUFS.mp4 (rempli par le producteur)
source (mode clip): aucune (mode code)
public: made_for_kids: non ; contains_synthetic_media: non (simulation graphique + voix TTS ; pas de média réaliste altéré ; le directeur tranche)
publier: prive (passage en public après qa.py PASS et écoute de l'utilisateur)
titre candidat: What if the Moon never changed shape?
hashtags: #Shorts #Moon #Space #Astronomy
originalité: sujet phases et calendriers, pas la distance (moon.py, « Moon 2 km above your head ») ni le voyage (drive.py) ni le soleil de minuit (city-no-night). Scène et texte écrits à neuf ; aucune image, voix ou musique d'un autre créateur.

limites non mesurées: écoute, musique exacte, débit réel, décalage des mots (estimé proportionnellement dans build_voice).

scène: whatif/s_moon_phases_05.py
mp4: C:\Users\Anas Ait Lamine\clip-pipeline\renders\whatif_moon_phases_05_final_14LUFS.mp4
réglages mesurés: TEMPO 1.18, 178 mots/min, 31.7 s, music_gain 0.16, duck 0.55
