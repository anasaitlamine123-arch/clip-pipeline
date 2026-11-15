# Rapport utilisateur : short-05, « What if you could run at the speed of sound? »

- **Estimation** : mesuré pour le son (LUFS, true peak) et les images (planches à 1 image/s, extraits à 10 i/s) ; estimé pour la rétention, les notes et la synchro (à 1 image/s près). Je n'ai pas entendu le Short.
- **Rétention** : je reste jusqu'à 22 s ; je swipe probablement entre 10 s et 13 s (compteur figé à 1 235, même coureur).
- **Hook** (0 à 3 s) : 4/5. **Bien** : le titre « RUN AT THE SPEED OF SOUND? » est lisible dès 1 s (gros, jaune sur fond sombre) et le compteur part de 0 en bougeant ; on voit du mouvement avant de comprendre, et la question promet un résultat que le compteur montre tout de suite.
- **Ennui** : 0:03 à 0:05, le titre « SOUND TRAVELS 343 M/S » répète la légende « SOUND TRAVELS ABOUT 343 » : je lis deux fois la même chose.
- **Ennui** : 0:10 à 0:13, le compteur reste à 1 235 avec le même coureur ; seuls les textes changent, l'image est immobile pendant 4 s.
- **Fin / CTA** : 4/5. **Bien** : la question « Could you outrun your own voice? » reste en gros de 0:18 jusqu'à la fin, et « COMMENT BELOW » est lisible (vérifié à 21,9 s) ; une question sur soi donne envie de répondre.
- **Son** : mix mesuré à −14,2 LUFS intégrés, true peak −3,9 dBFS, LRA 1,4 LU (niveau conforme à la cible). Voix perdue sous la musique : non mesurable ici (pas d'écart voix/musique calculé sur le mix) ; je ne peux pas le dire.
- **Décision** : OK (Hook 4/5, Fin 4/5).

## Pour le producteur
1. 0:10 à 0:13 : compteur figé à 1 235, image identique. Correction : avancer l'anneau sonore de 0:14 à 0:09 (sur « kilometers per hour ») dans `whatif/s_sound_speed_05.py` ; à défaut, une secousse de 0,2 s du compteur à 0:08.
2. 0:03 à 0:10 : le titre répète la légende, et « 1,235 KM/H » apparaît à 0:06, deux secondes avant que la voix dise « 1,235 » (0:08). Correction : titre réduit au chiffre (« 343 M/S » à 0:03 ; « 1,235 KM/H » seulement à 0:08, sur « 1,235 ») ; la légende garde les mots.
3. 0:02,3 à 0:02,8 : compteur bloqué à 100 km/h et titre absent une fraction de seconde (vu à 10 i/s). Correction : le compteur continue de monter sans palier, et le nouveau titre démarre 0,2 s avant la fin de l'ancien (chevauchement).
