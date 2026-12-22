# Dérouler une vague

À lire avant d'ouvrir, de lancer, de livrer ou de clore une vague. Suffit pour un déroulé normal, avec le [contrat](program-contract.md) et la [boucle](operating-loop.md). Le [moteur](engine.md) ne s'ouvre que sur un refus que son `error` n'explique pas ou une opération incertaine. Syntaxe exacte : `rc_state.py write --help`.

## Une étape, une écriture

Regroupe dans la même commande tout ce qui se décide au même moment. Ne sépare que ce que la dernière colonne justifie.

| Étape | Écriture unique | Séparée de la suivante parce que |
|---|---|---|
| Créer | `init` avec projet, autorisation, `socles`, `batches`, `artifacts`, `envelope` dans la spécification | l'index doit pouvoir la référencer |
| Admettre | index : résultats `admitted`, `state_ref` | `program_ref` exige cette référence |
| Préparer | `write --transition preparing` + `program_ref` | les mandats restent à consommer |
| Consommer | `state.consumed`, revues documentaires, `prompt_artifact` | tout changement de ce contexte remet `launch_ready` à faux |
| Ouvrir le feu vert | `write --transition ready` + `state.launch_ready=true` | dernière vérification avant lancement |
| Lancer | `write --transition launched` + une intention `launch` `pending` par acteur du départ | l'intention précède l'appel |
| Reçu | `intent resolve` par acteur dès sa référence reçue | le retour viendra plus tard |
| Retour d'auteur | `write --record-event ID --kind return` + acteur requalifié, `artifacts`, `candidate`, intention du réviseur | l'intention précède l'appel |
| Retour de réviseur | même forme + acteur requalifié, `reviews`, `decisions`, intention suivante éventuelle | lecture du rapport |
| Clore | `write --transition completed` + dernières `decisions` | contrôles ci-dessous |
| Accepter | index : statuts, `last_milestone` | vague terminale exigée |

Si la référence n'arrive qu'avec le retour, le même `write` prend `--resolve-intent` et remplace le reçu ; sinon omets cette option. Quand des lots avancent en parallèle, la revue d'un lot revient souvent après le gel d'un autre : n'ajoute pas `--candidate-seq` au signal, que le moteur classerait `stale` au journal sans modifier la vague, et porte `candidate_seq` et `batch` dans l'entrée de `reviews`. Signal déjà classé `stale` : inscris la revue par un `write` sans signal.

Une note sans effet immédiat rejoint l'écriture suivante, sauf si une interruption la ferait perdre. Avec `--transition`, aucune op ne vise `state`, `state.phase` ou `state.waiting` ; une attente prend ensemble `--waiting-kind`, `--detail`, `--trigger` et `--resume` ; un `--next-action` non vide prime sur les ops.

| Depuis | Vers |
|---|---|
| `planning` | `preparing`, `stopped`, toute attente |
| `preparing` | `ready`, `stopped`, toute attente |
| `ready` | `preparing`, `launched`, `stopped`, toute attente |
| `launched`, `integrating` | entre elles, toute attente, `completed`, `completed_partial`, `failed`, `stopped`, `handed_off` |
| `waiting_*`, `blocked` | la phase active d'où l'attente est sortie (`preparing` pour `from: null`), une autre attente, `failed`, `stopped` |
| `handed_off` | `launched`, `integrating` (titulaire repris par `claim`, ou le même qui reprend sa vague) |

## Tours par lot

Dès l'`init`, `envelope` porte `max_candidate_rounds` et `rounds_per_batch: true`. Chaque candidat partiel et ses revues portent alors `batch` (identifiant du socle). Le candidat intégré n'en porte pas : son tour compte pour chaque lot. Une revue `done` sans `batch` compte aussi pour tous, et ne se corrige plus. Dérogation : [options](state-options.md#borne-facultative-des-tours-de-revue).

## Au cadrage

Lis dans `last_milestone` les vagues produit écoulées depuis la dernière revue globale et le dernier examen des frictions. Si cette vague est la troisième sans revue globale, la revue de son candidat final est globale et précède l'acceptation. Autres échéances : [boucle](operating-loop.md#1-choisir-la-suite).

Contrôles différés : liste dans `decisions` les contrôles que seul le contrôle général joue et dont la vague touche les fichiers ou le parcours. Transmets-les au brief de l'auteur qui assemble : il les rejoue, ciblés, sur le candidat à accepter. Un essai périmé se corrige dans la vague qui le périme. « Dû au contrôle final » ne vaut pas disposition ; faute de ressource, consigne lequel manque, pourquoi et avant quelle vague il sera joué.

## Clore

Avant `completed` :

1. empreinte brute de `rc_footprint.py` sur base..candidat, dans la remise ou à défaut lancée par toi ;
2. revue exigée faite avec le [brief](review-brief.md) transmis intact, et tout candidat évalué inscrit dans `reviews`, intermédiaires compris ;
3. contrôles différés touchés rejoués ou consignés ;
4. durées de la boucle rapide et du contrôle d'acceptation notées.

Si plusieurs champions ont travaillé ou si c'est la troisième vague produit depuis le dernier examen, examine frictions, latence et ratios ([jardinage](garden.md#cycles)). Dans l'écriture de l'index, `last_milestone` porte les deux compteurs à jour, par exemple « revue globale 2/3, jardinage 0/3 ».
