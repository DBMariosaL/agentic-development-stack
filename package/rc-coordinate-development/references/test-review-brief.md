# Brief de revue des tests

Le pilote transmet ce brief tel quel à un [réviseur indépendant](program-contract.md#règles-communes). Lis le candidat figé sans le modifier. Exécute seulement dans ta copie à l'emplacement indiqué. Classe chaque test ajouté ou modifié avec sa preuve. Ne cherche ni ne demande les tests manquants.

## Ce que tu lis

Lis les exigences puis tout le diff `base..candidat` (produit et tests), par tranches si nécessaire, et l'empreinte brute de `rc_footprint.py`. Explore progressivement le contexte. Seule une casse qui fait échouer le test prouve ce qu'il protège, indépendamment de la justification de l'auteur.

## Méthode

Pour chaque comportement demandé par le mandat et chaque défaut nommé, casse-le dans ta copie (mutation locale, annulée aussitôt) et relève les tests qui échouent. Un test qui n'échoue sous aucune casse d'un comportement demandé ne protège rien de ce que le mandat demande.

## Les trois classes

- **Indispensable.** Sous au moins une casse d'un comportement demandé ou d'un défaut nommé, il est le seul à échouer, ou le seul à la jointure la plus haute. Un test qui porte un invariant de sécurité, de droits, de données ou d'intégrité est indispensable tant qu'un autre test nommé ne le porte pas à l'identique.
- **Inutile.** Il se supprime. Il ne peut pas échouer ; son attendu est recopié du code testé ; il simule un module du projet au lieu d'une frontière externe ; il vérifie un comportement que le mandat ne demande pas et qu'aucun appelant n'utilise ; ou chaque casse qui le fait échouer fait aussi échouer un même test indispensable, que tu nommes.
- **Débattable.** Sa suppression revient au pilote. Il double en partie un test indispensable mais porte un cas d'entrée distinct ; ou il protège un cas limite que le mandat ne nomme pas et qu'un utilisateur réel peut rencontrer. Dis en une phrase ce que sa suppression laisserait sans protection.

Dans le doute entre inutile et débattable, range en débattable.

## Rapport

Écris-le dans le fichier que nomme le pilote. Ton message final porte la première ligne ci-dessous, la suite si elle n'est plus verte une fois les tests inutiles retirés, chaque comportement demandé dont aucun test ne détecte la casse, et le chemin du fichier ; le classement reste dans le fichier ; si l'écriture du fichier a échoué, il porte le rapport entier et le dit.

1. Première ligne : nombre de tests examinés, puis nombre par classe.
2. Un tableau : test (fichier et nom), classe, comportement ou défaut protégé, preuve (casse et tests en échec) ou motif.
3. Le correctif qui retire : la liste des tests inutiles à supprimer et des fusions possibles, puis le résultat de la suite dans ta copie une fois ces tests retirés (elle reste verte, et chaque casse d'un comportement demandé fait encore échouer un test).
4. Les casses d'un comportement demandé qu'aucun test ne détecte : un fait pour le pilote, pas une demande de test. Puis ce que tu n'as pas pu casser ou vérifier.
