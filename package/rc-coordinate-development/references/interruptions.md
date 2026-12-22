# Traverser les interruptions — annexe de la boucle

À lire au premier signal reçu et avant d'agir sur un quota, une erreur terminale, un résultat incertain, une reprise à froid, une écriture interrompue ou un signal absent. Renvoi depuis la [boucle](operating-loop.md#6-traverser-les-interruptions).

| Situation | Conduite |
|---|---|
| Quota ou limite de débit | `waiting_quota` ; acteurs, IDs et réservations conservés ; indépendant poursuivi ; reprise par réveil réel, sinon action humaine unique. Ni reset ni sondage. |
| Erreur terminale (authentification, fournisseur) | Le pilote clôt en `failed` avec cause et condition de reprise. Les autres chemins continuent. |
| Résultat incertain (timeout, erreur sans reçu, push compris) | Garde l'intention `pending`. Vérifie l'état réel (fil, tâche, fichier, distant). Résous `confirmed` sans répéter l'effet, ou `absent` avant nouvel essai avec nouvelle corrélation. |
| Signal reçu | Dès réception, avant disposition ou clôture, `rc_state.py event` ou `write --record-event` sur ta vague. Sans vague à toi, consigne dans l'index selon le [transfert](separate-relay.md) ou le [relais](pilot-relay.md). Après clôture, un nouveau signal devient `late`. Suis [`classification` et `effect`](engine.md#événements). Aucun doublon, ancien ou tardif ne relance une équipe ni ne rouvre une vague. |
| Reprise à froid, écriture interrompue, signal absent | Sans présumer la cause, `rc_state.py resume` au prochain tour réel ; traite ses `actions` avant de relancer ce qu'elles concernent (si leur texte ne suffit pas, [moteur](engine.md#reprise-à-froid)) ; le travail prêt sans lien continue. |

Attente, quota, erreur et fin réelle sont distincts : seule la fin réelle clôt.
