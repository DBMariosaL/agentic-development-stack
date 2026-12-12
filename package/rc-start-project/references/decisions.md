# Décisions à couvrir

Lu par `rc-start-project` avant le premier tour. Chaque branche nomme ce que le mandat doit dire et la réponse conseillée à défaut d'une raison contraire. Les branches se suivent dans l'ordre de leurs dépendances : le projet avant les modèles, les modèles avant les limites.

## Le projet

- **Résultats visés**, par priorité, chacun observable. Conseillé : trois à sept résultats ; au-delà, regrouper ou reporter.
- **Hors périmètre** : ce que le pilote ne doit pas entreprendre, même si c'est proche.
- **Scénario d'usage qui peut faire refuser une livraison** : un parcours joué sur le produit assemblé, comme un utilisateur. Conseillé : au moins un, parce que des tests qui passent ne disent pas qu'un parcours tient ; la revue globale de la boucle ne peut jouer que celui que le mandat nomme.
- **Critère de fin** : ce qui doit être vrai pour que le pilote s'arrête.
- **Dépendances entre résultats** et premier résultat à engager.
- **Vocabulaire et décisions du projet** : les termes employés dans deux sens et les choix difficiles à défaire, selon [glossaire et fiches de décision](domain-docs.md).
- **Écriture dans le dépôt produit pendant l'entretien** (glossaire, fiches de décision). Conseillé : oui.

## Les modèles

Le commanditaire choisit les modèles par rôle. Vérifie les modèles et les efforts proposés dans le catalogue de l'hôte. Conserve les choix explicites du commanditaire et reporte les efforts convenus dans le mandat.

| Rôle | Ce qu'il fait | Conseillé au 12 décembre 2026 |
|---|---|---|
| Pilote | Découpe, lance, vérifie, accepte, tient le registre | GPT-6.3 Astra, effort `high` |
| Champions | Écrivent le code d'un lot | Claude Opus 5.5 |
| Réviseurs | Relisent un candidat figé, en lecture seule | Claude Fable 5.2, effort `high` |

- **Pilote.** C'est lui qui tient le registre : si le quota impose un compromis, garder le pilote conseillé et descendre les champions.
- **Champions.** Un seul modèle, ou un modèle par nature de lot (interface, moteur, données).
- **Réviseurs.** Précise en posant la question que le choix vaut aussi pour la contre-revue du mandat. Fable et Opus sont deux modèles Claude. Si Fable relit le travail d'Opus, signale cette limite et prévois un acteur distinct de l'auteur. Si le commanditaire exige une autre famille, fais préciser le modèle compatible pour cette revue.
- **Modèle indisponible.** Conseillé : le pilote le dit et attend, sans substitution.
- **Préparateurs et optimiseurs.** Conseillé : le modèle du pilote, sauf demande contraire.

## L'autonomie

- **Ce que le pilote fait sans demander.** Conseillé : lire, chercher, écrire dans le dépôt produit et le dossier du registre, lancer tests et builds locaux, déléguer lots et revues dans les limites du mandat, corriger après une revue.
- **Ce qui demande un accord**, à passer en revue un par un : commit, push, fusion, publication, dépense, suppression de données, écriture hors du dépôt, dépendance nouvelle, modification des réglages.
- **Questions au commanditaire.** Conseillé : groupées, chacune avec une recommandation ; une seule exception où une question prime sur l'initiative, un registre qui ne reflète plus le travail en cours.
- **Demande nouvelle en cours de vague.** Conseillé : inscrite comme résultat du programme avant d'être traitée.
- **Niveau de risque** des chemins sensibles (données, sécurité, paiement, migration) : ce qui impose une revue indépendante quel que soit le lot.

## Les limites

- **Agents en même temps.** Conseillé : un plafond explicite, deux à quatre selon le quota ; « aucun » est une réponse, à dire.
- **Sous-agents de second niveau** : un champion peut-il déléguer à son tour ? Conseillé : non.
- **Ressources qui ne se partagent pas** : éditeur, build, appareil, port, base de données. Le parallélisme du pilote suit ce qui est déclaré.
- **Quota et dépense** : plafond, conduite à l'épuisement. Conseillé : programme en attente et reprise planifiée, pas de changement de modèle.
- **Reprise périodique** par tâche planifiée pour un long programme. Conseillé : autorisée, à trente minutes ou plus ; pas de sondage des agents.
- **Fils de premier niveau** : qui ouvre le fil du pilote, puis celui de chaque pilote successeur ? Conseillé, quand l'hôte en offre l'outil : l'entretien ouvre le fil du premier pilote, et chaque pilote celui de son successeur au relais, dans le projet du dépôt produit ; aucun autre fil de premier niveau. Le programme enchaîne alors sans attendre le commanditaire. Sinon le commanditaire colle lui-même chaque message.

## La conduite

- **Supervision.** Conseillé : le pilote supervise lui-même ; un superviseur séparé seulement si l'hôte ou le commanditaire l'impose.
- **Revue globale** du produit assemblé. Conseillé : au moins toutes les trois vagues, en jouant le scénario d'usage.
- **Fil pilote neuf.** Conseillé : un par jour ou toutes les trois vagues ; le registre est fait pour cette reprise. Le pilote sortant écrit le message de relais : la suite prévue, ce qui est dû avant elle, ce qu'il a appris et que le registre ne porte pas.
- **Dossier du registre.** Conseillé : hors du dépôt produit, ou dans un chemin qu'il ignore.
- **Garde de lancement** ([hôte T3 Code](../../rc-coordinate-development/references/host-t3.md#garde-de-lancement)). Pour Codex local et Claude Code, recommande son installation dans le dépôt produit avant le premier fil pilote. Demande séparément si sa vérification conditionne les lancements. Avec Codex, préviens le commanditaire qu'il doit approuver le hook dans ce projet.
- **Compte rendu** : langue, forme, moment (à chaque jalon ou à la demande).
- **Contre-revue du mandat avant la remise**, par un réviseur indépendant en lecture seule : la dernière question de l'entretien, posée avec la synthèse. Conseillé : oui, parce que le mandat fonde tout le programme et que son seul autre contrôle est celui de qui l'a écrit ; elle coûte un agent.
