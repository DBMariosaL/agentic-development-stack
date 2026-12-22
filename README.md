# RC — stack de pilotage agentique

RC fait développer un projet par des agents dans T3 Code, par vagues successives, pendant que tu restes responsable du code. Tu dis une fois ce que tu veux et ce que tu autorises ; un pilote découpe le travail, lance des agents, fait relire ce qu'ils livrent et enchaîne, sans te redemander ce que tu as déjà décidé.

Trois idées tiennent la stack :

- **Autonome.** Après l'entretien de démarrage, le programme avance seul : le pilote enchaîne les vagues, et passe le relais à un fil neuf avant que le sien ne s'alourdisse.
- **Vérifiée.** Tu réponds du code sans l'avoir écrit, donc chaque livraison passe par des contrôles : un registre qui dit ce qui est lancé et accepté, une preuve par livraison, des revues indépendantes selon le risque, une revue globale à intervalle fixe.
- **Modulaire.** Rien n'est imposé. Le modèle de chaque rôle, le degré d'autonomie, le nombre d'agents, la cadence des revues et des relais sont des réponses que tu donnes à l'entretien. La stack conseille, tu décides, et le mandat que tu confirmes fait foi.

## Démarrer

1. Installe les onze skills du dossier `package/` dans ton profil ([installation](docs/installation.md)).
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

## Demander un conseil

Dans n'importe quel fil, avec ou sans programme en cours, tu peux écrire « fais un conseil avec Astra medium, Neon high et Fable medium sur… ». L'agent du fil charge `rc-council` : il prépare un dossier neutre, consulte en lecture seule des modèles de fournisseurs différents, vérifie lui-même ce qui porte leurs avis et te remet une seule recommandation, avec les désaccords qui restent. Trois formes existent : des avis croisés en un tour, une délibération en trois tours avec vote sur un texte commun, et la revue croisée d'un candidat ou d'une fonctionnalité. Le conseil ne décide rien à ta place et n'autorise rien : [mode d'emploi](docs/utilisation.md#demander-un-conseil).

## Demander un check visuel

Dans n'importe quel fil, tu peux écrire « check visuel de l'avancement du pilote depuis le dernier check ». L'agent du fil charge `check-visuel` : il relit l'état réel du fil visé et de ses sous-agents, puis affiche un visuel qui se lit en quelques secondes. Tu y vois si tu dois intervenir, ce qui a changé, qui fait quoi, ce qui est prouvé et la suite prévue. Une réponse d'une centaine de mots l'accompagne. Le check est en lecture seule : il ne lance, n'arrête et ne relance rien, et n'écrit à aucun des fils observés : [mode d'emploi](docs/utilisation.md#demander-un-check-visuel).

## Les onze skills

| Skill | Usage |
|---|---|
| `rc-start-project` | À lancer en premier. Entretien de démarrage, mandat, registre, message de lancement du pilote. |
| `rc-coordinate-development` | Piloter : choisir le travail prêt, lancer les vagues, faire relire, accepter, poursuivre. |
| `rc-prepare-socle-prompts` | Écrire les mandats des champions et tenir l'`AGENTS.md` court du projet. |
| `rc-prepare-supervisor` | Écrire le mandat d'un superviseur séparé, quand il est imposé. |
| `rc-council` | Tenir un conseil de plusieurs modèles sur une décision, une suite à donner ou un candidat, et remettre une recommandation. |
| `check-visuel` | Montrer en un visuel où en sont un fil, un pilote ou des sous-agents, sans rien lancer ni modifier. |
| `gpt-prompt-optimizer` | Filtre : un texte destiné à un modèle GPT. |
| `claude-opus-prompt-optimizer` | Texte destiné à Claude Opus 5.6 par défaut, ou à 5.5 et 5 sur demande ([détails](docs/dependencies.md)). |
| `claude-fable-prompt-optimizer` | Filtre : un texte destiné à Claude Fable. |
| `gemini-neon-prompt-optimizer` | Prépare les prompts et les mandats destinés à Gemini 4 Neon. |
| `unslop` | Filtre : un texte destiné à un humain. |

Le script `rc_state.py` tient le registre du programme et `rc_footprint.py` mesure ce qu'une livraison ajoute au dépôt. Le [garde de lancement](docs/utilisation.md#le-garde-de-lancement) peut bloquer une délégation non inscrite au registre dans Codex local et Claude Code. Il se configure par projet. Dans Codex, tu dois aussi approuver le garde avant sa première utilisation. La [fiche facultative de vérification](package/rc-coordinate-development/references/evidence.md) recoupe les archives compatibles avec un plan précis de 22 étapes. Le réviseur décide de leur portée.

## Où en est la stack

Les essais des configurations précédentes comprennent un projet réel de cinq vagues sur trois jours, plusieurs campagnes sur de petits programmes et deux entretiens de démarrage le 3 décembre 2026. La nouvelle répartition Opus, Astra et Neon reste à éprouver sur un programme complet, notamment pour la contre-revue du mandat et le passage de relais entre pilotes. Le skill `rc-council`, ajouté le 18 décembre 2026, est écrit d'après deux conseils tenus à la main la veille ; il n'a pas encore été exécuté tel quel. Le skill `check-visuel`, ajouté le même jour, reprend la forme des checks demandés à la main les 16 et 17 décembre sur un projet réel ; un agent sans contexte l'a exécuté une fois de bout en bout sur ce projet, sans essai comparatif.

La v11 « simplification et performances », du 19 décembre 2026, ramène la lecture obligatoire du pilote de 4 893 à 3 382 mots, sous le plafond ferme de 3 400 ; l'objectif initial de 2 532 mots est acté non atteint, faute de pouvoir retirer davantage sans perdre une consigne nécessaire avant effet. Le moteur gagne `op: remove`, `write --transition`, une borne facultative `envelope.max_candidate_rounds` et des avertissements non bloquants `size_warnings` ; `participating_journals()` est optimisée et `tools/check.py` accepte `--jobs` pour lancer ses étapes de test en parallèle. L'ensemble est qualifié hors ligne sur une branche locale, par le banc comparatif et les doubles revues strictes de l'étape `R4`. La revue finale de l'étape `R5`, les essais en situation avec des agents réels et l'installation dans les profils actifs sont des étapes distinctes, non exécutées.

La v11 a ensuite conduit une refonte réelle de onze vagues avec quatre pilotes. La v11.1, du 22 décembre 2026, en corrige les défauts constatés : manuel du moteur ouvert trop tôt, relectures comptées par vague au lieu du lot, écritures séparées sans besoin, essais joués trop tard et règles de clôture oubliées. Elle est vérifiée hors ligne et n'a encore servi à aucun agent réel.

La [qualification](docs/qualification.md) dit ce qui a été essayé, avec quoi et dans quelles limites. L'[historique](docs/historique.md) garde l'histoire des versions, les configurations de modèles essayées et l'organisation du dépôt.

## Vérifier le dépôt

Python 3.10 ou ultérieur, bibliothèque standard seulement.

```powershell
python -B tools/check.py
```

La commande vérifie les empreintes du paquet et lance toutes les suites de tests sur une copie isolée, sans réseau et sans toucher à tes profils. Par défaut, les étapes tournent l'une après l'autre (`DEFAULT_JOBS = 1`). `--jobs 2` ou `--jobs 3` lance deux ou trois étapes de test à la fois, chacune dans son propre dossier temporaire, et les résultats restent rendus dans l'ordre de `STEPS` :

```powershell
python -B tools/check.py --jobs 2
python -B tools/check.py --jobs 3
```

Durées mesurées hors ligne à l'étape `R4` sur le commit `f69c33e4`, en 3 cycles alternés de 3 exécutions sur un poste Windows à 12 CPU logiques (537 tests, 738 contrôles de structure, 0 skip) : médiane de 604,7 s en séquentiel, soit environ 10 minutes ; 310,2 s avec `--jobs 2`, environ 5 minutes ; 279,6 s avec `--jobs 3`, environ 4 min 40 s. Ces durées valent pour ce commit et ce poste ; elles ne mesurent pas les commits suivants.

## Licence

MIT : [LICENSE](LICENSE). `unslop` est adapté de pstack de Lauren Tan (Poteto), `rc-start-project` reprend la méthode d'entretien et les formats de glossaire et de fiche de décision des skills de Matt Pocock, et `rc-council` adapte le skill `council` de tstack de Theo Browne ; leurs notices sont dans [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). `check-visuel` reprend la méthode du skill `catch-up` du même tstack, sans en copier de fichier ; la notice le précise.
