---
name: rc-start-project
description: "Démarrer un projet sans mandat ou refaire son mandat hors programme en cours. Mène l'entretien, conseille les modèles et le garde de lancement, prépare le mandat, le registre et le message du pilote. Sur accords distincts, documente les décisions du projet, fait relire le mandat et ouvre le premier fil. Ne lance aucun travail produit."
---

# Démarrer un projet

Livre le mandat confirmé, le registre et le message du pilote. Aucun code produit ni pilotage. Seuls lancements possibles sur accords distincts, un réviseur du mandat et le premier fil du pilote.

## Distinguer démarrage et reprise

1. Repère le dépôt produit, ses instructions, les changements présents et l'emplacement connu du registre, même externe. Si plusieurs programmes sont plausibles, fais préciser lequel. N'écrase aucun état.
2. Si l'index existe, lance `rc_state.py resume "chemin/program.json"` avec le moteur de `rc-coordinate-development`. Programme actif ou en attente (`active`, `waiting_human`, `waiting_quota`, `waiting_runtime`) : rends la main au pilote sans nouvel entretien. Programme terminé ou arrêté (`completed`, `stopped`) : demande si un nouveau programme le remplace et utilise alors un autre dossier. En cas d'erreur ou de reprise incertaine, signale le problème sans initialiser par-dessus. Pour un mandat déjà confirmé sans programme, oriente vers le pilote, sauf demande de refaire l'entretien.
3. Avant les questions de cadrage, vérifie toi-même les faits accessibles : instructions, README, glossaire et sa carte, fiches de décision, backlog, modèles et outils de l'hôte (dans T3 Code, `orchestrator_capabilities`). Pars de chemins et d'extraits ciblés, élargis si les résultats sont vides, tronqués ou insuffisants. Ne délègue pas ces lectures.

## Mener l'entretien par tours

Avant le premier tour, lis [les décisions à couvrir](references/decisions.md). Distingue faits vérifiés, réponses explicites, choix à poser et branches sans objet. Inclus les choix du projet, le profil d'acceptation et l'autonomie jusqu'au résultat convenu. Un conseil ne vaut jamais accord.

- Groupe toutes les questions prêtes, **une question par décision**. Attends les réponses avant les questions dépendantes. Ne redemande aucun accord acquis dans sa portée. Si un prérequis change, ne réexamine que les choix touchés.
- Chaque question suffit pour répondre dans la fenêtre de choix. Explique les termes nouveaux par leur effet concret. Utilise l'outil de questions à choix disponible, même pour les questions ouvertes et la confirmation, en plusieurs appels si nécessaire. Affiche d'abord ta recommandation motivée par un fait du projet, puis des alternatives plausibles et une réponse libre. Sans outil, numérote les questions pour que « oui » accepte la recommandation.
- Pour tout nouveau programme, traite le [garde de lancement](references/decisions.md#garde-de-lancement) dès que tu connais les délégations prévues et, si nécessaire, le client du pilote. Explique son intérêt ici et distingue installation, approbation du client et preuve avant délégation. Même sans objet, donne la raison dans la synthèse.
- Si le commanditaire s'écarte de ta recommandation, explique une fois le coût ou le risque et retiens son choix. Une incertitude déclarée reste ouverte avec ta recommandation, son effet et ce qu'elle suspend. Avance sur l'indépendant. Si deux décisions se contredisent, expose le cas concret et fais trancher avant l'action concernée.
- Confronte les réponses au code et aux scénarios d'usage. Éclaircis par un exemple tout terme ambigu ou résultat sans preuve observable. Dès qu'un terme ou un arbitrage est fixé, applique [glossaire et fiches de décision](references/domain-docs.md) uniquement dans le périmètre d'écriture autorisé. Sinon conserve-le dans le mandat.

## Confirmer les décisions

Une fois chaque décision prise, explicitement ouverte ou sans objet, résume les choix, sources, limites et révocations. Pour chaque point non posé, justifie la valeur retenue par sa source ou explique son exclusion. Relie chaque arbitrage restant aux seuls travaux suspendus. Joins la dernière question sur la contre-revue du mandat, distincte de la confirmation. Attends la confirmation de la synthèse, corrections comprises, avant d'écrire le mandat.

## Préparer le transfert

1. **Mandat.** Vérifie que le dossier autorisé du registre est disponible avant d'y écrire. Puis remplis le [gabarit](references/mandate-template.md). Consigne profil, seuils et autonomie dans le mandat sans ajouter de champ à l'index. Respecte les modèles et efforts choisis. Applique une fois le [filtre du modèle du pilote](../rc-coordinate-development/references/program-contract.md#filtres). Compare le mandat à la liste des décisions et à la synthèse. Corrige toute omission ou permission ajoutée. Une décision ouverte reste ouverte.
2. **Contre-revue.** Si acceptée et compatible avec les limites de démarrage, lance un seul réviseur indépendant en lecture seule, avec le modèle et l'effort convenus. Dans T3 Code, suis [les règles de délégation](../rc-coordinate-development/references/host-t3.md). Compare le modèle du réviseur à celui de l'auteur du mandat. Signale toute famille commune. Donne-lui les chemins du mandat, de la liste et du gabarit ainsi que la synthèse confirmée. Demande ce qu'un pilote lisant uniquement ce mandat ferait de travers, avec le passage en cause : omission, accord élargi, contradiction ou ambiguïté. Le réviseur ne réécrit rien. Corrige les écarts à la synthèse, soumets tout changement de décision au commanditaire et justifie les constats écartés. Inscris le résultat réel, y compris « contre-revue non exécutée » si impossible. Respecte toute condition de lancement convenue.
3. **Index.** Calcule le SHA-256 final. Suis `rc_state.py init --template program` puis exécute `rc_state.py init "FICHIER" --kind program --actor REF --role onboarding --spec "SPEC"`. Utilise l'identifiant unique de ton fil, jamais un nom réutilisable comme `/root`. Renseigne :
   - `mandate` avec chemin relatif à l'index, empreinte, périmètre, exclusions et critère de fin. Copie `skills_consumed` de `rc_state.py fingerprint NOM ...` pour les skills utilisés ;
   - `outcomes` avec identifiants, résultats, prochaines actions et dépendances. Dans `decisions_pending`, relie chaque choix ouvert aux seuls résultats suspendus (`suspends`, `waiting_on.kind: human`, détail et déclencheur de reprise) ;
   - `status: active` si un résultat est prêt. Si tous attendent une décision humaine, indique `waiting_human` avec `status_reason`. Une décision sans effet bloquant a `suspends: []` ;
   - `last_milestone` avec date, `ref` du mandat et `summary` commençant par « onboarding terminé : transfert au pilote ». « relais en cours » est réservé aux relais entre pilotes.
4. **Contrôle.** Exige `valid: true` de `rc_state.py check "FICHIER" --check-paths`. Contrôle la révision initiale, le titulaire, le jalon et les actions avec `rc_state.py resume "FICHIER"`. Vérifie séparément l'empreinte du mandat. En cas d'écart, réconcilie avant transfert sans écraser l'index.
5. **Garde.** Après création de l'index, configure le garde uniquement si le mandat l'autorise, selon [l'annexe du pilote](../rc-coordinate-development/references/host-t3.md#garde-de-lancement). Préserve les autres réglages et ne réinstalle pas un garde déjà configuré pour ce registre. Un garde existant visant un autre registre demande arbitrage. N'annonce aucune protection sans preuve. Si une preuve est exigée, indique qui la recueillera et quels lancements attendent. L'entretien ne lance pas l'essai.
6. **Premier fil.** Remplis le message du gabarit avec les références vérifiées et l'état réel du garde. Si le commanditaire l'a accepté, que l'hôte le permet et que les conditions d'ouverture sont réunies, ouvre un fil neuf de premier niveau dans le projet du dépôt produit, avec le modèle et l'effort convenus et ce message initial (T3 Code : `t3_thread_launch`). Fixe un `clientRequestId` et réutilise-le en cas d'erreur ou de réponse perdue. Vérifie le reçu et le fil sans suivre son travail. Tant que l'ouverture est incertaine, ne propose pas de double envoi. Sans accord d'ouverture ou si l'absence de fil est certaine, remets le message à coller quand les conditions de transfert sont réunies.

## Remettre

Livre chemins et empreintes du mandat et de l'index à sa révision de transfert, écrits du projet, décisions ouvertes et effets, contrôles effectués ou manquants, contre-revue et modèle réellement utilisé, état du garde et éventuelle action du commanditaire, message de lancement et lien du fil ouvert. Aucun autre lancement.
