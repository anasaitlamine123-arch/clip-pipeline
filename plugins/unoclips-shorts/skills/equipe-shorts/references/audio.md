# Audio : voix, musique, bruitages (listes autorisées)

Statut : **vérifié** = testé le 14 nov. 2026 ; **non écouté** = je n'ai pas pu écouter, ambiance déduite du titre et de la connaissance du catalogue.

## Voix (Edge TTS, sans clé, internet requis)
Voix anglaises vérifiées dans `edge_tts --list-voices` : hommes `en-US-AndrewMultilingualNeural` (celle utilisée jusqu'ici), `en-US-BrianMultilingualNeural`, `en-US-ChristopherNeural`, `en-US-EricNeural`, `en-US-GuyNeural`, `en-US-RogerNeural`, `en-US-SteffanNeural`, `en-GB-RyanNeural` ; femmes `en-US-AvaMultilingualNeural`, `en-US-EmmaMultilingualNeural`, `en-US-AriaNeural`, `en-US-JennyNeural`, `en-US-MichelleNeural`, `en-US-AnaNeural`.
- Choisir la voix selon la fiche (sexe, ton). **Jamais** cloner ou imiter la voix d'une personne réelle.
- **Débit** : mesuré sur des Shorts « What If » récents, les plus vus parlent vers **190 mots/min** (rapide) ; des clips lents vers 50-65. Dans le moteur, `engine.TEMPO` accélère la voix (`atempo`) ; valeur actuelle 1,08. Pour viser un débit : `TEMPO_nouveau = TEMPO × cible_mots_min / débit_mesuré`, où débit mesuré = nombre de mots de la voix ÷ durée de la voix en minutes. Régler `engine.TEMPO` dans la scène avant `build_voice` (le cache de voix est séparé par valeur de TEMPO) : écrire `engine.TEMPO = x` ; `from engine import *` ne propage pas la valeur. **Priorité** : la durée cible du brief prime sur le débit visé ; le TEMPO du brief prime sur la formule ; ne jamais accélérer pour viser 190 si le Short est déjà plus court que la durée cible. Limite du moteur : les minutages de mots (sous-titres, couleur, bruitages calés sur un mot) sont estimés proportionnellement dans `build_voice`, pas lus sur la voix : décalage possible de 0,1 à 0,3 s, non vérifiable sans écoute.
- Pauses entre phrases : `GAPS` de la scène (secondes).

## Musique : libre de droits, crédit obligatoire
Source : Kevin MacLeod, incompetech.com, licence CC BY 4.0 (vérifié : 22 morceaux téléchargeables). URL : `https://incompetech.com/music/royalty-free/mp3-royaltyfree/<Titre encodé>.mp3`. **Télécharger dans le dossier de travail du Short (ignoré par git), pas dans `audio/music/`.**

Crédit à copier dans la description (remplacer le titre) :
`Music: "<Titre>" by Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0 License. http://creativecommons.org/licenses/by/4.0/`

| Ambiance (non écouté) | Morceaux |
|---|---|
| Tension, mystère, sombre | Dark Fog, Black Vortex, Hitman, Volatile Reaction, Mystery Bazaar |
| Action, urgence | Aggressor, Chase |
| Épique, dramatique | Impact Moderato, Rising Tide |
| Espace, ambiant | Mesmerizing Galaxy Loop, Frozen Star, Space Jazz |
| Comique, malicieux | Sneaky Snitch, Scheming Weasel faster, Monkeys Spinning Monkeys, Fluffing a Duck |
| Léger, positif | Carefree, Wallpaper, Hyperfun |
| Jeu vidéo, rétro | Itty Bitty 8 Bit, Pixel Peeker Polka - faster |
| Ascenseur, ironique | Local Forecast - Elevator |

Introuvables (404 le 14 nov.) : Cipher, Wonder, Anticipation.
**Placer la musique par mesure**, pas au hasard : `skills/clip-shorts-fast/scripts/music_probe.py` donne l'enveloppe et le « drop » ; faire tomber le drop sur le moment fort. Un « drop » de moins de +3 dB au-dessus du niveau moyen est trop faible pour compter (morceau ambiant plat) : placer la musique à 0-2 s et faire porter le moment fort par un bruitage. Niveau : sous la voix, présente (règle de l'utilisateur : « musique bien présente »). Dans `real_mix` : `music_gain` 0,26 à 0,42, `duck` 0,55 à 0,6.

## Bruitages (kit CC0 Wyzowl, `audio/sfx-kit-cc0/`, 48 kHz 24 bits)
Points d'impact de chaque fichier : dictionnaire `SYNC` de `whatif/engine.py`. Format d'un événement : `(id, instant_en_secondes, gain)`. Quelques bruitages liés aux événements (départ, étapes, chiffre qui tombe, coupe), pas un par mot.

**Autorisés (21)** : `appear-poof`, `bass-808-medium`, `bass-rumble-long`, `bass-rumble-medium`, `bass-sub-drop-medium`, `cinematic-drum-massive`, `cinematic-slam-big`, `cinematic-thunder-big`, `faller-2s-strong`, `impact-deep-hard`, `impact-heavy-hard`, `move-spin`, `move-zoom-in`, `pop-large-in`, `shimmer-long-soft`, `shimmer-medium-bright`, `time-clock`, `time-stopwatch`, `tone-ding-high`, `whoosh-fast-hard`, `whoosh-medium-hard`, `whoosh-medium-medium`, `whoosh-slow-hard`.

**Interdits (8)** : `boom-drop-strong`, `boom-hit-strong`, `reverse-whoosh-medium-strong`, `riser-1s-strong`, `riser-2s-strong`, `riser-4s-strong`, `sting-airy-short`, `sting-bold-short`, `sting-minimal-short`. Hors kit, interdits aussi : `whoosh_up`, `hit`, `sting`, `wow`, `air_horn`, `boom`, `riser`, `boing` (règle de l'utilisateur : « AI slop »). `qa.py --scene` fait échouer une scène qui en utilise.

Mode `clip` : les vrais sons de `skills\clip-shorts-fast\assets\sfx_real` (vineboom, bubble, drypop, scratch, laugh, bass_hit, punches, epic_impact, whoosh_sweep à chaque coupe) ; ils étaient sur la clé USB `D:\CLAUDE_SETUP\` : si la clé est absente, utiliser la liste autorisée ci-dessus et le dire.

## Mixage final
Toujours par `finish(video, raw_wav, out)` de `engine.py` : −14 LUFS, true peak −1,0 dBTP, AAC stéréo 48 kHz.
**Mesuré sur 4 Shorts de référence (14 nov. 2026)** : −15,8 / −11,6 / −9,7 / −6,7 LUFS (médiane ≈ −10,7 ; écart de dynamique 0,8 à 6,7 LU). Les Shorts populaires sont donc plutôt **plus forts** que notre cible de −14. L'application de lecture peut baisser un fichier trop fort ; elle ne relève pas un fichier faible. Choix de l'utilisateur à confirmer : rester à −14 ou monter vers −12 (le réglage historique de `clip-shorts-fast`).
