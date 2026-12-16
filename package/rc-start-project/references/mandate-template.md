# Gabarit du mandat et du message de lancement

Après confirmation, inscris les décisions convenues. Retire clauses sans objet et conseils non acceptés. Conserve les réponses sans champ dédié sous « Autres décisions ».

Conserve impérativement l'arrêt des lancements si le registre décroche, l'inscription préalable des demandes nouvelles et la cadence de revue globale. Seule une réponse explicite du commanditaire à une question dédiée peut modifier chacune de ces clauses.

## Mandat

Écris par exemple `mandate.md` dans le dossier du registre.

```md
# Mandat du programme {projet}

Confirmé par {commanditaire} le {date}.

## Résultats visés

{Par priorité, identifiant, résultat observable et dépendances.}

Hors périmètre : {liste}.

Parcours pouvant faire refuser la livraison : {scénario précis}, rejoué sur le produit assemblé {à chaque revue globale ou avant chaque acceptation de vague selon accord}.

Critère de fin : {condition observable}.

Acceptation : {strict par défaut sans assouplissement, seuils explicites ou Alpha}. {En Alpha, suivi non bloquant des gravités 1–2. Un 3 bloque si fréquent ou sans récupération praticable. Sinon, report motivé. Fréquence inconnue à arbitrer avant report. Les 4–5 bloquent toujours.} Droits et contrôles obligatoires inchangés.

## Modèles

- Pilote : {modèle et effort convenus}.
- Champions : {modèle et effort par type de lot ou défaut explicitement accepté}.
- Réviseurs : {modèle et effort}, distincts des auteurs, en lecture seule. {Réserve sur famille commune ou diversité convenue.} Contre-revue du mandat : {convenue ou non, résultat réel, modèle constaté ou inconnu, réserve et effet sur le transfert}.
- Expert ponctuel : {non prévu, ou modèle, effort, déclencheurs et limite convenus}, avis en lecture seule.
- Préparateurs et optimiseurs : {modèle}.

Modèle indisponible : {le dire et attendre, ou substitution autorisée vers ...}.

## Autonomie

Avance sans nouveau GO jusqu'à {résultat}. {Décisions déléguées et jalons d'information ou d'accord.} Seuls les travaux dépendants attendent. Ne rouvre un constat que sur preuve nouvelle.

Actions continues : {liste}. Conditionnelles : {actions et prérequis vérifiables}. Réservées : {accords requis}. {Par effet, source, portée, limites et révocations. Pour les revues privées, fournisseur, modèle, canal, données, écriture et budget. Distinguer migrations locales, plage réservée, contrôles finaux et appareils.}

Questions : {groupées avec recommandation}. Si le registre diverge du travail réel, le pilote suspend les lancements, alerte et propose le rattrapage.

Demande nouvelle en cours de vague : {inscrite comme résultat avant traitement}.

Chemins sensibles, revue indépendante quel que soit le lot : {liste, ou « aucun »}.

## Limites

- Au plus {n} agents en même temps, {champions et réviseurs ensemble, pilote non compris} ; second niveau : {non, ou oui et compté dans ce plafond}.
- Ressources exclusives : {éditeur, build, appareil, port, base de données}.
- Quota et dépense : {plafond, conduite à l'épuisement}.
- Reprise périodique : {autorisée à telle cadence ou non}.
- Premier fil du pilote : {ouverture autorisée à l'agent d'entretien ou manuelle}.
- Fils de relais : {ouverture par le sortant dans le projet du dépôt produit ou manuelle}.

## Conduite

- Supervision : {le pilote, ou superviseur séparé imposé par ...}.
- Revue globale : {cadence}, en jouant le scénario d'usage.
- Fil pilote neuf : {cadence}. Transmets suite, prérequis (revue globale, jardinage), acquis hors registre, accords sourcés, portée, limites et révocations. Ne contourne aucun refus de l'hôte.
- Dossier du registre : {chemin}. Dépôt produit : {chemin}.
- Garde de lancement : {client et projet, utilité ou motif de non-application, limites pertinentes}.
- Installation du garde : {autorisée, refusée, déjà en place ou décision ouverte}. {Approbation Codex nécessaire le cas échéant.}
- Preuve avant délégation : {exigée ou non, en attente de décision ou sans objet}. {Lancements concernés, responsable du contrôle et condition de reprise.} Essai isolé : {périmètre et coût autorisés, accord à obtenir par le pilote, refusé ou sans objet}.
- Compte rendu : {langue, forme, moment}.

## Décisions restées ouvertes

{Pour chacune : la question, la recommandation, ce qu'elle suspend ; ou « aucune ».}

## Projet

Glossaire : {chemin ou définitions sans accord d'écriture}. Fiches de décision : {chemin, décisions motivées ou « aucune »}.

## Autres décisions

{Réponses restantes ou supprimer.}
```

## Message de lancement

Après contrôle de l'index, insère révision de remise (N), référence du titulaire de l'entretien (REF) et chemins réels. Cite les arguments contenant des espaces. Le pilote remplace TA_REFERENCE par la référence de son fil.

```md
Tu pilotes le développement de {projet} avec le skill `rc-coordinate-development`. Charge-le maintenant, puis lis l'annexe de l'hôte qu'il référence.

Lis en entier le mandat {chemin, SHA-256 final}. L'index {chemin de program.json} a été remis à la révision N par le titulaire `onboarding` de référence REF. Vérifie le chemin et l'empreinte du mandat dans l'index et sur disque.

Lance `rc_state.py resume "{chemin de l'index}"`. Avant de prendre le registre, vérifie que la révision vaut encore N, que le titulaire est toujours `onboarding` de référence REF, que le dernier jalon commence par « onboarding terminé : transfert au pilote » et renvoie au mandat validé. En cas d'écart, d'erreur ou d'opération incertaine, rapproche l'état avec le titulaire sans prendre sa place ni lancer d'agent.

Si tout concorde, lance `rc_state.py claim "{chemin de l'index}" --actor TA_REFERENCE --role pilot --expect-revision N --takeover --evidence "transfert consigné par REF dans last_milestone"`. Garde la révision de remise même si une autre apparaît entre-temps. Sur refus, réconcilie sans réessai automatique. Après succès, relance `resume` et traite les actions indiquées.

Seul le registre fait foi pour les lancements, livraisons et acceptations. En vague, inscris chaque intention avant l'appel et chaque retour avant interprétation. Sans vague ouverte, suis la procédure de relais dans l'index.

Garde de lancement : {client, projet, registre visé, configuration constatée, approbation obtenue ou restant à obtenir, preuve disponible ou manquante, décision et périmètre}. Vérifie l'état réel dans ce fil. Si la preuve est exigée, suspends les délégations concernées jusqu'à vérification. Pour tout choix ouvert, respecte les suspensions indiquées au mandat. Pour l'essai isolé, suis l'annexe de l'hôte et respecte {accord précis ou accord à obtenir avant l'essai, refus ou sans objet}. Poursuis le travail indépendant autorisé.

Donne d'abord au commanditaire, d'après la sortie de `resume` et non de mémoire, les résultats prêts et ce que tu comptes lancer.
```
