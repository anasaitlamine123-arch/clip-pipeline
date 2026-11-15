Verdict : PASS

Aucun FAIL bloquant. qa.txt : RESULT: PASS (13 contrôles, -14,0 LUFS, pic -4,0 dBFS, 0 écrêtage, aucun silence > 0,8 s).
Images (0,1 s, 2,0 s, 12,98 s, 25,37 s) : titre lisible dès 0,1 s, pas de chevauchement texte/texte, rien en bas (y > 1600) ni à x > 940 en texte, fin = question + « COMMENT BELOW ».
Son : mesuré seulement (volume par tranche de 5 s entre -16,5 et -17,2 dB, aucune tranche à plus de 3 dB de la moyenne). Non écouté.
Rythme : aucune coupe dans cuts_s sur 26 s (animation continue, pas de plan fixe > 1,5 s). Signalé, non bloquant.
Synchro voix/sous-titres : non mesuré.

## Pour le producteur
Aucune correction bloquante. Corrections facultatives :
1. Image 25,37 s : « COMMENT BELOW. » (sous-titre) et « COMMENT BELOW » (overlay, whatif/s_air_vanish_02.py ligne 281) s'affichent ensemble, texte doublé. Supprimer l'overlay ou la ligne du sous-titre.
2. Écart brief : ligne 2 « would » dans le brief, « could » dans la scène ; ligne 5 « that happens » dans le brief, « that could happen » dans la scène. Aligner si le texte doit être exactement celui de la fiche.
3. Écart brief : TEMPO 1,08 dans le brief, 1,2 dans la scène (choix documenté ligne 8). Durée 25,97 s pour une cible de 25 s.
4. Scène ligne 293 : HERE_MUSIC = os.getcwd(), donc le rendu dépend du dossier de lancement. Lancer depuis jobs/<job>/short-02/ ou fixer le chemin.
