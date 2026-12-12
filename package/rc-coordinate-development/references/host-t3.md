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

- `t3_thread_launch` reçoit `modelSelection` (`instanceId`, `model`, `options`). Vérifie la clé d'effort au catalogue du fournisseur (`reasoningEffort` chez Codex, `effort` chez Claude par exemple). Le brief seul ne règle pas l'effort.
- Copie de travail séparée pour un enfant : `isolation: "worktree"` de `delegate_task` isole le dépôt du projet de ta session à partir du commit parent. Vérifie le projet et la base avant le lancement. Les modifications non commitées restent chez le parent.
- Un réviseur d'un autre fournisseur peut se voir refuser Git sur une copie qu'il n'a pas créée : [moteur](engine.md#git).
- `finished`, un `workState` autre que `result_available` ou `hasPendingChildRuns: true` ne sont pas une remise : seul le message final de l'acteur en est une : il indique où lire la remise, ou la porte si l'écriture a échoué.
- Pas de sondage d'un délégué actif : ni `task_status`, ni `t3_thread_wait` en boucle, ni minuterie, ni délégué créé pour te réveiller. Une notification arrivée après la clôture s'enregistre par `event` ; le moteur la classe et rien ne se rouvre.
- Un message de coordination à un autre fil nomme le fil où revient le résultat.
- Un fil de premier niveau (`t3_thread_launch`, `create_threads`) exige un mandat couvrant sa création dans le projet du dépôt produit. Un `cd` ne le rattache pas. Les enfants natifs ou délégués restent des délégations. Pour le [pilote successeur](engine.md#relais-de-pilote), conserve modèle et effort du pilote. Son `claim` solde le relais. Pour un [superviseur distinct](separate-relay.md), inscris l'intention dans la vague lancée, même en premier niveau.
- Comme référence unique (`--actor`, `owner.ref`), utilise l'identifiant de ton fil ou, s'il est inaccessible, la référence convenue dans le brief. Évite les noms réutilisés comme `/root`.

## Réveils et attentes

| Situation | Outil |
|---|---|
| Reprise après quota, ou reprise périodique d'un long programme que le mandat autorise | `schedule_task` (`once` ou `interval`, lié au fil courant) : c'est la tâche planifiée de la boucle, section 5. Rapporte la prochaine exécution. |
| Commande de fond (tests, build) | Attends avec l'outil et l'identifiant de la session qui l'exécute, par exemple `write_stdin` ou `t3_background_wait` si disponible. Sans attente possible, prévois le [réveil](operating-loop.md#5-continuer) et vérifie la sortie finale avant de conclure. |
| PR sous mandat GitHub | `link_pull_request` dès que tu crées ou pousses, puis `watch_pull_request` : contrôles, revues et conflits te réveillent. Un réveil n'est pas une décision de fusion. |

## Garde de lancement

`scripts/rc_launch_guard.py` lit `PreToolUse` et le registre sans les modifier. Pour un programme `active` lisible, le pilote déclare chaque lancement couvert dans une vague admise ouverte (`launch` en attente). Tout `clientRequestId` fourni doit correspondre exactement. Sans vague ouverte, seul `delegate_task` avec le `clientRequestId` exact déclaré dans l'index pour le [relais ou la revue globale](engine.md#relais-de-pilote) passe. Un lancement natif ou sans identifiant est alors refusé.

Si l'installation est autorisée, prépare le garde entre création de l'index et ouverture du fil pilote. Si le pilote est déjà ouvert sur mandat manuel, prépare-le dès création de l'index et vérifie son chargement dans un fil neuf autorisé avant de compter dessus. Vérifie le réglage à la reprise.

- **Codex local** lit `.codex/hooks.json` dans un projet de confiance. Le commanditaire doit examiner et approuver le hook dans `/hooks` du CLI Codex ou dans les réglages de l'application, avec le même profil et le même projet. Une définition modifiée demande une nouvelle validation. Tant que cette étape manque, signale que le garde est inactif. [Documentation Codex](https://developers.openai.com/codex/hooks/)
- **Claude Code** lit `.claude/settings.json`. Conserve les autres réglages du projet.

Fusionne cette entrée sans doublon ni remplacement d'un autre registre. Utilise localement les chemins absolus vers le skill du pilote et l'index du programme. Sous Windows, utilise des barres obliques ou double les barres inverses en JSON. Vérifie que `python` désigne Python 3.10 ou ultérieur chez le client. Avant publication, vérifie les fichiers suivis et le diff à publier, exclus-en tout chemin personnel.

```json
{"hooks": {"PreToolUse": [{"matcher": "^(Agent|Task|spawn_agent|delegate_task|.*__delegate_task)$",
  "hooks": [{"type": "command", "timeout": 10,
    "command": "python -I -B \"<scripts>/rc_launch_guard.py\" \"<registre>/program.json\""}]}]}}
```

Pour déclarer le garde opérationnel, distingue deux preuves.

1. Dans un fil neuf du projet cible, ouvre la vue des hooks du client. Compare la définition chargée, les chemins du script et de l'index et l'approbation applicable à la configuration attendue. Si le chargement est inobservable, déclare-le inconnu. Un essai ailleurs ne le démontre pas.
2. Avant tout appel d'essai, obtiens l'accord pour les appels inoffensifs et leur coût. Utilise un projet isolé avec son propre hook approuvé selon le client, son propre index actif et une vague admise ouverte. Ne redirige jamais le hook cible. Dans un fil neuf de ce projet, vérifie le chargement puis chaque mode de délégation utilisé. Sans intention, attends un refus « RC launch guard ». Inscris l'intention, vérifie le passage, résous-la selon le reçu et constate un nouveau refus après résolution. Arrête au premier écart.

Si le mandat exige cette preuve, suspends les délégations concernées tant qu'elle manque. L'accord d'essai ne couvre que les appels du programme isolé. En cas de refus inattendu, rapproche le registre du travail réel avant de réessayer. Signale les travaux hors programme sans contourner le garde.

Le filtre couvre les créations natives et les délégations T3 sous ces noms. Messages et fils de premier niveau restent hors garde. En vague, sans `clientRequestId`, une intention peut couvrir un autre appel. Le garde laisse passer programme en attente ou clos, registre illisible et appel marqué par `agent_id`. Sans ce marqueur, il ne distingue pas l'enfant du pilote.

## Humain près de la boucle

- Une décision humaine s'inscrit d'abord dans `decisions_pending` (boucle, section 7) ; l'outil de question de l'hôte la présente ensuite, groupée avec les autres, avec ce que l'humain doit lire pour répondre.
- Un secret (jeton, mot de passe, code) se demande par `request_secret`, jamais dans la conversation ni dans un brief.
- Un résultat visuel à montrer passe par `html_preview` puis `html_render`. Les outils de navigateur et d'appareil servent une vérification que le mandat demande.
