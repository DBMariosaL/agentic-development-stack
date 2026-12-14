# Jardinage

À lire pour admettre ou conduire un cycle de jardinage, accepter un candidat qui retire, fusionne ou renomme des tests, juger un document ou un commentaire ajouté, ou corriger un artefact mauvais. Chaque seuil ci-dessous est un signal d'examen réglable au mandat, jamais une condition d'acceptation. Acceptation et preuve suivent la [boucle](operating-loop.md#3-livrer-juste).

## Cycles

Un cycle est un résultat ordinaire de `program.json` : `outcome` nomme sa nature et la friction qu'il retire ; `resources` réserve son domaine exclusif. Trois natures :

- **simplifier** : code mort, chemin legacy, doublons, fichier géant découpé, nom de vague remplacé par un nom de domaine ;
- **harmoniser** : patterns concurrents entre champions (erreurs, nommage, logs, configuration, helpers dupliqués), exemples et docs obsolètes ou trompeurs retirés, car un agent copie ce qu'il voit ;
- **optimiser** : seulement sur une métrique annoncée, mesurée avant et après sur la même base.

Un seul auteur, champion au domaine exclusif pendant la passe, conduit le cycle ; pas d'essaim d'analystes. Livrable : un diff accepté, comportement observable inchangé, contrôle d'acceptation vert. Le comportement observable est celui qu'appellent le produit, ses interfaces publiques et ses contrats ; une fonction sans appelant hors de ses propres tests est du code mort, retirée avec ces tests ; une mesure seule n'est pas un résultat. Suis séparément les lignes nettes du produit et des tests, sans compenser l'une par l'autre ; un solde négatif ou nul est attendu pour simplifier ou harmoniser, mais reste descriptif : juge les chemins supprimés, la duplication retirée, le coût de maintenance. Renomme par domaine les fichiers neufs et ceux que la passe touche ; un renommage massif exige un besoin de navigation établi.

Deux cycles consécutifs sans changement accepté rendent leur budget au produit ; le suivant attend un signal nouveau. Un cycle n'avance pas de scénario utilisateur : il nomme la friction retirée, et son jalon la cite.

## Valeur des tests

Avant chaque série, confronte les assertions existantes à la règle métier, même à nom constant. Identifie le défaut distinct, le chemin réel et la première assertion qui doit échouer. Réutilise le test ou regroupe les variantes en table.

- Retire ou fusionne si l'obligation disparaît explicitement ou si un test nommé la couvre encore. Par obligation conservée, fais échouer ce test par une contre-épreuve ciblée (mutation locale aussitôt annulée, par exemple).
- Justifie chaque identité disparue dans le commit et la remise. Remplace les minimums de tests par un contrôle refusant collecte vide ou disparition injustifiée. Garde l'historique dans Git.
- Attendu indépendant du code testé. Retire les tests infaillibles. Simule uniquement les frontières externes. Teste à la jointure la plus haute portant le comportement. Remplace les tests des anciens morceaux d'un module regroupé avec la même contre-épreuve.
- N'affaiblis jamais une assertion d'invariant de sécurité, de droits, de données ou d'intégrité du dispositif, et ne cache aucun skip.
- Livre avec le correctif et sa doc une régression courte dans le harnais commun, existante ou adaptée. Ajoute seulement les cas discriminants manquants.
- Si les lignes ajoutées aux tests dépassent trois fois les lignes ajoutées au produit plus cent (`tests_outweigh_product`), confie le [classement](test-review-brief.md) à un [réviseur indépendant](program-contract.md#règles-communes). Retire les inutiles et motive ta décision pour chaque débattable. Le volume seul ne condamne aucun test. Si les coupes de l'auteur éteignent le signal, cette revue devient facultative. Étends le harnais commun plutôt qu'un harnais privé.
- Nomme fichiers, modules et tests par domaine et comportement, jamais par vague, lot ou constat ; un identifiant de constat va dans le commit.
- Inventaires de tests, patchs et bilans restent hors dépôt ou regénérables ([contrat](program-contract.md#fichiers-et-propriétaires)).

## Écrits

Code, contrôles et état observé font foi ; un écrit qui les redit est un cache qui périme, et un agent le suit comme une règle. Supprime le document qui recopie l'environnement ; rattache à un SHA celui qui décrit le code ; génère depuis le code ce qui peut l'être. Un commentaire survit seulement pour un pourquoi non évident imposé par une contrainte externe ; une contrainte écrite (« ne pas retirer ») s'encode en type, test ou contrôle, puis le commentaire part. Une longue justification d'un contournement désigne la cause à corriger, pas un texte à polir.

## Désherber à la source

Un artefact mauvais (test inutile, pattern concurrent, doc fausse, état parallèle) se corrige, et ce qui l'a induit aussi : mandat, `AGENTS.md`, exemple, doc ou outil. Demande à son auteur : « qu'est-ce qui t'a conduit à ajouter ceci ? ». Corrige d'abord la structure ou le code, y compris pour ce que tu écris toi-même en conduite, puis ajoute un contrôle automatique rapide et ciblé dont la sortie tombe là où l'agent lit et dit comment corriger, et seulement ensuite une instruction courte, réservée au jugement. Un contrôle ajouté s'accepte après l'avoir vu passer, échouer sur le défaut visé, puis repasser. Une règle de l'`AGENTS.md` sans commande qui l'applique est un signal de cycle ; celle qu'un contrôle porte déjà sort du texte. Une instruction modifiée (mandat type, `AGENTS.md`, skill) se revoit comme du code.

Un incident confirmé (défaut échappé, faux positif récurrent, revue nuisible) devient un cas discriminant : cas défectueux qui échoue sur l'ancien candidat, cas corrigé, cas propre pour le bruit, ou preuve de remplacement explicite si le cas n'est pas automatisable ; nomme la cause ou l'inconnu et la couche qui aurait dû l'arrêter. Ce protocole ne prouve aucun gain de conduite et n'ouvre aucune campagne récurrente.

Les frictions des remises nourrissent ce désherbage : corrige tout de suite ce qui est petit, couvert et vérifié ; inscris le reste comme signal de cycle.
