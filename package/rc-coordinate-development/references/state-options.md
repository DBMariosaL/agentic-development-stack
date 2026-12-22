# Options d'écriture de `rc_state.py` — annexe du moteur

À lire avant de retirer un élément de liste, de borner les tours de revue d'une vague ou de traiter un `size_warnings`. Exemples : `rc_state.py write --help`. Renvoi depuis le [moteur](engine.md#écritures).

## Retrait ciblé : `op: "remove"`

`write --ops '[{"op":"remove","path":"decisions_pending","match":{"id":"D2"}}]'` retire d'une liste le seul élément qui porte chaque clé de `match` avec exactement cette valeur JSON (`true` n'est pas `1`, une clé absente n'est pas `null`). L'ordre des autres éléments est conservé. Zéro ou plusieurs correspondances : refus. L'op ne prend aucune clé `value`.

## Borne facultative des tours de revue

- `envelope.max_candidate_rounds`, facultatif, entier `>= 1` : nombre de candidats (`candidate_seq`) portant au moins une revue `done`, sur toute la vague. Une fois posé il est immuable (ni modifié, ni mis à `null`, ni retiré) et, dès l'activation, au moins une revue `done` doit subsister par `candidate_seq` évalué (un doublon peut être retiré tant qu'une autre revue `done` reste sur la même séquence). À la borne, le gel d'un nouveau candidat est refusé ; elle n'approuve rien. Sans cette clé, `envelope` reste libre.
- `envelope.rounds_per_batch: true`, facultatif : compte ces tours par lot, nommé dans `candidate.batch` et `reviews[].batch` (identifiant d'un socle). Un tour sans `batch` compte pour tous les lots ; un candidat sans `batch` ne compte que les tours sans `batch`. Un `candidate_seq` n'appartient qu'à un lot : une revue contraire au candidat courant, au précédent ou à une revue inscrite est refusée ; pour un candidat plus ancien sans revue, l'outil croit la déclaration. Une fois un tour attribué à un lot, l'option ne se retire plus. La limite et ses dérogations valent pour chaque lot. Sans l'option, `batch` n'a aucun sens pour l'outil.
- `envelope.overrides`, en ajout seul : chaque entrée `{authority, reason, new_limit}` relève la limite en vigueur (`new_limit` strictement supérieur), dans une écriture distincte qui précède le gel. La **première** dérogation se crée avec `set` sur `envelope.overrides` (valeur : liste d'une entrée), pas avec `append`, qui échoue sur une clé absente ; les suivantes s'ajoutent par `append`. Une entrée inscrite ne se modifie plus.
- La même écriture ajoute à `decisions` la ligne JSON canonique exacte de la dérogation, compacte, clés dans cet ordre : `envelope-override:{"limit":<new_limit>,"authority":"...","reason":"..."}`.

## Avertissements de taille : `size_warnings`

`check` et `resume` rendent `size_warnings` sans jamais refuser, quand une taille en octets UTF-8 du JSON compact dépasse strictement son seuil : `8192` pour l'`envelope` d'une vague non terminale, `16384` pour un résultat de l'index, `262144` pour toute la liste `outcomes`. Chaque avertissement donne `kind`, `target`, `compact_bytes`, `threshold_bytes` et `advice` : déplace rapports, journaux et historiques vers des fichiers référencés.
