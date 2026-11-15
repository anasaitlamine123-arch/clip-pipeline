Verdict : REFAIRE
Notes lues : oui. qa.py RESULT: PASS (13 contrôles, -14,1 LUFS, pic -3,9 dBFS, 0 écrêtage). Le REFAIRE vient des deux FAIL ci-dessous.
FAIL 1 : « 1.0 g » absent. Planche (v2_qa/sheet.png) : seul « 2.5 g » apparaît (case 4, environ 6 s). La scène anime g (whatif/s_jupiter_stand_04.py, ligne 247) : sa valeur de départ n'est pas visible dans les images contrôlées.
FAIL 2 : poids incohérent entre MP4 et scène. Le MP4 affiche « 175 KG » (case 7, environ 13 s, et « 175 KILOGRAMS. » en sous-titre rouge). La scène contient encore 177 : lignes 14, 20, 107 et 254. Un nouveau rendu depuis cette scène reviendrait à 177.
Non mesurable : compteur figé plus de 1,5 s. La planche (1 image toutes les 2,2 s) montre 70, 100 puis 175 KG, chaque valeur sur une seule case ; durée exacte de chaque palier non mesurée.
OK : 2,0 s, coupe à 2,1 s (une coupe entre 0 et 5 s), zone sûre (x <= 940, bas <= 1600), pas de chevauchement, « 2.4 » absent, fin « FLOAT OR SINK? » + « COMMENT BELOW ».
Signal : titre du hook déjà en fondu à 2,0 s (lisible à 0,1 s). Tranche 20-22 s à -20,6 dB, soit 3,2 dB sous la moyenne (-17,4 dB).
Non écouté : son, synchro voix/sous-titres (non mesurée). ponytail-review non lancé.

## Pour le producteur
1. Scène s_jupiter_stand_04.py, lignes 14, 20, 107, 254 : remplacer 177 par 175 (et « 177 KG » par « 175 KG »), garder « 175 » en surbrillance rouge. Régénérer en v3.
2. Gravité, ligne 247 : vérifier que l'animation part de « 1.0 g » puis monte à « 2.5 g » ; contrôler par planche à 1 image/s.
3. Hook, 1,5 à 2,0 s : garder le titre net jusqu'à 2,0 s (fondu actuel trop tôt).

Rends : Verdict REFAIRE. Rapport : jobs/2026-11-15-six-addictifs/short-04/verif/rapport_v2.md ; mesures : jobs/2026-11-15-six-addictifs/short-04/verif/qa.txt. À écouter : musique Impact Moderato, bruitages, équilibre voix/musique.
