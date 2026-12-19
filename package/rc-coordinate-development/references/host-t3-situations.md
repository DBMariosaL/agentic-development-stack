# Situations T3 Code — annexe de l'hôte

À lire avant de créer un fil de premier niveau, d'isoler la copie de travail d'un enfant, de programmer une reprise, d'attendre une commande de fond, de créer ou pousser une PR, d'interroger l'humain, de demander un secret ou de montrer un résultat visuel, et sur Git refusé à un réviseur. Renvois depuis l'[hôte T3 Code](host-t3.md#acteurs).

## Fils et copies

- `t3_thread_launch` reçoit `modelSelection` (`instanceId`, `model`, `options`). Vérifie la clé d'effort au catalogue du fournisseur (`reasoningEffort` chez Codex, `effort` chez Claude par exemple). Le brief seul ne règle pas l'effort.
- Copie de travail séparée pour un enfant : `isolation: "worktree"` de `delegate_task` isole le dépôt du projet de ta session à partir du commit parent. Vérifie le projet et la base avant le lancement. Les modifications non commitées restent chez le parent.
- Un réviseur d'un autre fournisseur peut se voir refuser Git sur une copie qu'il n'a pas créée : [moteur](engine.md#git).
- Un fil de premier niveau (`t3_thread_launch`, `create_threads`) exige un mandat couvrant sa création dans le projet du dépôt produit. Un `cd` ne le rattache pas. Les enfants natifs ou délégués restent des délégations. Pour le [pilote successeur](engine.md#relais-de-pilote), conserve modèle et effort du pilote. Son `claim` solde le relais. Pour un [superviseur distinct](separate-relay.md), inscris l'intention dans la vague lancée, même en premier niveau.

## Réveils et attentes

| Situation | Outil |
|---|---|
| Reprise après quota, ou reprise périodique d'un long programme que le mandat autorise | `schedule_task` (`once` ou `interval`, lié au fil courant) : c'est la tâche planifiée de la boucle, section 5. Rapporte la prochaine exécution. |
| Commande de fond (tests, build) | Attends avec l'outil et l'identifiant de la session qui l'exécute, par exemple `write_stdin` ou `t3_background_wait` si disponible. Sans attente possible, prévois le [réveil](operating-loop.md#5-continuer) et vérifie la sortie finale avant de conclure. |
| PR sous mandat GitHub | `link_pull_request` dès que tu crées ou pousses, puis `watch_pull_request` : contrôles, revues et conflits te réveillent. Un réveil n'est pas une décision de fusion. |

## Humain près de la boucle

- Une décision humaine s'inscrit d'abord dans `decisions_pending` (boucle, section 7) ; l'outil de question de l'hôte la présente ensuite, groupée avec les autres, avec ce que l'humain doit lire pour répondre.
- Un secret (jeton, mot de passe, code) se demande par `request_secret`, jamais dans la conversation ni dans un brief.
- Un résultat visuel à montrer passe par `html_preview` puis `html_render`. Les outils de navigateur et d'appareil servent une vérification que le mandat demande.
