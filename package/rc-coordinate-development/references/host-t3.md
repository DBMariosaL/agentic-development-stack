# Hôte T3 Code

Dans T3 Code, vérifie les outils exposés, suis les consignes de l'hôte et signale toute fonction manquante sans substitution silencieuse.

## Acteurs

| Geste de la boucle | Outil | À savoir |
|---|---|---|
| Autre fournisseur, réglage absent en natif ou copie séparée | `delegate_task` | Consulte `orchestrator_capabilities` avant la première délégation du fil et suis `next`. Indique fournisseur, modèle et options dans `target`, corrélation dans `clientRequestId`. L'enfant reçoit uniquement le brief. |
| Même fournisseur, mandat et réglages couverts en natif | sous-agent natif au premier plan | Sous Codex, `spawn_agent` puis `wait_agent` si exposés. Consigne la référence dès réception. La remise écrite au chemin du brief doit survivre au relais. |
| Reprendre l'auteur pour corriger | `t3_thread_send` vers son fil ou messagerie native | L'auteur conserve son contexte. Un envoi vers un fil terminé ouvre une tâche et rend son `taskId`. Pour chaque tour de revue, nouvel acteur en contexte neuf avec brief complet (nouveau `delegate_task` si délégué T3). |
| Constater ce qu'un délégué T3 a fait | `t3_thread_read` (`messages` ou `activity`), `task_status` après son retour | `recentRuns` donne le modèle réellement exécuté (`executedModel`), que le reçu de lancement ne donne pas encore. |
| Arrêter un délégué T3 | `task_cancel` | Jamais une interruption du fil enfant. |
| Répondre à la question d'un enfant | `t3_pending_request` (`list`, `read`, `respond`) | Seulement dans ton mandat ; il ne peut pas accorder une permission. |

- `finished`, un `workState` autre que `result_available` ou `hasPendingChildRuns: true` ne sont pas une remise : seul le message final de l'acteur en est une : il indique où lire la remise, ou la porte si l'écriture a échoué.
- Pas de sondage d'un délégué actif : ni `task_status`, ni `t3_thread_wait` en boucle, ni minuterie, ni délégué créé pour te réveiller. Une notification arrivée après la clôture s'enregistre par `event` ; le moteur la classe et rien ne se rouvre.
- Un message de coordination à un autre fil nomme le fil où revient le résultat.
- Comme référence unique (`--actor`, `owner.ref`), utilise l'identifiant de ton fil ou, s'il est inaccessible, la référence convenue dans le brief. Évite les noms réutilisés comme `/root`.
- Avant de créer un fil de premier niveau (`t3_thread_launch`, `create_threads`), d'isoler la copie de travail d'un enfant ou sur Git refusé à un réviseur, lis les [fils et copies](host-t3-situations.md#fils-et-copies).

## Garde de lancement

Avant d'installer, de vérifier ou de prouver le garde `scripts/rc_launch_guard.py`, à chaque reprise d'un programme qui le prévoit et sur tout refus « RC launch guard », lis [son annexe](launch-guard.md).

## Autres situations

Avant reprise programmée (quota, long programme), attente d'une commande de fond, PR, question à l'humain, secret (jamais dans la conversation ni dans un brief) ou résultat visuel, lis [l'annexe des situations](host-t3-situations.md).
