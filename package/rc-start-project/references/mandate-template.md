# Gabarit du mandat et du message de lancement

Lu par `rc-start-project` après la confirmation du commanditaire. Remplace les champs entre accolades par les décisions de l'entretien et supprime les clauses sans objet. Une réponse convenue qui n'entre dans aucun champ se garde sous « Autres décisions » : rien de ce que le commanditaire a tranché ne se perd. N'y laisse aucune réponse conseillée qu'il n'a pas acceptée.

Trois clauses ne sont jamais « sans objet » : l'arrêt des lancements quand le registre ne reflète plus le travail en cours, la demande nouvelle inscrite avant d'être traitée, et la cadence de la revue globale. Elles viennent d'un programme où le pilote a décroché du registre sans le dire. Elles restent dans le mandat, et ne changent que si le commanditaire en a décidé autrement à une question posée pour elles.

## Mandat

À écrire dans le dossier du registre, par exemple sous le nom `mandate.md`.

```md
# Mandat du programme {projet}

Confirmé par {commanditaire} le {date}, à l'issue de l'entretien de démarrage.

## Résultats visés

{Liste par priorité ; pour chacun : identifiant, résultat observable, dépendances.}

Hors périmètre : {liste}.

Scénario d'usage qui peut faire refuser une livraison : {parcours précis}. Il se rejoue sur le produit assemblé {à chaque revue globale, ou avant chaque acceptation de vague si le commanditaire l'a choisi}.

Critère de fin : {ce qui doit être vrai pour que le pilote s'arrête}.

## Modèles

- Pilote : {modèle et effort convenus}.
- Champions : {modèle, ou modèle par nature de lot}.
- Réviseurs : {modèle et effort convenus}, en lecture seule, distincts des auteurs. {Réserve si auteur et réviseur sont de la même famille, ou règle de diversité convenue.} Contre-revue de ce mandat : {convenue ou non, résultat réel, modèle constaté ou inconnu, réserve éventuelle et effet sur le transfert}.
- Préparateurs et optimiseurs : {modèle}.

Modèle indisponible : {le dire et attendre, ou substitution autorisée vers ...}.

## Autonomie

Sans demander : {liste}.

Avec accord : {liste}.

Questions : {groupées, avec recommandation}. Si le registre ne reflète plus le travail en cours, le pilote arrête les lancements, le dit et propose le rattrapage.

Demande nouvelle en cours de vague : {inscrite comme résultat du programme avant d'être traitée}.

Chemins sensibles, revue indépendante quel que soit le lot : {liste, ou « aucun »}.

## Limites

- Au plus {n} agents en même temps, {champions et réviseurs ensemble, pilote non compris} ; second niveau : {non, ou oui et compté dans ce plafond}.
- Ressources exclusives : {éditeur, build, appareil, port, base de données}.
- Quota et dépense : {plafond, conduite à l'épuisement}.
- Reprise périodique : {autorisée à telle cadence ou non}.
- Premier fil du pilote : {le commanditaire autorise l'agent d'entretien à l'ouvrir ou l'ouvre lui-même}.
- Fils de relais : {ouverture par le pilote sortant dans le projet du dépôt produit ou manuelle}.

## Conduite

- Supervision : {le pilote, ou superviseur séparé imposé par ...}.
- Revue globale : {cadence}, en jouant le scénario d'usage.
- Fil pilote neuf : {cadence}. Le message de relais dit la suite prévue, ce qui est dû avant elle (revue globale, jardinage) et ce que le pilote sortant a appris et que le registre ne porte pas.
- Dossier du registre : {chemin}. Dépôt produit : {chemin}.
- Garde de lancement : {client et projet, utilité ou motif de non-application, limites pertinentes}.
- Installation du garde : {autorisée, refusée, déjà en place ou décision ouverte}. {Approbation Codex nécessaire le cas échéant.}
- Preuve avant délégation : {exigée ou non, en attente de décision ou sans objet}. {Lancements concernés, responsable du contrôle et condition de reprise.} Essai isolé : {périmètre et coût autorisés, accord à obtenir par le pilote, refusé ou sans objet}.
- Compte rendu : {langue, forme, moment}.

## Décisions restées ouvertes

{Pour chacune : la question, la recommandation, ce qu'elle suspend ; ou « aucune ».}

## Projet

Glossaire : {chemin ; ou, sans accord d'écriture dans le dépôt produit, les termes fixés et leur définition}. Fiches de décision : {chemin ; ou les décisions fixées et leur raison ; ou « aucune »}.

## Autres décisions

{Réponses convenues qui n'entrent dans aucune rubrique ; ou supprimer.}
```

## Message de lancement

Remplis le message après contrôle de l'index. Remplace le paramètre N par la révision de remise, REF par la référence du titulaire de l'entretien et les chemins par les valeurs réelles, en citant les arguments qui contiennent des espaces. Le pilote remplace TA_REFERENCE par la référence de son propre fil.

```md
Tu pilotes le développement de {projet} avec le skill `rc-coordinate-development`. Charge-le maintenant, puis lis l'annexe de l'hôte qu'il référence.

Lis en entier le mandat {chemin, SHA-256 final}. L'index {chemin de program.json} a été remis à la révision N par le titulaire `onboarding` de référence REF. Vérifie le chemin et l'empreinte du mandat dans l'index et sur disque.

Lance `rc_state.py resume "{chemin de l'index}"`. Avant de prendre le registre, vérifie que la révision vaut encore N, que le titulaire est toujours `onboarding` de référence REF, que le dernier jalon commence par « onboarding terminé : transfert au pilote » et renvoie au mandat validé. En cas d'écart, d'erreur ou d'opération incertaine, rapproche l'état avec le titulaire sans prendre sa place ni lancer d'agent.

Si tout concorde, lance `rc_state.py claim "{chemin de l'index}" --actor TA_REFERENCE --role pilot --expect-revision N --takeover --evidence "transfert consigné par REF dans last_milestone"`. Garde la révision de remise même si une autre apparaît entre-temps. Sur refus, réconcilie sans réessai automatique. Après succès, relance `resume` et traite les actions indiquées.

Le registre est la seule source de vérité sur ce qui est lancé, livré et accepté : le chantier se reprend souvent depuis un fil neuf, et un état tenu dans la conversation est perdu à ce moment-là. Dans une vague, inscris chaque intention de lancement avant l'appel et chaque retour avant de l'interpréter. Pour un relais sans vague ouverte, suis la procédure de relais du pilote dans l'index.

Garde de lancement : {client, projet, registre visé, configuration constatée, approbation obtenue ou restant à obtenir, preuve disponible ou manquante, décision et périmètre}. Vérifie l'état réel dans ce fil. Si la preuve est exigée, suspends les délégations concernées jusqu'à vérification. Pour tout choix ouvert, respecte les suspensions indiquées au mandat. Pour l'essai isolé, suis l'annexe de l'hôte et respecte {accord précis ou accord à obtenir avant l'essai, refus ou sans objet}. Poursuis le travail indépendant autorisé.

Donne d'abord au commanditaire, d'après la sortie de `resume` et non de mémoire, les résultats prêts et ce que tu comptes lancer.
```
