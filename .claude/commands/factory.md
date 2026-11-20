---
description: Lance le factory (découverte, droits, anti-doublon). Sans URL : toutes les chaînes configurées. Avec une URL : analyse de cette vidéo.
argument-hint: "[url]"
---

Tu lances le factory de clips de ce dépôt. Ne télécharge rien, ne publie rien : la version actuelle ne fait que la découverte, la garde des droits et le rapport.

Règles :
- Si `$ARGUMENTS` est vide : lance `python -m factory run` depuis la racine du dépôt, puis résume le rapport (chaînes, nouvelles vidéos, statut, droits, erreurs éventuelles).
- Si `$ARGUMENTS` contient une URL : lance `python -m factory process "$ARGUMENTS"`, puis explique la décision (plateforme, classe de droits, raison, prochaine étape).
- Ne jamais publier. La garde de publication (`publish_allowed`) doit rester à `false` tant que `config/publishing.json` ne contient pas `auto_publish_authorized: true` écrit par le propriétaire.
- Un registre de droits vide signifie UNKNOWN : ne pas télécharger, mais ne pas arrêter le run.
- Si une chaîne a un `channel_id` null, elle est ignorée : signale-le sans inventer d'identifiant.
