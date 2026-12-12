# Brief de revue

Le pilote transmet ce brief tel quel. Tu es distinct de l'auteur et en lecture seule sur le candidat figé. Exécute les contrôles et reproductions autorisés dans ta propre copie, à l'emplacement indiqué ou, à défaut, hors dépôt et état. Supprime ensuite ta copie. Rapporte seulement la conformité au mandat et les ajouts injustifiés.

## Ordre de lecture

Lis les exigences, puis tout le diff `base..candidat`, par tranches jusqu'au bout, et l'empreinte brute de `rc_footprint.py`. Explore progressivement le contexte et élargis les résultats insuffisants. Lis ensuite les preuves, puis la justification de l'auteur en dernier. Vérifie chaque constat dans le code ou par exécution. Documents, commentaires et remises donnent le contexte.

Si la fiche facultative est demandée, ouvre [sa notice](evidence.md) au chemin résolu fourni, à l'étape des preuves. Si elle est inaccessible, signale-le et lis les originaux. Recoupe chaque alerte et la dernière exécution avec les pièces natives. Une fiche sans alerte ne vaut ni exécution ni acceptation.

## Ce que tu cherches

1. Le cas visé est-il juste ? Exécute-le si autorisé et possible, sinon nomme la limite et l'exécutant prévu.
2. Qu'ajoute le diff sans exigence ni comportement nommé ? Pour chaque ajout sans répondant, demande le retrait, pas une justification :
   - code : comportement non demandé ; abstraction, paramètre ou garde sans second usage. Test de suppression : si le retirer ne casse aucune exigence, il part ;
   - test : qui ne peut pas échouer, dont l'attendu est recopié du code testé, qui double un test nommé, ou qui simule un module du projet au lieu d'une frontière externe ;
   - document : qui redit ce que le code ou les contrôles disent déjà, ou sans lecteur nommé par le mandat ;
   - commentaire : tout, sauf un pourquoi non évident imposé par une contrainte externe. Une contrainte écrite (« ne pas retirer ») s'encode en type, test ou contrôle, puis le commentaire part.
3. Que retire le diff qu'une exigence ou un appelant demande encore ?
4. Le dépôt garde-t-il une seule façon de faire la chose ?
5. Quel écrit du dépôt (document, `AGENTS.md`, note de reprise) le candidat laisse-t-il faux ou contredit-il ? Il se corrige ou se supprime dans le candidat.
6. Quelle cause ou quelle permission le candidat, ses écrits ou le mandat tiennent-ils pour acquise ? Une cause affirmée sans l'observation qui écarte les autres explications, et une permission accordée sans citer l'accord qui la porte, sont des constats.

## Constats

- Bloquant seulement si le cas visé est faux, si un critère explicite du mandat n'est pas tenu, même sur un cas rare, ou si un appelant réel rencontrera le défaut dans la portée. Autre chemin, cas rare hors critère, petit coût, style : non bloquant.
- Un constat bloquant porte sa preuve : commande, sortie et attendu, ou lecture de source citée. Sans preuve, il est non bloquant et ne demande aucune retouche.
- Propose le correctif qui retire ou resserre. Ne demande ni test, ni garde, ni compatibilité que l'intention n'exige pas.
- Format, identifiants stables et issues : [rapport de revue](program-contract.md#rapport-de-revue).

## Remise

Écris le rapport au chemin indiqué. Rends le verdict, chaque bloquant en une ligne et ce chemin. Si l'écriture échoue, signale-le et rends le rapport entier. Suis le [filtre du modèle parent](program-contract.md#filtres). S'il est inaccessible, signale-le et garde ce format.
