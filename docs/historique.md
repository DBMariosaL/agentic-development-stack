# Historique, configurations essayées et organisation du dépôt

Cette page reprend ce que le README portait jusqu'au 3 décembre 2026 : l'histoire des versions, les configurations de modèles essayées, le détail du contrôle du dépôt et son organisation. Le [README](../README.md) ne garde que la présentation ; les preuves de chaque version sont dans la [qualification](qualification.md).

## Versions

### v11.1 « premiers retours réels » (22 décembre 2026)

La refonte web et Android d'un projet réel a servi de premier essai à la v11 : quatre pilotes successifs, 79 agents délégués et onze vagues acceptées. Elle a montré que les agents de surveillance avaient disparu et que les états restaient légers, mais que chaque agent coûtait autant d'écritures qu'avant. La v11.1 corrige cinq points :

- **Lecture au démarrage.** Les quatre pilotes ouvraient `engine.md` dès le départ, pour l'ordre des étapes ou le relais. Ces deux sujets ont maintenant leur fiche, `wave-course.md` et `pilot-relay.md`. `engine.md` ne se lit plus que sur un refus inexpliqué, une opération incertaine, une adoption ou une migration.
- **Borne de relecture par lot.** L'option `envelope.rounds_per_batch` compte les tours par lot, nommé dans `batch` sur le candidat et ses revues. Un tour sans lot compte pour tous. Sans l'option, rien ne change.
- **Écritures groupées.** `wave-course.md` donne une seule écriture par étape, intentions de lancement comprises. Il remplace `write-transition.md`.
- **Contrôles différés.** Un essai que seul le contrôle général joue est rejoué dans la vague qui touche ses fichiers.
- **Règles oubliées.** Mesure d'empreinte, brief de revue, revue globale et jardinage sont rattachés à la clôture. `rc_state.py` les rappelle par une ligne `reminder` au moment utile, sans rien refuser.

Aucun agent réel n'a encore travaillé avec la v11.1. Mesures et limites : [qualification](qualification.md#premiers-retours-réels-et-v111-22-décembre-2026).

### v11 « simplification et performances » (19 décembre 2026)

La **v11 « simplification et performances »**, candidate du 19 décembre 2026 sur une branche locale, allège ce que le pilote lit et écrit sans retirer de garde-fou :

- **Lecture obligatoire.** Elle passe de 4 893 à 3 382 mots : 2 917 pour le tronc commun et 465 pour l'annexe T3. Les plafonds de `tools/check.py` sont abaissés à 2 930 et 470, soit 3 400. La lecture cumulée d'une vague nominale, annexes déclenchées comprises (`T1b`), reste sous 4 893 mots, et `engine.md` compte 3 546 mots pour un plafond de 3 550. L'objectif initial de 2 532 mots au plus est acté non atteint. Sept annexes lues à leur déclencheur sont ajoutées : `acceptance.md`, `host-t3-situations.md`, `interruptions.md`, `launch-guard.md`, `state-options.md`, `wave-guarantees.md` et `write-transition.md`.
- **Moteur.** `rc_state.py` reste un fichier unique : 143 fonctions, une somme cyclomatique AST de 1 400 pour un plafond de 1 411, un maximum de 95 contre 106 auparavant ; `guarded_write` (49) et `cmd_reconcile` (63) ne changent pas. Il gagne `op: remove`, `write --transition`, la borne facultative `envelope.max_candidate_rounds` avec sa dérogation conjointe (une entrée dans `envelope.overrides` et sa ligne canonique `envelope-override:` dans `decisions`), des avertissements non bloquants `size_warnings` et une optimisation de `participating_journals()`.
- **Contrôle du dépôt.** `tools/check.py --jobs` lance les étapes de test en parallèle : `DEFAULT_JOBS = 1`, ordre `LPT_ORDER` pour `N > 1`, variables `TMPDIR`, `TMP` et `TEMP` isolées par étape. Sur le commit `f69c33e4`, 3 cycles alternés de 3 exécutions donnent un gain apparié médian de 40,86 % à 2 processus et de 52,37 % à 3 processus, avec 9 exécutions vertes sur 9.
- **Limites.** La qualification est hors ligne uniquement, sans essai avec des agents réels (0 essai live). Rien n'est installé dans les profils actifs et `main` est inchangée. Les mesures sont détaillées dans la [qualification](qualification.md#simplification-et-performances-v11-19-décembre-2026).

### v10 « pertinence » (16 novembre 2026)

Ce dépôt contient la **v10 « pertinence »**, candidate du 16 novembre 2026. Elle part d'un constat : les agents ajoutent plus de code, de tests, de documents et de commentaires que le mandat n'en demande, et ce qu'ils écrivent en markdown est ensuite suivi comme une règle. Trois changements :

- `rc_footprint.py` mesure ce qu'un candidat ajoute : lignes de produit, de tests et de documents, commentaires, croissance d'un tour de revue à l'autre. L'auteur ne déclare plus ces chiffres ; pilote, auteur et réviseur relancent la même commande. `--wave-dir <dossier>` mesure aussi ce que le pilote et ses acteurs écrivent dans le dossier de la vague (mots de prose, octets de données, lignes de scripts) et, avec un diff, lève `writing_outweighs_diff` quand les mots dépassent 2 000 plus 30 par ligne ajoutée, sans rien refuser.
- Chaque ajout répond à une exigence du mandat ou à un comportement nommé, sinon il sort du candidat. Le réviseur reçoit un [brief](../package/rc-coordinate-development/references/review-brief.md) qui lui demande de chercher ces ajouts, de prouver ses constats bloquants et de proposer le correctif qui retire. Les tours de revue sont plafonnés, et un tour qui a fait grossir le diff commence par couper.
- Un écrit hérité (document, commentaire, remise) est un contexte, pas une preuve. Le jardin dit quels écrits supprimer, et une règle d'`AGENTS.md` sans commande qui l'applique devient un signal de jardinage.

Le 23 novembre 2026, le retour d'un premier projet réel a retiré de la conduite ce qu'elle faisait écrire en double et rendu les outils plus parlants : les rapports ne sont plus rendus deux fois, les opérations d'une écriture d'état se lisent sur l'entrée standard, les refus rencontrés sur ce projet disent comment les lever, `rc_footprint.py` mesure aussi le dossier de vague, et le moteur refuse cinq cas qu'il laissait passer ([qualification](qualification.md)).

La lecture obligatoire du pilote ne dépasse pas 3 986 mots, hors annexes lues à leur déclencheur, dont celle de T3 Code, et `tools/check.py` échoue si elle dépasse ce budget. Les formats d'état ne changent pas ; `rc_state.py` refuse les clés que le format ne connaît pas et ramène le retour d'un acteur à une commande ; `claude-fable-prompt-optimizer` devient la quatrième dépendance. Deux configurations de pilotes ont conduit la v10 sur deux petits programmes, puis deux campagnes l'ont éprouvée et fait corriger, trente agents GPT-6.1 Sol puis vingt-cinq agents Fable 5.2 ; la configuration retenue à l'époque était un pilote Fable qui décide et encadre, des champions Opus et des réviseurs GPT : choix et sources dans [sources v10](sources-v10.md), statut dans [qualification](qualification.md).

Le 18 décembre 2026, le paquet reçoit un dixième skill, `rc-council`, qui tient un conseil de plusieurs modèles sur demande : avis croisés en un tour, délibération en trois tours avec vote sur un texte commun, ou revue croisée d'un candidat. Il adapte le skill `council` de tstack au déroulé de deux conseils tenus à la main la veille sur un projet réel ([mode d'emploi](utilisation.md#demander-un-conseil)). Les choix écartés en v8 et en v10 tiennent toujours : le conseil n'est pas permanent, une note sur dix n'apparaît que sur demande et ne tranche rien, un vote n'accepte aucun code, et l'accord a un plafond de deux versions votées. Le skill n'a pas encore été exécuté tel quel.

Le même jour, le paquet reçoit un onzième skill, `check-visuel`, qui produit sur demande un point d'avancement visuel sur un fil, un pilote, une vague ou des sous-agents dans T3 Code ([mode d'emploi](utilisation.md#demander-un-check-visuel)). Il reprend la forme des checks demandés à la main les 16 et 17 décembre sur un projet réel et la méthode du skill `catch-up` de tstack : constater l'état réel avant de résumer, verdict d'abord, une seule prochaine étape. Il est en lecture seule et sans délégation. Un agent GPT-6.3 Astra sans contexte l'a exécuté une fois sur ce projet ; ses remarques ont été intégrées. Aucun essai comparatif, aucun essai avec un exécutant Claude ou Gemini.

### Versions antérieures (v9 à v9.1.2)

La **v9.1.2**, version précédente, généralise la v9.1.1 sans changement de moteur, de format ou de conduite. Les noms `rc-*` restent un préfixe historique pour préserver les installations. La référence v9.1.1 est figée par le tag du même nom dans l’archive privée, sa fixture incluse et `provenance.json`.

La **v9.1.1** est le correctif de la v9.1 issu de ses essais de contrôle : la règle « critère ambigu → question » ne se déclenche plus que si le choix change un effet protégé par le mandat (une forme écrite littéralement fait foi), les refus d'une vague v2 ne portent plus le préfixe `v1-fields:`, et `init --template` indique quand `prompt_artifact` devient obligatoire. La v9.1 est une correction de la v9 « jardin » tirée d'une campagne d'essais réels du 11 novembre 2026 : des pilotes et sous-agents `gpt-6.1-sol` ont conduit la v9 sur dix petits programmes. Quatre essais sur dix n'avaient produit aucun code, d'abord parce que la v9 interdisait d'écrire un état à la main sans offrir de commande pour le créer. La v9.1 ajoute `rc_state.py init` (création, squelette typé, remplacement d'un état initial invalide), des refus qui nomment champ et type, et corrige les règles trop coûteuses ou ambiguës relevées par les essais. Campagne, défauts et corrections : [campagne v9.1](campagne-v9.1.md) ; statut, revues et essais rejoués : [qualification](qualification.md). La v9 acceptée le 10 novembre 2026 reste la référence précédente : `provenance.json` (`v9_reference`) et `tests/fixtures/v9/` ; la v8 garde `v8_reference` et `tests/fixtures/v8/`.

La v9 fait de l'environnement du projet un livrable : `AGENTS.md` court et boucle de feedback rapide. Elle ajoute aux vagues des cycles de jardinage (simplifier, harmoniser, optimiser) déclenchés par des signaux et bornés par une règle d'arrêt. Elle fixe des règles de valeur et d'élagage des tests, sans cliquet ni affaiblissement d'invariant. Elle renforce la continuité autonome et allège la lecture du pilote : 5 321 mots avant d'agir en v8, environ 3 500 en v9, la mécanique du moteur passant dans `engine.md`, lu sur erreur ou reprise. Les choix et leurs sources sont dans [sources v9](sources-v9.md). En v9.1, les formats programme/vague (`rc-program/1`, vague v2), `check_wave.py` et les dépendances ne changent pas ; `rc_state.py` gagne `init` et des messages par champ, et tout état v9 valide le reste.

Une épreuve exploratoire v8/v9 a été menée sur 21 scénarios figés, avec une exécution par version et deux correcteurs aveugles ; ses effectifs bruts et ses limites sont dans la qualification. Aucun gain général de conduite, de temps ou d'autonomie n'est revendiqué.

## Configurations

Le statut dit ce qui a été essayé avec le paquet, pas ce qui fonctionnerait ailleurs. Détail et limites de chaque essai dans la [qualification](qualification.md).

| Configuration | Statut | Ce qui l'étaye |
|---|---|---|
| Pilote GPT-6.3 Astra, champions Opus 5.5, réviseurs Fable 5.2 | Conseillée depuis le 12 décembre 2026 | Choix du propriétaire. Aucun essai comparatif de cette répartition. |
| Pilote Fable 5.2, champions Opus 5.5, réviseurs GPT-6.2 Astra | Du 17 novembre au changement du 12 décembre 2026 | Un projet réel de cinq vagues sur trois jours et les revues de ce dépôt sur cette période. Aucune campagne ni essai comparatif. |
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

La commande vérifie les empreintes du paquet et de la provenance et le budget de lecture du pilote, lance les suites d'état, de mise à jour (historique v7, distribution à onze skills, mises à jour réelles depuis la v8, la v9, la v9.1, la v9.1.1 et la v9.1.2), de paquet et d'empreinte, puis la validation structurelle. `--jobs 2` ou `--jobs 3` lance deux ou trois étapes de test à la fois (défaut `1`) ; les durées et le parallélisme mesurés sur le commit `f69c33e4` sont dans la [qualification](qualification.md#simplification-et-performances-v11-19-décembre-2026). Les étapes tournent en mode isolé sur une copie vérifiée des fichiers que liste la provenance. Elle écrit dans un nouveau dossier `.local/` un `summary.json` : identité du candidat, empreintes des entrées, commandes, collectes, skips et journaux. Une étape ne passe que si sa collecte correspond au nombre déclaré, sans échec ni skip non déclaré ; un code de sortie nul ne suffit pas. Elle utilise des fichiers synthétiques et des profils factices, sans réseau ; elle n'installe aucun skill dans les profils actifs.

## Notes d'usage

Les onze dossiers à installer sont dans `package/`. Lire [les instructions d'installation](installation.md) avant de modifier un profil existant : une dépendance déjà présente et personnalisée n'est jamais écrasée.

Pour lancer un premier chantier, lire le [guide d'utilisation](utilisation.md) : choix des modèles, mandat type, habitudes qui gardent le registre à jour.

Dans T3 Code, le pilote a besoin d'un mandat qui précise les résultats attendus, les autorisations, les ressources disponibles et les critères de fin. Les skills utilisent les outils réellement exposés par le runtime ; ils ne créent pas à eux seuls de service de réveil ni d'ordonnanceur. Les copies des optimiseurs portent des faits fournisseurs datés : nommer le modèle réellement visé. Un skill qu'elles citent hors du paquet reste externe.

Le dossier `package/` utilise des descriptions génériques. Pour chaque projet, fournir son mandat, ses instructions, son backlog et ses autorisations ; aucun profil privé supplémentaire n’est nécessaire. La généralisation des descriptions ne qualifie pas un nouveau runtime ou un autre modèle.

## Organisation

```text
package/              Onze skills : six RC et cinq dépendances de filtre
manifest.json         Manifeste courant (format rc-update-manifest/2, distribution rc-core-with-dependencies-6 et rôles)
tools/                Vérification, validation structurelle et mise à jour
tests/state/          Tests de l'état et de la reprise (v9, v9.1, v10 et v11)
tests/updater/        Tests sur profils factices : historique v7, distribution v8, mises à jour depuis v8 à v9.1.2
tests/footprint/      Tests de rc_footprint.py sur des dépôts git temporaires
tests/package/        Paquet déplacé, ressources, métadonnées, scripts vendored, scénarios
tests/qualification/  Scénarios figés de l'épreuve exploratoire ; résultats dans la qualification
tests/fixtures/       Versions historiques nécessaires aux tests (31 octobre, v2, v6, v7 à v9.1.2)
docs/                 Installation, dépendances, sources, campagne d'essais, qualification
provenance.json       Origine et empreintes des fichiers (format 2)
```

Les journaux T3, données métier, profils actifs, secrets, archives complètes de développement et textes complets des sources de recherche ne font pas partie de ce dépôt. Ce dépôt est distribué sous licence MIT : [LICENSE](../LICENSE). Unslop est adapté de pstack de Lauren Tan (Poteto), `rc-start-project` reprend la méthode d'entretien et les formats de glossaire et de fiche de décision des skills de Matt Pocock, et `rc-council` adapte le skill `council` de tstack de Theo Browne ; leurs notices MIT sont conservées dans [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md). `check-visuel` reprend la méthode du skill `catch-up` du même tstack, sans en copier de fichier ; la même notice le précise. Les déclarations citées concernent les trois optimiseurs GPT et Opus (12 novembre 2026) et Fable (16 novembre 2026) ; `gemini-neon-prompt-optimizer` a été créé dans ce dépôt le 16 décembre 2026 ([dépendances](dependencies.md)).

Le nom du projet d’origine est retiré de ce dépôt : dans les fixtures historiques (31 octobre, v2, v6, v7 à v9.1.1), il est remplacé par « RC » et leurs manifestes sont réalignés. Ces fixtures ne sont donc plus les octets de la lignée privée ; les empreintes de manifestes citées dans les archives de qualification et les anciens SHA de commits de la provenance identifient cette lignée, absente de l’historique du dépôt public. Les fixtures incluses et leurs empreintes permettent de refaire les contrôles sans accès à cet historique.
