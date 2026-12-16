# RC — stack de pilotage agentique

RC fait développer un projet par des agents dans T3 Code, par vagues successives, pendant que tu restes responsable du code. Tu dis une fois ce que tu veux et ce que tu autorises ; un pilote découpe le travail, lance des agents, fait relire ce qu'ils livrent et enchaîne, sans te redemander ce que tu as déjà décidé.

Trois idées tiennent la stack :

- **Autonome.** Après l'entretien de démarrage, le programme avance seul : le pilote enchaîne les vagues, et passe le relais à un fil neuf avant que le sien ne s'alourdisse.
- **Vérifiée.** Tu réponds du code sans l'avoir écrit, donc chaque livraison passe par des contrôles : un registre qui dit ce qui est lancé et accepté, une preuve par livraison, des revues indépendantes selon le risque, une revue globale à intervalle fixe.
- **Modulaire.** Rien n'est imposé. Le modèle de chaque rôle, le degré d'autonomie, le nombre d'agents, la cadence des revues et des relais sont des réponses que tu donnes à l'entretien. La stack conseille, tu décides, et le mandat que tu confirmes fait foi.

## Démarrer

1. Installe les neuf skills du dossier `package/` dans ton profil ([installation](docs/installation.md)).
2. Dans un fil neuf de ton projet, écris : « Utilise `rc-start-project` pour démarrer ce projet ».
3. Réponds aux questions. Chacune arrive avec une réponse conseillée.

L'entretien te rend un mandat et un registre, puis ouvre le fil du pilote si tu l'as accepté. Le [guide d'utilisation](docs/utilisation.md) détaille ces étapes et les cas voisins : mandat déjà écrit, programme déjà en cours.

## Qui fait quoi

```mermaid
flowchart TD
  H(["Toi, le commanditaire"])
  E["Agent d'entretien<br/><b>rc-start-project</b>"]
  RM["Réviseur du mandat<br/>si tu l'acceptes"]
  P["Pilote<br/><b>rc-coordinate-development</b><br/><b>rc-prepare-socle-prompts</b>"]
  C["Champions<br/>écrivent le code d'un lot"]
  R["Réviseurs<br/>relisent en lecture seule"]
  S["Superviseur séparé, cas d'exception<br/><b>rc-prepare-supervisor</b>"]
  H -->|"« Utilise rc-start-project »"| E
  E -.->|"contre-revue du mandat"| RM
  E -->|"mandat, registre,<br/>ouvre le fil du pilote"| P
  P -->|"mandat de lot"| C
  P -->|"brief de revue"| R
  P -.-> S
  C -->|"candidat et preuve"| P
  R -->|"constats"| P
  P -->|"bilans, décisions à trancher"| H
```

| Rôle | Ce qu'il fait | Skills qu'il charge |
|---|---|---|
| Toi, le commanditaire | Réponds à l'entretien, confirmes le mandat, tranches les décisions que le mandat ne couvre pas. | Aucun |
| Agent d'entretien | T'interroge, écrit le mandat, le registre et le message de lancement, puis s'arrête. | `rc-start-project` |
| Pilote | Découpe en vagues, écrit les mandats des champions, lance, fait relire, accepte, tient le registre. | `rc-coordinate-development`, `rc-prepare-socle-prompts` |
| Champions | Écrivent le code d'un lot et rendent un candidat figé avec sa preuve. | Aucun skill RC : ils reçoivent un mandat déjà rédigé |
| Réviseurs | Relisent un candidat en lecture seule. Le même modèle relit le mandat en fin d'entretien. | Aucun skill RC : ils reçoivent un brief |
| Superviseur séparé | Cas d'exception. Par défaut le pilote supervise lui-même. | Mandat écrit avec `rc-prepare-supervisor` |

Chaque texte passe une fois par un filtre de rédaction avant d'être remis : l'optimiseur du modèle qui va le lire quand il s'adresse à une IA, `unslop` quand il s'adresse à toi. Changer le modèle d'un rôle change donc aussi l'optimiseur employé pour lui écrire.

## Une vague

Une vague livre un ou plusieurs résultats du mandat. Le pilote répète ces cinq étapes.

```mermaid
flowchart LR
  A["1 · Choisir<br/>ce que le registre dit prêt"] --> B["2 · Préparer<br/>un mandat par champion"]
  B --> C["3 · Lancer<br/>inscrit au registre d'abord"]
  C --> D["4 · Livrer et relire<br/>candidat figé,<br/>revue selon le risque"]
  D --> E["5 · Accepter et consigner<br/>registre, jalon, bilan"]
  E -->|"vague suivante"| A
```

Le pilote n'a pas à se souvenir de la vague précédente. À la fin de chacune il écrit au registre ce qui est accepté, puis lui redemande ce qui est prêt. Plusieurs vagues peuvent tourner en même temps quand leurs résultats ne dépendent pas l'un de l'autre.

## Un programme entier

```mermaid
flowchart TD
  E["Entretien de démarrage<br/>mandat et registre"]
  subgraph A["Fil pilote A"]
    direction LR
    V1["Vague 1"] --> V2["Vague 2"] --> V3["Vague 3<br/>+ revue globale"]
  end
  subgraph B["Fil pilote B"]
    direction LR
    J["Jardinage<br/>si un signal"] --> V4["Vague 4"] --> V5["Vague 5"] --> V6["Vague 6<br/>+ revue globale"]
  end
  subgraph C["Fil pilote C"]
    direction LR
    V7["Vague 7"] --> F(["Critère de fin du mandat atteint"])
  end
  E -->|"ouvre le fil du pilote"| A
  A -->|"relais : écrit le message de reprise,<br/>ouvre le fil suivant"| B
  B -->|"relais"| C
```

Le nombre de vagues n'est pas fixé d'avance : le programme s'arrête quand le critère de fin du mandat est atteint. Entre les vagues reviennent, aux cadences conseillées :

- **La revue globale**, au moins toutes les trois vagues. Un réviseur indépendant joue ton scénario d'usage sur le produit assemblé et relit tout ce qui a été livré depuis la précédente.
- **Le jardinage**, quand un signal le justifie. C'est une vague ordinaire qui simplifie le dépôt au lieu d'ajouter une fonction.
- **Le relais de pilote**, chaque jour ou toutes les trois vagues. Le pilote sortant écrit ce que le suivant doit savoir (la suite prévue, ce qui est dû avant elle, ce qu'il a appris) et ouvre lui-même le fil suivant dans le même projet. Le suivant relit le registre et reprend.
- **Une décision à te demander**, dès qu'un effet n'est pas couvert par le mandat. Seul le résultat concerné attend, le reste continue.

## Ce que tu règles

Tout ce qui suit se décide à l'entretien et s'écrit dans le mandat. La colonne de droite donne la réponse conseillée, pas une obligation.

| Réglage | Conseillé |
|---|---|
| Modèles proposés | Pilote Claude Opus 5.5 `high`, développeurs GPT-6.3 Astra `high`, réviseurs Gemini 4 Neon `medium` ou `high` pour les revues complexes |
| Ce que le pilote fait sans demander | Lire, écrire dans le dépôt, tester, déléguer, corriger après revue |
| Ce qui demande ton accord | Commit, push, publication, dépense, suppression de données, dépendance nouvelle : à passer en revue un par un |
| Nombre d'agents en même temps | Deux à quatre, sans sous-délégation |
| Ouverture des fils (premier pilote, relais) | Par les agents eux-mêmes, dans le projet |
| Cadence de la revue globale et des relais | Toutes les trois vagues |
| Contre-revue du mandat avant le départ | Oui |

Ces choix concernent les nouveaux mandats. Si le mandat le prévoit, Claude Fable 5.2 `high` peut conseiller le pilote sur un désaccord persistant ou une décision critique. Tous deux partagent le quota Claude. La revue reste indépendante.

## Les neuf skills

| Skill | Usage |
|---|---|
| `rc-start-project` | À lancer en premier. Entretien de démarrage, mandat, registre, message de lancement du pilote. |
| `rc-coordinate-development` | Piloter : choisir le travail prêt, lancer les vagues, faire relire, accepter, poursuivre. |
| `rc-prepare-socle-prompts` | Écrire les mandats des champions et tenir l'`AGENTS.md` court du projet. |
| `rc-prepare-supervisor` | Écrire le mandat d'un superviseur séparé, quand il est imposé. |
| `gpt-prompt-optimizer` | Filtre : un texte destiné à un modèle GPT. |
| `claude-opus-prompt-optimizer` | Filtre : un texte destiné à Claude Opus. |
| `claude-fable-prompt-optimizer` | Filtre : un texte destiné à Claude Fable. |
| `gemini-neon-prompt-optimizer` | Prépare les prompts et les mandats destinés à Gemini 4 Neon. |
| `unslop` | Filtre : un texte destiné à un humain. |

Le script `rc_state.py` tient le registre du programme et `rc_footprint.py` mesure ce qu'une livraison ajoute au dépôt. Le [garde de lancement](docs/utilisation.md#le-garde-de-lancement) peut bloquer une délégation non inscrite au registre dans Codex local et Claude Code. Il se configure par projet. Dans Codex, tu dois aussi approuver le garde avant sa première utilisation. La [fiche facultative de vérification](package/rc-coordinate-development/references/evidence.md) recoupe les archives compatibles avec un plan précis de 22 étapes. Le réviseur décide de leur portée.

## Où en est la stack

Les essais des configurations précédentes comprennent un projet réel de cinq vagues sur trois jours, plusieurs campagnes sur de petits programmes et deux entretiens de démarrage le 3 décembre 2026. La nouvelle répartition Opus, Astra et Neon reste à éprouver sur un programme complet, notamment pour la contre-revue du mandat et le passage de relais entre pilotes.

La [qualification](docs/qualification.md) dit ce qui a été essayé, avec quoi et dans quelles limites. L'[historique](docs/historique.md) garde l'histoire des versions, les configurations de modèles essayées et l'organisation du dépôt.

## Vérifier le dépôt

Python 3.10 ou ultérieur, bibliothèque standard seulement.

```powershell
python -B tools/check.py
```

La commande vérifie les empreintes du paquet et lance toutes les suites de tests sur une copie isolée, sans réseau et sans toucher à tes profils. Elle dure une vingtaine de minutes.

## Licence

MIT : [LICENSE](LICENSE). `unslop` est adapté de pstack de Lauren Tan (Poteto), et `rc-start-project` reprend la méthode d'entretien et les formats de glossaire et de fiche de décision des skills de Matt Pocock ; leurs notices sont dans [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
