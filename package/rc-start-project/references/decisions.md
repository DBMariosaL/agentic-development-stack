# Décisions à couvrir

Lu par `rc-start-project` avant le premier tour. Chaque branche nomme ce que le mandat doit dire et la réponse conseillée à défaut d'une raison contraire. Les branches se suivent dans l'ordre de leurs dépendances : le projet avant les modèles, les modèles avant les limites.

## Le projet

- **Résultats visés**, par priorité, chacun observable. Conseillé : trois à sept résultats ; au-delà, regrouper ou reporter.
- **Hors périmètre** : ce que le pilote ne doit pas entreprendre, même si c'est proche.
- **Scénario d'usage qui peut faire refuser une livraison** : un parcours joué sur le produit assemblé, comme un utilisateur. Conseillé : au moins un, parce que des tests qui passent ne disent pas qu'un parcours tient ; la revue globale de la boucle ne peut jouer que celui que le mandat nomme.
- **Critère de fin** : ce qui doit être vrai pour que le pilote s'arrête.
- **Dépendances entre résultats** et premier résultat à engager.
- **Vocabulaire et décisions du projet** : les termes employés dans deux sens et les choix difficiles à défaire, selon [glossaire et fiches de décision](domain-docs.md).
- **Écriture dans le dépôt produit pendant l'entretien.** Si nécessaire, distingue l'accord pour le glossaire de celui pour les fiches de décision. Conseillé : autoriser les écrits utiles au projet.

## Les modèles

Le commanditaire choisit les modèles par rôle. Vérifie les modèles et les efforts proposés dans le catalogue de l'hôte. Conserve les choix explicites du commanditaire et reporte les efforts convenus dans le mandat.

| Rôle | Ce qu'il fait | Conseillé au 12 décembre 2026 |
|---|---|---|
| Pilote | Découpe, lance, vérifie, accepte, tient le registre | GPT-6.3 Astra, effort `high` |
| Champions | Écrivent le code d'un lot | Claude Opus 5.5 |
| Réviseurs | Relisent un candidat figé, en lecture seule | Claude Fable 5.2, effort `high` |

- **Pilote.** Si le quota impose un compromis, privilégie le pilote conseillé et propose un modèle moins coûteux aux champions.
- **Client du pilote.** Identifie le client et le projet de travail. Si plusieurs choix restent possibles, demande lequel sera utilisé. Le modèle seul ne dit pas quels lancements le client peut contrôler.
- **Champions.** Un seul modèle, ou un modèle par nature de lot (interface, moteur, données).
- **Réviseurs.** Précise en posant la question que le choix vaut aussi pour la contre-revue du mandat. Fable et Opus sont deux modèles Claude. Si Fable relit le travail d'Opus, signale cette limite et prévois un acteur distinct de l'auteur. Si le commanditaire exige une autre famille, fais préciser le modèle compatible pour cette revue.
- **Modèle indisponible.** Conseillé : le pilote le dit et attend, sans substitution.
- **Préparateurs et optimiseurs.** Conseillé : le modèle du pilote, sauf demande contraire.

## L'autonomie

- **Ce que le pilote fait sans demander.** Conseillé : lire, chercher, écrire dans le dépôt produit et le dossier du registre, lancer tests et builds locaux, déléguer lots et revues dans les limites du mandat, corriger après une revue.
- **Ce qui demande un accord**, à passer en revue un par un : commit, push, fusion, publication, dépense, suppression de données, écriture hors du dépôt, dépendance nouvelle, modification des réglages.
- **Questions au commanditaire.** Conseillé : groupées, chacune avec une recommandation.
- **Registre en décalage avec le travail réel.** Conseillé : arrêter les lancements, alerter et proposer le rattrapage.
- **Demande nouvelle en cours de vague.** Conseillé : inscrite comme résultat du programme avant d'être traitée.
- **Niveau de risque** des chemins sensibles (données, sécurité, paiement, migration) : ce qui impose une revue indépendante quel que soit le lot.

## Les limites

- **Agents en même temps.** Précise qui compte et à partir de quand. Conseillé : deux à quatre, pilote exclu, selon le quota. Zéro interdit les délégations couvertes. Si une revue indépendante est requise, précise comment l'obtenir dans cette limite ou fais trancher avant de promettre la livraison.
- **Sous-agents de second niveau** : un champion peut-il déléguer à son tour ? Conseillé : non.
- **Ressources qui ne se partagent pas** : éditeur, build, appareil, port, base de données. Le parallélisme du pilote suit ce qui est déclaré.
- **Quota et dépense** : plafond, conduite à l'épuisement. Conseillé : programme en attente et reprise planifiée, pas de changement de modèle.
- **Reprise périodique** par tâche planifiée pour un long programme. Conseillé : autorisée, à trente minutes ou plus ; pas de sondage des agents.
- **Premier fil du pilote.** Si l'hôte le permet, propose de l'ouvrir dans le projet du dépôt produit une fois le transfert prêt. Sinon le commanditaire colle le message.
- **Fils des successeurs.** Décision distincte. Pour un programme long, propose que le pilote sortant ouvre lui-même le prochain fil dans le même projet. Sinon le commanditaire assure le relais. Aucun autre fil n'est autorisé par ces accords.

## La conduite

- **Supervision.** Conseillé : le pilote supervise lui-même ; un superviseur séparé seulement si l'hôte ou le commanditaire l'impose.
- **Revue globale** du produit assemblé. Conseillé : avant chaque jalon présentable ou promotion et au moins toutes les trois vagues produit, en jouant le scénario d'usage.
- **Fil pilote neuf.** Conseillé : un par jour ou toutes les trois vagues ; le registre est fait pour cette reprise. Le pilote sortant écrit le message de relais : la suite prévue, ce qui est dû avant elle, ce qu'il a appris et que le registre ne porte pas.
- **Dossier du registre.** Confirme le chemin et l'autorisation d'y écrire le mandat et l'index. Conseillé : un dossier propre au programme, hors du dépôt produit ou ignoré par celui-ci.
- **Garde de lancement.** Traite la branche ci-dessous avant la synthèse.
- **Compte rendu** : langue, forme, moment (à chaque jalon ou à la demande).
- **Contre-revue du mandat avant la remise.** Dernière question, distincte de la confirmation. Conseillé : une revue indépendante en lecture seule si elle est compatible avec les limites convenues. Elle coûte un agent et précède le registre. Si le plafond ou une exigence de garde s'applique aussi à cette revue, clarifie le conflit sans présumer d'exception. En l'absence d'accord compatible, ne la lance pas.

## Garde de lancement

Avant de demander une autorisation, explique en quelques lignes ce que le garde ferait **dans ce projet**. Nomme le client du pilote, un lancement plausible et son risque. Pour un programme actif, le garde consulte le registre avant les délégations couvertes. Exemple à adapter : « Si le pilote lance une revue sans l'avoir annoncée, le garde peut la bloquer. Sans lui, cette revue pourrait échapper au suivi lors d'une reprise. Le pilote doit toujours déclarer ses lancements. »

Vérifie les modes de délégation et l'éventuel réglage existant selon [l'annexe de l'hôte](../../rc-coordinate-development/references/host-t3.md#garde-de-lancement). Si le réglage vise un autre programme, signale-le et fais trancher avant tout changement. Le garde ne surveille pas les fils de premier niveau. Un registre illisible peut laisser passer un appel. Signale les limites pertinentes, notamment les lancements sans identifiant précis. Ne le présente pas comme une garantie de sécurité.

| Situation observée | Conseil à justifier par un fait du projet |
|---|---|
| Travail seul, aucune délégation du pilote | Explique pourquoi le garde est sans objet. Ne propose ni installation ni essai. |
| Petit correctif avec une revue ponctuelle | Installation facultative. Le suivi manuel peut suffire. Vérification préalable facultative. |
| Plusieurs agents sur plusieurs jours, équipes parallèles ou relais | Recommande l'installation et la vérification avant les premières délégations pour éviter les départs oubliés au passage de relais. |
| Traçabilité sensible, même sur un lot court | Recommande les deux et un rapprochement des lancements réels avec le registre, y compris pour les appels non couverts. |
| Client ou mode non couvert | Explique la limite et propose le contrôle manuel. Si la compatibilité est inconnue, vérifie-la ou laisse le point ouvert. |

Pour les délégations couvertes, pose ces questions en deux temps. Rappelle dans chacune ton conseil et le fait qui le justifie. Un choix déjà fait ne se repose pas.

1. **Installation.** « Autorises-tu la configuration du garde dans ce projet pour le pilote choisi ? » Nomme le réglage touché. S'il est déjà configuré pour ce registre, indique son état et ne demande pas de le réinstaller. Un refus d'installation ne désactive rien. Sans garde prévu ni configuré pour ce registre, passe à la suite sans demander sa vérification.

   **Information à joindre pour Codex.** Explique dès la proposition que le commanditaire devra approuver le garde dans le même projet et profil via `/hooks` ou les réglages, y compris après modification. Sans cette approbation le garde est inactif. L'accord donné à l'entretien ne vaut pas approbation dans Codex.

2. **Condition de lancement.** Une fois l'installation retenue ou le garde existant rattaché à ce registre, demande : « Le pilote doit-il attendre la preuve que le garde fonctionne avant de déléguer ? » Si oui, seules les délégations concernées attendent. Sinon elles suivent le mandat, avec le risque signalé tant que la protection n'est pas vérifiée. Explique ce qui fera preuve avant de demander ce choix.

Explique le contrôle décrit dans [l'annexe de l'hôte](../../rc-coordinate-development/references/host-t3.md#garde-de-lancement). Le pilote vérifie le chargement dans le projet cible et, sur un programme isolé, le refus, l'acceptation puis le refus du même appel selon son inscription au registre. Un essai peut lancer un agent. S'il est prévu, précise le périmètre autorisé ou laisse au pilote le soin de demander l'accord pour cet essai et son coût. L'installation et l'exigence de preuve n'autorisent aucun appel d'essai.
