# RC — stack de pilotage agentique

Huit skills pour démarrer, préparer et piloter le développement d’un projet dans T3 Code : quatre skills RC et les quatre skills de filtre qu'ils appellent. Le paquet est écrit par rôle (pilote, champions, réviseurs) et c'est le mandat qui nomme les modèles ; la configuration retenue est un pilote Fable, des champions Opus et des réviseurs GPT ([configurations](#configurations)).

**Par où commencer :** dans un fil neuf du projet, demande « Utilise `rc-start-project` pour démarrer ce projet ». Un projet qui n'a ni mandat écrit ni registre commence par ce skill ; le pilote y renvoie s'il est appelé avant ([guide d'utilisation](docs/utilisation.md)).

| Skill | Rôle |
|---|---|
| `rc-start-project` | À lancer en premier. Mener l'entretien de démarrage : résultats, modèles par rôle, autonomie, limites ; écrire le mandat, le registre et le message de lancement du pilote. |
| `rc-coordinate-development` | Choisir les lots prêts, préparer les vagues, lancer le travail autorisé et poursuivre après les jalons. |
| `rc-prepare-socle-prompts` | Préparer et harmoniser les mandats des champions, leurs interfaces et leurs preuves attendues. |
| `rc-prepare-supervisor` | Préparer un mandat de supervision qui soutient les champions et conserve les limites de la mission. |
| `gpt-prompt-optimizer` | Dépendance : passe unique sur un prompt destiné à GPT, ou sur la remise d'un enfant à un parent GPT. |
| `claude-opus-prompt-optimizer` | Dépendance : passe unique sur un prompt destiné à Opus, ou sur la remise d'un enfant à un parent Opus. |
| `claude-fable-prompt-optimizer` | Dépendance : passe unique sur un prompt destiné à Fable, ou sur la remise d'un enfant à un parent Fable. |
| `unslop` | Dépendance : passe finale sur un livrable destiné à un humain, invocation explicite seulement. |

Le même pilote coordonne et supervise par défaut. Le paquet fournit aussi `rc_state.py` pour l'état durable du programme, les événements et la reprise, `rc_footprint.py` pour mesurer ce qu'un candidat ajoute, et `rc_launch_guard.py`, un garde qui, une fois installé dans les réglages du projet, fait refuser par l'hôte le lancement d'un agent par un pilote Claude quand le registre lisible d'un programme actif ne porte aucune intention de lancement en attente ([exception et limites](docs/utilisation.md#le-garde-de-lancement)) ; `tools/rc_update.py` met à jour les skills de façon contrôlée.

## Version

Ce dépôt contient la **v10 « pertinence »**, candidate du 16 novembre 2026. Elle part d'un constat : les agents ajoutent plus de code, de tests, de documents et de commentaires que le mandat n'en demande, et ce qu'ils écrivent en markdown est ensuite suivi comme une règle. Trois changements :

- `rc_footprint.py` mesure ce qu'un candidat ajoute : lignes de produit, de tests et de documents, commentaires, croissance d'un tour de revue à l'autre. L'auteur ne déclare plus ces chiffres ; pilote, auteur et réviseur relancent la même commande. `--wave-dir <dossier>` mesure aussi ce que le pilote et ses acteurs écrivent dans le dossier de la vague (mots de prose, octets de données, lignes de scripts) et, avec un diff, lève `writing_outweighs_diff` quand les mots dépassent 2 000 plus 30 par ligne ajoutée, sans rien refuser.
- Chaque ajout répond à une exigence du mandat ou à un comportement nommé, sinon il sort du candidat. Le réviseur reçoit un [brief](package/rc-coordinate-development/references/review-brief.md) qui lui demande de chercher ces ajouts, de prouver ses constats bloquants et de proposer le correctif qui retire. Les tours de revue sont plafonnés, et un tour qui a fait grossir le diff commence par couper.
- Un écrit hérité (document, commentaire, remise) est un contexte, pas une preuve. Le jardin dit quels écrits supprimer, et une règle d'`AGENTS.md` sans commande qui l'applique devient un signal de jardinage.

Le 23 novembre 2026, le retour d'un premier projet réel a retiré de la conduite ce qu'elle faisait écrire en double et rendu les outils plus parlants : les rapports ne sont plus rendus deux fois, les opérations d'une écriture d'état se lisent sur l'entrée standard, les refus rencontrés sur ce projet disent comment les lever, `rc_footprint.py` mesure aussi le dossier de vague, et le moteur refuse cinq cas qu'il laissait passer ([qualification](docs/qualification.md)).

La lecture obligatoire du pilote ne dépasse pas 3 986 mots, hors annexes lues à leur déclencheur (l'annexe T3 Code en ajoute environ 700), et `tools/check.py` échoue si elle dépasse ce budget. Les formats d'état ne changent pas ; `rc_state.py` refuse les clés que le format ne connaît pas et ramène le retour d'un acteur à une commande ; `claude-fable-prompt-optimizer` devient la quatrième dépendance. Deux configurations de pilotes ont conduit la v10 sur deux petits programmes, puis deux campagnes l'ont éprouvée et fait corriger, trente agents GPT-6.1 Sol puis vingt-cinq agents Fable 5.2 ; la configuration retenue est un pilote Fable qui décide et encadre, des champions Opus et des réviseurs GPT : choix et sources dans [sources v10](docs/sources-v10.md), statut dans [qualification](docs/qualification.md).

La **v9.1.2**, version précédente, généralise la v9.1.1 sans changement de moteur, de format ou de conduite. Les noms `rc-*` restent un préfixe historique pour préserver les installations. La référence v9.1.1 est figée par le tag du même nom dans l’archive privée, sa fixture incluse et `provenance.json`.

La **v9.1.1** est le correctif de la v9.1 issu de ses essais de contrôle : la règle « critère ambigu → question » ne se déclenche plus que si le choix change un effet protégé par le mandat (une forme écrite littéralement fait foi), les refus d'une vague v2 ne portent plus le préfixe `v1-fields:`, et `init --template` indique quand `prompt_artifact` devient obligatoire. La v9.1 est une correction de la v9 « jardin » tirée d'une campagne d'essais réels du 11 novembre 2026 : des pilotes et sous-agents `gpt-6.1-sol` ont conduit la v9 sur dix petits programmes. Quatre essais sur dix n'avaient produit aucun code, d'abord parce que la v9 interdisait d'écrire un état à la main sans offrir de commande pour le créer. La v9.1 ajoute `rc_state.py init` (création, squelette typé, remplacement d'un état initial invalide), des refus qui nomment champ et type, et corrige les règles trop coûteuses ou ambiguës relevées par les essais. Campagne, défauts et corrections : [campagne v9.1](docs/campagne-v9.1.md) ; statut, revues et essais rejoués : [qualification](docs/qualification.md). La v9 acceptée le 10 novembre 2026 reste la référence précédente : `provenance.json` (`v9_reference`) et `tests/fixtures/v9/` ; la v8 garde `v8_reference` et `tests/fixtures/v8/`.

La v9 fait de l'environnement du projet un livrable : `AGENTS.md` court et boucle de feedback rapide. Elle ajoute aux vagues des cycles de jardinage (simplifier, harmoniser, optimiser) déclenchés par des signaux et bornés par une règle d'arrêt. Elle fixe des règles de valeur et d'élagage des tests, sans cliquet ni affaiblissement d'invariant. Elle renforce la continuité autonome et allège la lecture du pilote : 5 321 mots avant d'agir en v8, environ 3 500 en v9, la mécanique du moteur passant dans `engine.md`, lu sur erreur ou reprise. Les choix et leurs sources sont dans [sources v9](docs/sources-v9.md). En v9.1, les formats programme/vague (`rc-program/1`, vague v2), `check_wave.py` et les dépendances ne changent pas ; `rc_state.py` gagne `init` et des messages par champ, et tout état v9 valide le reste.

Une épreuve exploratoire v8/v9 a été menée sur 21 scénarios figés, avec une exécution par version et deux correcteurs aveugles ; ses effectifs bruts et ses limites sont dans la qualification. Aucun gain général de conduite, de temps ou d'autonomie n'est revendiqué.

## Configurations

Le statut dit ce qui a été essayé avec le paquet, pas ce qui fonctionnerait ailleurs. Détail et limites de chaque essai dans la [qualification](docs/qualification.md).

| Configuration | Statut | Ce qui l'étaye |
|---|---|---|
| Pilote Fable 5.2, champions Opus 5.5, réviseurs GPT-6.2 Astra | Retenue depuis le 17 novembre 2026 | Un projet réel de cinq vagues sur trois jours, et les revues de ce dépôt depuis cette date. Aucune campagne ni essai comparatif. |
| Pilote Fable 5.2, champions Opus 5.5, réviseurs GPT-6.1 Sol | Retenue jusqu'au 17 novembre 2026, réviseur remplacé | Deux essais comparatifs sur de petits programmes, puis la campagne du 17 novembre 2026 (vingt-cinq agents Fable 5.2). |
| Pilote Opus 5.5 consultant un senior Fable 5.2 | Essayée, non retenue | Les deux mêmes essais comparatifs ; le rôle de senior est retiré du paquet. |
| Pilotes et sous-agents GPT-6.1 Sol | Essayée, non retenue | Campagne v9.1 du 11 novembre 2026 sur dix petits programmes, puis campagne v10 de trente agents. |
| GPT-6.2 Sol | Optimiseur seul | `gpt-prompt-optimizer` qualifié le 1er décembre 2026 pour Astra et Sol sur huit entrées ; aucun programme conduit avec GPT-6.2 Sol. |
| Autre modèle, ou autre runtime que T3 Code | Non qualifiée | Aucun essai. |

Hors le projet réel de trois jours, les essais portent sur de petits programmes. Aucun ne mesure la tenue du paquet sur plusieurs semaines de production.

## Vérifier le dépôt

Python 3.10 ou ultérieur, bibliothèque standard uniquement. La validation de référence est effectuée sous Windows ; les tests de jonctions NTFS sont propres à cet environnement.

```powershell
python -B tools/check.py
```

La commande vérifie les empreintes du paquet et de la provenance et le budget de lecture du pilote, lance les suites d'état, de mise à jour (historique v7, distribution à huit skills, mises à jour réelles depuis la v8, la v9, la v9.1, la v9.1.1 et la v9.1.2), de paquet et d'empreinte, puis la validation structurelle. Les étapes tournent en mode isolé sur une copie vérifiée des fichiers que liste la provenance. Elle écrit dans un nouveau dossier `.local/` un `summary.json` : identité du candidat, empreintes des entrées, commandes, collectes, skips et journaux. Une étape ne passe que si sa collecte correspond au nombre déclaré, sans échec ni skip non déclaré ; un code de sortie nul ne suffit pas. Elle utilise des fichiers synthétiques et des profils factices, sans réseau ; elle n'installe aucun skill dans les profils actifs.

## Installation et usage

Les huit dossiers à installer sont dans `package/`. Lire [les instructions d'installation](docs/installation.md) avant de modifier un profil existant : une dépendance déjà présente et personnalisée n'est jamais écrasée.

Pour lancer un premier chantier, lire le [guide d'utilisation](docs/utilisation.md) : choix des modèles, mandat type, habitudes qui gardent le registre à jour.

Dans T3 Code, le pilote a besoin d'un mandat qui précise les résultats attendus, les autorisations, les ressources disponibles et les critères de fin. Les skills utilisent les outils réellement exposés par le runtime ; ils ne créent pas à eux seuls de service de réveil ni d'ordonnanceur. Les copies des optimiseurs portent des faits fournisseurs datés : nommer le modèle réellement visé. Un skill qu'elles citent hors du paquet reste externe.

Le dossier `package/` utilise des descriptions génériques. Pour chaque projet, fournir son mandat, ses instructions, son backlog et ses autorisations ; aucun profil privé supplémentaire n’est nécessaire. La généralisation des descriptions ne qualifie pas un nouveau runtime ou un autre modèle.

## Organisation

```text
package/              Huit skills : quatre RC et quatre dépendances de filtre
manifest.json         Manifeste v10 (format rc-update-manifest/2, distribution et rôles)
tools/                Vérification, validation structurelle et mise à jour
tests/state/          Tests de l'état et de la reprise (v9, v9.1 et v10)
tests/updater/        Tests sur profils factices : historique v7, distribution v8, mises à jour depuis v8 à v9.1.2
tests/footprint/      Tests de rc_footprint.py sur des dépôts git temporaires
tests/package/        Paquet déplacé, ressources, métadonnées, scripts vendored, scénarios
tests/qualification/  Scénarios figés de l'épreuve exploratoire ; résultats dans la qualification
tests/fixtures/       Versions historiques nécessaires aux tests (31 octobre, v2, v6, v7 à v9.1.2)
docs/                 Installation, dépendances, sources, campagne d'essais, qualification
provenance.json       Origine et empreintes des fichiers (format 2)
```

Les journaux T3, données métier, profils actifs, secrets, archives complètes de développement et textes complets des sources de recherche ne font pas partie de ce dépôt. Ce dépôt est distribué sous licence MIT : [LICENSE](LICENSE). Unslop est adapté de pstack de Lauren Tan (Poteto), et `rc-start-project` reprend la méthode d'entretien et les formats de glossaire et de fiche de décision des skills de Matt Pocock ; leurs notices MIT sont conservées dans [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Les trois optimiseurs ont été créés par le propriétaire du dépôt, selon ses déclarations du 12 novembre 2026 (GPT, Opus) et du 16 novembre 2026 (Fable, mis à jour dans ce dépôt : [dépendances](docs/dependencies.md)).

Le nom du projet d’origine est retiré de ce dépôt : dans les fixtures historiques (31 octobre, v2, v6, v7 à v9.1.1), il est remplacé par « RC » et leurs manifestes sont réalignés. Ces fixtures ne sont donc plus les octets de la lignée privée ; les empreintes de manifestes citées dans les archives de qualification et les anciens SHA de commits de la provenance identifient cette lignée, absente de l’historique du dépôt public. Les fixtures incluses et leurs empreintes permettent de refaire les contrôles sans accès à cet historique.
