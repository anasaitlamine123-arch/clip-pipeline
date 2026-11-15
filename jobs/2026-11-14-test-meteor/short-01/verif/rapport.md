Verdict : REFAIRE
FAIL 1 : texte à x > 940, sous-titre « What if time stopped… but you weren't alone? » : x max 987 px à 2,0 s.
FAIL 2 : texte à x > 940, sous-titre « You run. The city stays frozen. » : x max 974 px à 15,0 s.
FAIL 3 : texte à x > 940, « WOULD YOU HAVE RUN? » : x max 972 px à 29,4 s.
Cause : TimeStopV3.jsx, Caption (L405) et question finale (L464) ont left/right 8 %, la boîte va jusqu'à x = 994.
Non mesuré : synchro voix/sous-titres ; son non écouté (dire « Would you have run? »).
Signal : 0 coupe sur 30 s (cuts_s vide), plus de 3 s sans coupe dans le hook. Caméra continue, à confirmer.
Mesuré OK : qa.py PASS, −14,7 LUFS, pic −3,8 dBFS, 0 écrêtage, volume stable, titre lisible dès 0,1 s.
Revue code (lignes de texte seulement) : rien de grave.

## Pour le producteur
1. TimeStopV3.jsx L405 (Caption, 2,0 s et 15,0 s) : `right: "8%"` vers `right: "15%"`.
2. TimeStopV3.jsx L464 (question finale, 29,4 s) : `right: "8%"` vers `right: "15%"`.
3. Relancer le rendu, puis qa.py et vérifier x ≤ 940 aux 3 instants.
