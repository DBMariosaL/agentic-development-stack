# Options d'écriture de `rc_state.py` — annexe du moteur

À lire avant de retirer un élément de liste, de borner les tours de revue d'une vague, de traiter un `size_warnings` ou de grouper des ops et un changement de phase. Exemples : `rc_state.py write --help`. Renvoi depuis le [moteur](engine.md#écritures).

## Retrait ciblé : `op: "remove"`

`write --ops '[{"op":"remove","path":"decisions_pending","match":{"id":"D2"}}]'` retire d'une liste le seul élément qui porte chaque clé de `match` avec exactement cette valeur JSON (`true` n'est pas `1`, une clé absente n'est pas `null`). L'ordre des autres éléments est conservé. Zéro ou plusieurs correspondances : refus. L'op ne prend aucune clé `value`.

## Borne facultative des tours de revue

- `envelope.max_candidate_rounds`, facultatif, entier `>= 1` : nombre de candidats (`candidate_seq`) portant au moins une revue `done`. Une fois posé il est immuable (ni modifié, ni mis à `null`, ni retiré) et ces revues ne se retirent plus. À la borne, le gel d'un nouveau candidat est refusé ; elle n'approuve rien. Sans cette clé, `envelope` reste libre.
- `envelope.overrides`, en ajout seul : chaque entrée `{authority, reason, new_limit}` relève la limite en vigueur (`new_limit` strictement supérieur), dans une écriture distincte qui précède le gel. La **première** dérogation se crée avec `set` sur `envelope.overrides` (valeur : liste d'une entrée), pas avec `append`, qui échoue sur une clé absente ; les suivantes s'ajoutent par `append`. Une entrée inscrite ne se modifie plus.
- La même écriture ajoute à `decisions` la ligne JSON canonique exacte de la dérogation, compacte, clés dans cet ordre : `envelope-override:{"limit":<new_limit>,"authority":"...","reason":"..."}`.

## Avertissements de taille : `size_warnings`

`check` et `resume` rendent `size_warnings` sans jamais refuser, quand une taille en octets UTF-8 du JSON compact dépasse strictement son seuil : `8192` pour l'`envelope` d'une vague non terminale, `16384` pour un résultat de l'index, `262144` pour toute la liste `outcomes`. Chaque avertissement donne `kind`, `target`, `compact_bytes`, `threshold_bytes` et `advice` : déplace rapports, journaux et historiques vers des fichiers référencés.

## Ops et changement de phase en une révision : `write --transition`

Sur un `wave.json` seulement, `write FICHIER --actor A --expect-revision N --transition PHASE [--ops …]` applique les ops puis le changement de phase, selon les règles de `transition`, dans une seule révision. Deux groupements usuels : rattachement et configuration puis `planning` → `preparing` ; `state.launch_ready=true` puis `preparing` → `ready`. `state`, `state.phase` et `state.waiting` restent réservés à `--transition` : une op sur ces chemins est refusée. Une attente prend ensemble `--waiting-kind`, `--detail`, `--trigger` et `--resume` ; `--next-action` prime sur les ops ; `--ops` peut manquer. Un changement du contexte de lancement dans la même écriture remet toujours `state.launch_ready` à faux.
