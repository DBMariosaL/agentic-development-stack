# Garde de lancement — annexe de l'hôte T3 Code

À lire avant d'installer, de vérifier ou de prouver le garde, à chaque reprise d'un programme qui le prévoit et sur tout refus « RC launch guard ». Renvoi depuis l'[hôte T3 Code](host-t3.md#garde-de-lancement).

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
