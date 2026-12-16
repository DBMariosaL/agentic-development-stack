# Décisions à couvrir

Adapte les conseils au projet. Respecte les dépendances entre décisions.

## Le projet

- Priorise trois à sept résultats observables si possible. Précise dépendances, premier résultat, exclusions et critère de fin. Au-delà, propose regroupement ou report.
- Conseille au moins un parcours utilisateur pouvant faire refuser la livraison. La revue globale rejoue le parcours nommé sur le produit assemblé, car les tests seuls ne garantissent pas l'usage.
- **Profil d'acceptation.** Fais choisir entre strict (par défaut, exigences existantes sans assouplissement), Alpha ou seuils explicites. En Alpha, suis les défauts de gravité 1–2 sans bloquer. Un 3 bloque si fréquent **ou** sans récupération praticable. Sinon, motive son report. Si la fréquence est inconnue, fais trancher avant tout report. Les 4–5 bloquent toujours. Droits et contrôles obligatoires restent intacts.
- Clarifie termes ambigus et choix difficiles à défaire selon [glossaire et fiches de décision](domain-docs.md). Conseille les écrits utiles dans le dépôt produit pendant l'entretien. Distingue leurs autorisations si nécessaire.

## Les modèles

Le commanditaire choisit modèles et efforts par rôle, champions compris. Vérifie le catalogue. Consigne tout recours convenu au réglage par défaut.

| Rôle | Ce qu'il fait | Conseillé au 16 décembre 2026 |
|---|---|---|
| Pilote | Découpe, lance, vérifie, accepte, tient le registre | Claude Opus 5.5, effort `high` |
| Champions | Écrivent le code d'un lot | GPT-6.3 Astra, effort `high` |
| Réviseurs | Relisent un candidat figé, en lecture seule | Gemini 4 Neon, effort `medium` ou `high` pour les revues complexes |
| Expert ponctuel | Donne un avis sur un désaccord persistant, un défaut récurrent ou une décision critique | Claude Fable 5.2, effort `high`, si prévu au mandat |

- Dans cette configuration, Fable partage la famille du pilote Opus et leur quota Claude Ultra. Il ne remplace ni la revue indépendante ni la décision du pilote. Compte cette consultation dans les limites convenues.
- Si le quota contraint, privilégie le pilote conseillé et propose des champions moins coûteux.
- Identifie client du pilote et projet, déterminants pour contrôler les lancements. Fais préciser tout choix ambigu.
- **Champions.** Modèle unique ou par type de lot.
- **Réviseurs.** Précise que le choix couvre la contre-revue du mandat. Exige un acteur distinct. Si Fable relit Opus, signale leur famille commune Claude. Si une autre famille est exigée, fais choisir un modèle compatible.
- **Modèle indisponible.** Conseillé : le pilote le dit et attend, sans substitution.
- **Préparateurs et optimiseurs.** Conseillé : le modèle du pilote, sauf demande contraire.

## L'autonomie

- **Jusqu'à quel résultat avancer sans nouveau GO ?** Fixe décisions déléguées et jalons d'information ou d'accord. Classe chaque action en continue (accord durable), conditionnelle (prérequis vérifiables) ou réservée (accord préalable). Consigne la source et la portée de chaque accord.
- Propose en continu lecture, recherche, écritures produit et registre, tests et builds locaux, délégations de lots et revues, corrections après revue, dans les limites convenues.
- Borne chaque effet pertinent. Pour les revues privées, précise fournisseur, modèle, canal, données admises et exclues, écriture et budget. Pour les migrations locales, distingue numéros libres délégués et plage réservée. Compare contrôles finaux requis et moyens autorisés (builds, environnements, appareils).
- Fais trancher séparément pour commit, push, fusion, publication, dépense, suppression de données, écriture hors dépôt, nouvelle dépendance et réglages. Respecte révocations et refus de l'hôte. Seuls les travaux dépendants attendent.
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

- Confie la supervision au pilote sauf séparation imposée par l'hôte ou le commanditaire.
- Propose la revue globale du produit assemblé avec parcours avant chaque jalon présentable ou promotion et au moins toutes les trois vagues produit.
- Propose un fil pilote neuf chaque jour ou toutes les trois vagues. Le sortant transmet suite, prérequis, acquis hors registre, accords sourcés, portée et révocations.
- Confirme dossier du registre et droit d'y écrire mandat et index. Préfère un dossier dédié hors dépôt produit ou ignoré.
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

Avant ce choix, explique [le contrôle](../../rc-coordinate-development/references/host-t3.md#garde-de-lancement). Vérifie le chargement dans le projet cible. L'essai exige un projet isolé avec son propre registre et son garde approuvé. Pour chaque mode, vérifie refus, passage puis refus du même appel. Obtiens séparément l'accord pour ces lancements réels et leur coût ou laisse le pilote le demander.
