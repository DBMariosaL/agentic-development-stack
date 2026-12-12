# Hôte T3 Code

Lu par le pilote quand sa session tourne dans T3 Code. Vérifie les outils disponibles dans la session et suis les consignes de l'hôte. Signale toute fonction manquante sans substitution silencieuse.

## Acteurs

| Geste de la boucle | Outil | À savoir |
|---|---|---|
| Lancer un acteur d'un autre fournisseur, avec des réglages demandés que l'outil natif ne propose pas, ou en copie séparée | `delegate_task` | Consulte `orchestrator_capabilities` avant la première délégation du fil et suis ensuite les indications `next`. Un pilote Codex délègue ainsi à Claude. Indique le fournisseur, le modèle et les options dans `target`. L'enfant reçoit uniquement le brief. |
| Lancer un acteur de ton fournisseur quand l'outil natif couvre le mandat et les réglages demandés | sous-agent natif au premier plan | Sous Codex, utilise `spawn_agent` puis `wait_agent`. Pour chaque revue native, démarre un nouvel acteur en contexte neuf. Inscris la référence retournée dès réception. La remise doit rester lisible après un relais du pilote, dans le fichier que nomme le brief. |
| Reprendre un auteur pour une correction | `t3_thread_send` vers son fil (sous-agent natif : l'outil de message de ton fournisseur) | L'auteur garde son contexte : une correction coûte moins qu'un acteur neuf. Vers un fil terminé, l'envoi ouvre une tâche nouvelle et rend son `taskId`. Pour une revue déléguée par T3, utilise un nouveau `delegate_task` à chaque tour, avec le brief complet. Ne réutilise jamais le fil du réviseur. |
| Constater ce qu'un délégué T3 a fait | `t3_thread_read` (`messages` ou `activity`), `task_status` après son retour | `recentRuns` donne le modèle réellement exécuté (`executedModel`), que le reçu de lancement ne donne pas encore. |
| Arrêter un délégué T3 | `task_cancel` | Jamais une interruption du fil enfant. |
| Répondre à la question d'un enfant | `t3_pending_request` (`list`, `read`, `respond`) | Seulement dans ton mandat ; il ne peut pas accorder une permission. |

- Pour le lancement et le relais du pilote, `t3_thread_launch` reçoit le modèle dans `modelSelection` (`instanceId`, `model`, `options`). Vérifie la clé d'effort dans le catalogue de chaque fournisseur. Par exemple, Codex expose `reasoningEffort` et Claude `effort`. Une mention dans le brief ne règle pas l'effort.
- Copie de travail séparée pour un enfant : `isolation: "worktree"` de `delegate_task` isole le dépôt du projet de ta session à partir du commit parent. Vérifie le projet et la base avant le lancement. Les modifications non commitées restent chez le parent.
- Un réviseur d'un autre fournisseur peut se voir refuser Git sur une copie qu'il n'a pas créée : [moteur](engine.md#git).
- `finished`, un `workState` autre que `result_available` ou `hasPendingChildRuns: true` ne sont pas une remise : seul le message final de l'acteur en est une : il indique où lire la remise, ou la porte si l'écriture a échoué.
- Pas de sondage d'un délégué actif : ni `task_status`, ni `t3_thread_wait` en boucle, ni minuterie, ni délégué créé pour te réveiller. Une notification arrivée après la clôture s'enregistre par `event` ; le moteur la classe et rien ne se rouvre.
- Un message de coordination à un autre fil nomme le fil où revient le résultat.
- Un fil de premier niveau (`t3_thread_launch`, `create_threads`) n'est pas une délégation : seulement si le mandat couvre sa création (boucle, section 2). Il appartient au projet du dépôt produit ; un `cd` ne rattache pas un fil. Un sous-agent natif ou un enfant délégué de ta session n'est pas un nouveau fil. Le [relais de pilote](engine.md#relais-de-pilote) que le mandat couvre s'ouvre ainsi, sur le modèle et l'effort du pilote : le reçu donne la référence du fil à inscrire au jalon.
- Ta référence d'acteur (`--actor`, `owner.ref`) est l'identifiant de ton fil, unique par session (sans fil propre, la référence convenue dans ton brief) : un nom d'acteur que l'hôte réutilise d'une session à l'autre (`/root`) rendrait deux pilotes indiscernables pour le moteur.

## Réveils et attentes

| Situation | Outil |
|---|---|
| Reprise après quota, ou reprise périodique d'un long programme que le mandat autorise | `schedule_task` (`once` ou `interval`, lié au fil courant) : c'est la tâche planifiée de la boucle, section 5. Rapporte la prochaine exécution. |
| Commande de fond dont tu attends la fin (tests, build) | `t3_background_wait` avec son identifiant, avant de finir le tour |
| PR sous mandat GitHub | `link_pull_request` dès que tu crées ou pousses, puis `watch_pull_request` : contrôles, revues et conflits te réveillent. Un réveil n'est pas une décision de fusion. |

## Garde de lancement

`scripts/rc_launch_guard.py` lit l'événement `PreToolUse` et le registre sans les modifier. Sur un programme `active`, il refuse les lancements couverts sauf si une vague admise et ouverte porte une intention `launch` en attente. Pour `delegate_task`, passe sa corrélation en `clientRequestId`. Si cet identifiant est fourni, il doit correspondre exactement. Sans vague ouverte, seul le [relais annoncé](engine.md#relais-de-pilote) passe, avec la corrélation fournie le cas échéant.

Si le mandat autorise l'installation, prépare le garde après création de l'index et avant ouverture du fil pilote. À la reprise, vérifie le réglage existant. Choisis le fichier du dépôt produit selon le client du pilote.

- **Codex local** lit `.codex/hooks.json` dans un projet de confiance. Le commanditaire doit examiner et approuver le hook dans `/hooks` du CLI Codex ou dans les réglages de l'application, avec le même profil et le même projet. Une définition modifiée demande une nouvelle validation. Tant que cette étape manque, signale que le garde est inactif. [Documentation Codex](https://developers.openai.com/codex/hooks/)
- **Claude Code** lit `.claude/settings.json`. Conserve les autres réglages du projet.

Fusionne cette entrée avec les autres hooks, sans doublon ni remplacement d'un autre registre. Remplace les deux chemins par des chemins absolus vers la copie du skill du pilote et l'index du programme. Sous Windows utilise des barres obliques ou double les barres inverses dans le JSON. Vérifie que `python` désigne Python 3.10 ou ultérieur dans l'environnement du client. Ne publie pas de chemins personnels.

```json
{"hooks": {"PreToolUse": [{"matcher": "^(Agent|Task|spawn_agent|delegate_task|.*__delegate_task)$",
  "hooks": [{"type": "command", "timeout": 10,
    "command": "python -I -B \"<scripts>/rc_launch_guard.py\" \"<registre>/program.json\""}]}]}}
```

Pour déclarer le garde opérationnel, vérifie dans un fil neuf le chargement, le registre visé et l'approbation applicable dans le projet cible. Pour chaque mode de délégation utilisé, vérifie aussi le comportement sur un programme d'essai isolé et actif, avec une vague ouverte. Obtiens l'accord pour cet essai inoffensif et son coût avant tout appel. Sans intention en attente, le garde doit refuser l'appel avec le motif « RC launch guard ». Après inscription de l'intention, le même appel doit passer. Après résolution, il doit de nouveau être refusé. Arrête l'essai au premier écart. Un essai ailleurs ne prouve pas le chargement dans le projet cible.

Si le mandat exige cette preuve, suspends les délégations concernées tant qu'elle manque. L'accord d'essai ne couvre que les appels du programme isolé. En cas de refus inattendu, rapproche le registre du travail réel avant de réessayer. Signale les travaux hors programme sans contourner le garde.

Le filtre couvre les créations de sous-agents natifs et les délégations T3 exposées sous ces noms, pas les messages ni les fils de premier niveau. Sans `clientRequestId`, une intention en attente ou un relais annoncé peut couvrir un autre appel. Le garde laisse passer un programme en attente ou clos, un appel marqué par `agent_id` et un registre illisible. Un hôte qui ne transmet pas cet identifiant ne permet pas de distinguer l'enfant du pilote.

## Humain près de la boucle

- Une décision humaine s'inscrit d'abord dans `decisions_pending` (boucle, section 7) ; l'outil de question de l'hôte la présente ensuite, groupée avec les autres, avec ce que l'humain doit lire pour répondre.
- Un secret (jeton, mot de passe, code) se demande par `request_secret`, jamais dans la conversation ni dans un brief.
- Un résultat visuel à montrer passe par `html_preview` puis `html_render`. Les outils de navigateur et d'appareil servent une vérification que le mandat demande.
