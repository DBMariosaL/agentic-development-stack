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
- Réviseurs : {modèle et effort convenus}, en lecture seule, distincts des auteurs. {Réserve si auteur et réviseur sont de la même famille, ou règle de diversité convenue.} Contre-revue de ce mandat : {faite par ce modèle, ou non exécutée}.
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
- Reprise périodique : {autorisée à {durée} ou non}. Fils de premier niveau : {le pilote ouvre le fil de son successeur au relais, dans le projet du dépôt produit, et aucun autre ; ou le commanditaire les ouvre}.

## Conduite

- Supervision : {le pilote, ou superviseur séparé imposé par ...}.
- Revue globale : {cadence}, en jouant le scénario d'usage.
- Fil pilote neuf : {cadence}. Le message de relais dit la suite prévue, ce qui est dû avant elle (revue globale, jardinage) et ce que le pilote sortant a appris et que le registre ne porte pas.
- Dossier du registre : {chemin}. Dépôt produit : {chemin}.
- Garde de lancement : {client, installation autorisée ou non, vérification exigée ou non, approbation Codex éventuelle}.
- Compte rendu : {langue, forme, moment}.

## Décisions restées ouvertes

{Pour chacune : la question, la recommandation, ce qu'elle suspend ; ou « aucune ».}

## Projet

Glossaire : {chemin ; ou, sans accord d'écriture dans le dépôt produit, les termes fixés et leur définition}. Fiches de décision : {chemin ; ou les décisions fixées et leur raison ; ou « aucune »}.

## Autres décisions

{Réponses convenues qui n'entrent dans aucune rubrique ; ou supprimer.}
```

## Message de lancement

Premier message du fil du pilote : tu l'y envoies si tu ouvres ce fil, sinon le commanditaire le colle dans un fil neuf du projet ouvert sur le modèle du pilote.

```md
Tu pilotes le développement de {projet} avec le skill `rc-coordinate-development`. Charge-le maintenant, puis lis l'annexe de l'hôte qu'il référence.

Le mandat est dans {chemin du mandat} et le registre du programme dans {chemin de l'index}. Ils ont été écrits par l'entretien de démarrage et confirmés par le commanditaire : lis le mandat en entier, il nomme les résultats, les modèles, ce que tu fais sans demander et tes limites.

Reprends le registre avant toute autre action. Lance `rc_state.py resume {chemin de l'index}` et vérifie que son dernier jalon commence par « onboarding terminé : transfert au pilote ». Puis prends-le : `rc_state.py claim {chemin de l'index} --actor TA_REFERENCE --role pilot --expect-revision N --takeover --evidence "transfert consigné par l'onboarding dans last_milestone"`, où TA_REFERENCE est la référence de ton fil et N la révision que `resume` vient de rendre ({révision à la remise}). Traite ensuite les actions que `resume` rend.

Le registre est la seule source de vérité sur ce qui est lancé, livré et accepté : le chantier se reprend souvent depuis un fil neuf, et un état tenu dans la conversation est perdu à ce moment-là. Dans une vague, inscris chaque intention de lancement avant l'appel et chaque retour avant de l'interpréter. Pour un relais sans vague ouverte, suis la procédure de relais du pilote dans l'index.

Garde de lancement : {état constaté, approbation éventuelle à obtenir et vérification exigée ou non avant délégation}.

Donne d'abord au commanditaire, d'après la sortie de `resume` et non de mémoire, les résultats prêts et ce que tu comptes lancer.
```
