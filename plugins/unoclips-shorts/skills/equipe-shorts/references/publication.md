# Publication : titre, description, hashtags, upload

Chaîne : **UNOCLIPS**, id `UCiqwtYd7L72hpsLVSa9NqIQ` (vérifié avec `my_channel` le 14 nov. 2026). Outil : MCP `youtube-studio-publisher`.

## Texte
- **Titre** : 60 caractères au plus (la limite de YouTube est 100, mais le titre est coupé à l'écran). Accroche d'abord (la question ou le choc), pas de mensonge, pas de majuscules partout. Reprendre la forme des titres de la fiche (ouvertures, présence de « ? »). Ajouter `#shorts` à la fin du titre seulement si la fiche montre que les Shorts populaires le font.
- **Description** : ligne 1 = accroche ou contexte (1 phrase). Puis, si utile, 1 à 2 phrases (faits et leurs sources). Puis les **crédits** (musique CC BY : ligne exacte de `audio.md` ; source d'une vidéo en mode `clip` : titre, chaîne, lien). Dernière ligne : les hashtags.
- **Hashtags** : 3 à 5, pas plus (au-delà de 15 hashtags, YouTube les ignore tous ; les 3 premiers de la description s'affichent au-dessus du titre). Mélange : 1 large (`#shorts`), 2 de niche (de la fiche : les plus fréquents parmi les Shorts populaires), 1 propre au sujet. Aucun hashtag hors sujet.
- **Tags** (champ `tags`) : 5 à 8 mots-clés du sujet, en anglais.
- **Langue** : anglais pour le titre, la description et les sous-titres (le public visé est anglophone) ; réponses à l'utilisateur en français.

## Réglages
- `made_for_kids` et `contains_synthetic_media` : valeurs du brief. Voix de synthèse générique (Edge TTS) sur une animation clairement irréelle : `contains_synthetic_media: false` par défaut ; `true` pour des scènes réalistes ou une voix imitant une vraie personne. **Question posée à l'utilisateur** (la règle YouTube est sa responsabilité).
- `category_id` : `24` (Divertissement, défaut) ; `27` (Éducation) pour les faits scientifiques.

## Procédure (dans cet ordre, chaque étape vérifiée avant la suivante)
1. `python plugins/unoclips-shorts/skills/equipe-shorts/scripts/qa.py <mp4> [--scene <scene.py>]` (depuis la racine du dépôt) → doit afficher `RESULT: PASS`. Mode `clip` : ajouter `--lufs -12 --tp -1.7` (réglage historique de `clip-shorts-fast`, à unifier avec −14 : question ouverte à l'utilisateur). Sinon : STOP, ne rien envoyer, rendre la liste des FAIL. Lire la planche d'images même en cas d'échec.
2. `my_channel` → l'id doit être `UCiqwtYd7L72hpsLVSa9NqIQ`. Sinon STOP.
3. `recent_uploads` (limit 10) : ne pas publier un doublon (titre identique ou même concept déjà en ligne).
4. `preview_upload` (`video_path`, `title`, `description`, `tags`, `privacy: private` ; pas de `made_for_kids` ni `contains_synthetic_media` dans cet outil) : lire le résultat. Le texte ne contient que des faits du brief avec leur source.
5. `upload_video` : `privacy: private`, `confirm: true`, `expected_channel_id`, titre, description, tags, `made_for_kids`, `contains_synthetic_media`, `category_id`.
6. `check_video` jusqu'à ce que le traitement soit fini (reprendre toutes les 30 à 60 s, 10 essais au plus).
7. Si le brief dit `publier: public` **et** QA = PASS : `update_video` avec `privacy: public`, `confirm: true`, `expected_channel_id`. Sinon rester en privé et le dire.
8. `recent_uploads` : vérifier que la vidéo est bien publique (ou privée si c'était voulu). Donner l'URL `https://www.youtube.com/shorts/<id>`.
9. Ajouter une ligne dans `journal/sujets-realises.md` (date, concept, URL, durée, LUFS, mots/min) et écrire `renders/<nom>.publish.md` (titre, description, crédits, hypothèses, limites).

## Limites connues
- Quota de l'API YouTube : environ 6 uploads par jour avec le quota par défaut (non vérifié dans la console Google).
- Le classement « Short » dépend du fichier (vertical, ≤ 60 s en pratique), pas d'un réglage de l'API.
- Pas de sous-titres téléversés (ils sont incrustés dans l'image).
- TikTok : pas d'outil. Rendre dans le rapport le chemin du MP4 et le texte prêt à coller (légende + hashtags).
