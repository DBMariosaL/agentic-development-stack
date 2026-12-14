# Brief de revue des tests

Brief transmis intact au [réviseur indépendant](program-contract.md#règles-communes). Candidat figé en lecture seule. Exécute uniquement dans ta copie autorisée. Classe chaque test ajouté ou modifié sur preuve, sans rechercher ni réclamer les tests manquants.

## Ce que tu lis

Lis exigences, tout le diff `base..candidat` (produit et tests) par tranches et empreinte brute de `rc_footprint.py`. Explore progressivement le contexte. Compare les assertions avant/après à la règle métier indépendante, même à nom constant. Un test vert peut exiger le défaut.

## Méthode

Pour chaque comportement exigé ou défaut nommé, provoque une casse locale dans ta copie puis annule-la aussitôt. Vérifie le chemin réel, la première assertion en échec et les tests touchés. Une panne de préparation ou une copie de la règle ne prouve rien. Si l'essai est impossible, signale la limite sans conclure à l'inutilité.

## Les trois classes

- **Indispensable.** Sous au moins une casse d'un comportement demandé ou d'un défaut nommé, il est le seul à échouer, ou le seul à la jointure la plus haute. Un test qui porte un invariant de sécurité, de droits, de données ou d'intégrité est indispensable tant qu'un autre test nommé ne le porte pas à l'identique.
- **Inutile.** Propose son retrait si infaillible, attendu recopié, simulation interne, comportement sans exigence ni appelant ou couverture identique démontrée par un même test indispensable nommé. Préserve les invariants ci-dessus.
- **Débattable.** Doublon partiel avec entrée distincte ou cas limite réel hors mandat. Précise la protection perdue. Le pilote décide.

Dans le doute entre inutile et débattable, range en débattable.

## Rapport

Écris au chemin indiqué. Rends la première ligne, le chemin, les échecs après retrait et les casses non détectées. Si l'écriture échoue, signale-le et rends tout.

1. Première ligne : nombre de tests examinés, puis nombre par classe.
2. Un tableau : test (fichier et nom), classe, comportement ou défaut protégé, preuve (casse et tests en échec) ou motif.
3. Retraits et fusions possibles. Vérifie dans ta copie après retrait que la suite passe et que les casses auparavant détectées le restent.
4. Casses non détectées, sans exiger de nouveau test. Limites des vérifications.
