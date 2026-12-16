# Contrat d'état — programme et vagues

Contrat commun aux quatre skills RC. [Conduite](operating-loop.md). La lecture ne lance rien.

## Outil

Modifie l'état uniquement via [rc_state.py](../scripts/rc_state.py) (`--help`, exemples). Il contrôle titulaire, révision, verrous et déclarations, sans certifier autorité, revue ni exécution. `init` crée index ou vague détachée à révision 0 avec titulaire. Types : `init --template program|wave`. Passe à `--expect-revision` la révision ayant fondé ta décision, jamais une relecture automatique. `ready` indique travail prêt et conflits déclarés entre ressources, même entre vagues admises. `resume` guide la reprise. Au premier refus, arrête la séquence, corrige la cause sans contournement. Vérifie les prérequis avant lancement. Détails et refus inexpliqués : [moteur](engine.md). [rc_footprint.py](../scripts/rc_footprint.py) mesure sans décider.

## Fichiers et propriétaires

| Fichier | Contenu canonique | Écrivain |
|---|---|---|
| `program.json` (`rc-program/1`) | résultats et dépendances, statut, décisions en attente, dernier jalon, vagues | titulaire du programme |
| `wave.json` (`schema_version: 2`) | lots, artefacts, revues, acteurs, intentions, candidat | titulaire de la vague, normalement le pilote |
| `journal.jsonl` | événements reçus et décisions, en ajout seul | `rc_state.py` |

Ces fichiers seuls font foi ; un résumé ou tableau de suivi cite sa source et ne sert pas à décider. Décisions produit et backlog restent dans leur source projet. Sauf attribution, les enfants n'écrivent pas ces fichiers : ils remettent des deltas. `owner` vaut `{role, ref}` avec une référence retournée ou convenue, ou `null` ; reprise de propriété seulement sur transfert consigné ou arrêt constaté (`claim --takeover --evidence`).

Le dossier de vague (`wave.json`, mandats sous `socles/`, raccord commun, `supervisor.txt` pour un superviseur séparé, preuves sous `evidence/`) vit à un emplacement durable hors du dépôt produit ou dans un chemin qu'il ignore. Une preuve citée a une référence résoluble : chemin et empreinte, jamais l'empreinte seule. Le dépôt produit garde au plus une note courte par vague ; inventaires, patchs, bilans et reçus restent dehors ou regénérables.

## `program.json`

`skills_consumed` vient de `rc_state.py fingerprint NOM ...` (fichiers, lecture non attestée). `closure` cite source et reste ou cause et reprise. Accord modifié : garde l'original, indique dans `mandate` le chemin de la version sourcée dans le dossier du programme et son SHA-256. Répercute ses limites dans `authorization` et les briefs concernés.

**Prêt** : résultat `pending`, dépendances `accepted`, `waiting_on` nul, aucune décision qui le suspend. Une consommation partielle passe par un résultat distinct. Un résultat s'accepte à la clôture de sa vague, ou hors vague avec une `closure` sourcée : un résultat à accepter avant d'autres (contrat consommé, premier de lots sérialisés) a sa propre vague. Un découpage erroné se corrige sans supprimer : le résultat superflu se clôt `abandoned` avec sa source, les nouveaux s'ajoutent.

## `wave.json` version 2

Valeur inconnue : `null` avec réserve, jamais un identifiant plausible.

- `mode` : `prepare` (documents et revues documentaires autorisés ; ni champion, ni superviseur, ni intégrateur, ni effet produit) ou `prepare-and-launch` ; activer un skill n'autorise rien.
- `batches` nomme les lots admis.
- `reviews` : `not_required` se motive ; `candidate_seq` est absent ou `null` pour une revue documentaire, hors candidat. Une revue disposée (`done`, `not_required`) porte `disposition` (motif) et `reference` (source).
- `decisions` : textes courts : découpage, inconnus, chemins suspendus, ce qui continue, règles locales (boucle, section 5) et, quand le pilote supervise, dispositif d'intégration, approbations exigées et leurs octets, chemin des preuves, ressources réservées.
- `candidate` est figé ; `envelope` porte la borne de revue et sa `reason` : atteinte, elle n'approuve rien.

Seul le titulaire met `launch_ready=true` : demande consignée, `project` complet, aucun bloqueur, mandats des lots admis consommés (et `supervisor` s'il existe), revues disposées sur les mêmes empreintes. Avant le lancement, tout changement de ces éléments ou des bloqueurs le remet à faux.

Phases terminales. `completed` et `completed_partial` exigent le manifeste local du candidat revu (artefact, SHA, `candidate_seq`), revues disposées, aucune intention en attente ni acteur vivant ou inconnu. L'acceptation revérifie le manifeste. Inscris dans `decisions` la portée non qualifiée pour `completed_partial`, la cause et la reprise pour `failed`. Un arrêt donne `stopped`.

## Rapport de revue

`reviews.reference` pointe au rapport résumé par `disposition`. Par problème : ID stable, scénario et invariant, historique par `candidate.seq` (persistant, variante, corrigé ou régression liée), impact, gravité motivée selon profil, origine (`introduit`, `préexistant` si exposé ou aggravé, `inconnu`), effet (`bloquant` sur portée nommée ou `non bloquant`), preuve et issue :

- `corrigé` : preuve sur le nouveau candidat ;
- `faux positif` ou `intentionnel` : réfutation, ou contrat et décision cités, sans toucher le code sain ; intentionnel ne veut pas dire sûr ;
- `doublon` : relié au constat canonique, sans second correctif ;
- `reporté` : responsable, portée, suivi, autorité si le risque l'exige ;
- `ouvert`.

Un bloquant ouvert interdit d'accepter sa portée, quels que soient votes ou tours. Réouverture sur preuve nouvelle seulement. Aucune retouche hors portée pour un non bloquant.

## Règles communes

- **Faits.** Sépare observé, historique, hypothèse et inconnu. Un ancien acteur ou un numéro de socle n'est pas une activité courante. Un écrit hérité (document, commentaire, résumé, remise) est un contexte, pas une preuve : en cas d'écart, code, contrôles et état observé priment, et l'écrit se corrige ou se supprime, même s'il interdit sa propre modification : l'accord est celui du mandat.
- **Modèles.** Respecte le mandat. Vérifie catalogue, paramètres et reçu. Modèle exécuté inconnu, accepte avec réserve fournisseur et modèle configurés reçus, effort non attesté. Modèle absent, suspends sauf substitution autorisée. À choix libre, préfère une autre famille pour la revue. Sinon sépare les acteurs et signale toute famille commune (Opus et Fable compris). Fais trancher les incompatibilités avant revue.
- **Contre-revue documentaire.** Un mandat de champion ou de superviseur séparé est contre-relu par un nouvel acteur seulement s'il ouvre un nouveau domaine, définit ou change une interface partagée, ou touche un chemin sensible ([risque](operating-loop.md#3-livrer-juste)) ; un écrit fondant sur une cause une décision du propriétaire l'est aussi. Sinon sa revue s'inscrit `not_required` avec ce motif. Une revue interdite ou indisponible est `not_executed`, ne vaut pas accord et reste prérequise au lancement concerné. Un changement de statut n'ouvre ni rédaction ni revue.

## Filtres

Les instructions de mission et de projet priment. À défaut, classe séparément chaque livrable d'une même réponse et choisis son filtre par son seul destinataire direct ; ta filiation ne décide que de la remise à ton parent :

- prompt ou mandat pour une IA : optimiseur du modèle cible réellement visé, [gpt-prompt-optimizer](../../gpt-prompt-optimizer/SKILL.md) pour GPT, [claude-opus-prompt-optimizer](../../claude-opus-prompt-optimizer/SKILL.md) pour Opus, [claude-fable-prompt-optimizer](../../claude-fable-prompt-optimizer/SKILL.md) pour Fable, [gemini-neon-prompt-optimizer](../../gemini-neon-prompt-optimizer/SKILL.md) pour Gemini 4 Neon ;
- remise d'un enfant à son parent direct : optimiseur du modèle de ce parent, jamais [Unslop](../../unslop/SKILL.md) ; parent inconnu : le chercher dans le brief ou les métadonnées de délégation, sinon le demander ;
- livrable pour un humain : Unslop, invoqué explicitement.

Une seule passe par livrable, consignée, sans récursion ; le filtre ne remplace pas l'action demandée. Un skill requis indisponible est déclaré, ni simulé ni remplacé en silence.
