# Qualification

## Premiers retours réels et v11.1 (22 décembre 2026)

**Observation de la v11.** Un seul programme réel, sans groupe témoin. Les comparaisons avec les programmes précédents sont donc descriptives : les travaux et les modèles diffèrent.

- Agents qui ne font que surveiller : 0 sur 79, contre 124 sur 245 dans un programme précédent.
- Plus gros `wave.json` : 43 Ko, contre 474 Ko.
- Écritures d'état par agent inscrit : 6,7, contre 6,7 et 7,1 dans deux programmes précédents.
- Lecture réelle au démarrage : environ 6 930 mots, car les quatre pilotes ont ajouté `engine.md` aux 3 382 mots obligatoires.
- `write --transition` : 4 écritures. La borne de tours a bloqué deux vagues à tort, puis les pilotes l'ont relevée d'avance.
- Un essai périmé dès la septième vague n'a échoué qu'au contrôle général, après la onzième.

**Ce que la v11.1 change, hors ligne.** Un pilote lit 3 389 mots obligatoires, puis 764 pour le déroulé et 389 pour un relais, soit 4 153 ou 4 542 mots, contre environ 6 930 observés. Un test joue le déroulé de `wave-course.md` sur une vague de deux lots et cinq acteurs, avec reçus de lancement, un tour par lot et un candidat intégré : 18 écritures après la création, dont cinq pour les reçus. Une première version de ce test en comptait 13 parce qu'elle sautait les reçus ; les deux relectures l'ont relevé. Sur le journal du programme observé, 116 des 512 écritures de vague (23 %) suivaient de moins de 90 secondes une écriture qui aurait pu les porter. C'est une estimation du gain possible, pas un gain mesuré.

**Tours par lot.** Le compte par lot n'existe que si l'enveloppe porte `rounds_per_batch: true`. Sans cette clé, une vague v11 garde exactement son compte par vague, même si elle porte déjà un champ `batch`. Un numéro de candidat n'appartient qu'à un lot, y compris quand sa revue est encore en attente. Cela ferme deux contournements trouvés en relecture : une revue terminée, puis une revue en attente, attribuées au mauvais lot.

**Limites.** Aucun essai avec des agents réels. Les rappels `reminder` n'imposent rien : un pilote peut encore séparer ses écritures ou oublier un contrôle. Une revue `done` inscrite sans lot compte pour tous les lots et ne se corrige plus. Pour un candidat remplacé dont l'état ne garde aucune revue, même en attente, le moteur croit le lot que la revue suivante déclare. Un moteur v11 qui relit un état v11.1 ignore les lots et compte toute la vague.

## Simplification et performances v11 (19 décembre 2026)

**Statut.** La v11 est une candidate qualifiée hors ligne sur une branche locale dédiée : `main` est intacte, rien n'est installé dans les profils actifs et aucun essai avec des agents réels n'a eu lieu en v11. La double revue stricte de l'étape `R4` (candidat `r4-perf@v2`, commit `69beb854`) a convergé sans bloquant ouvert. Elle réunit deux réviseurs indépendants de familles distinctes : le réviseur Neon partage la famille du pilote, auteur du delta `v1 -> v2` ; le réviseur Astra assure l'indépendance de famille face au pilote comme face aux champions. La revue finale de l'étape `R5` n'est pas exécutée à cette date.

**Budgets de lecture (`T1` et `T1b`).** La lecture obligatoire au démarrage passe de 4 893 à 3 382 mots : 2 917 pour le tronc commun et 465 pour l'annexe T3. Les plafonds de `tools/check.py` sont abaissés de 5 064 (3 830 + 1 234) à 3 400 (2 930 + 470). `T1b`, la lecture cumulée sur une vague nominale avec ses annexes déclenchées, vaut 4 430 mots en comptage strict et 4 854 en comptage conservateur, pour un plafond de 4 893. `engine.md` compte 3 546 mots pour un plafond de 3 550, et les 5 liens vers les dépendances sont conservés (5/5). L'objectif initial de 2 532 mots au plus est acté non atteint par décision humaine.

**Banc comparatif hors ligne.** Il oppose `main@3a36ff5` au commit `f69c33e4` ; `package/` et `manifest.json` sont identiques en `69beb854` et restent inchangés depuis.

- Commandes mutantes : `S1-A` passe de 13 à 11 ; `S1-B`, témoin non groupé à état identique, reste à 17 ; `S2` passe de 17 à 15.
- `C2` : retirer une décision par `op: remove` demande 64 octets UTF-8 compacts contre 281 ; l'aller-retour UTF-8 est exact sous PowerShell 5.1 sans wrapper (0), et la parité `S4` est de 5/5.
- `envelope.max_candidate_rounds` borne les tours de revue candidat distincts déjà évalués, c'est-à-dire les candidats portant une revue `done`. Trois sondes : sans borne, le 4e gel passe (`exit 0`, `seq 4`) ; avec une borne de 3, il est refusé de façon ciblée (`exit 1`, `seq 3`) ; après une dérogation préalable inscrivant conjointement `envelope.overrides` et sa ligne canonique `envelope-override:` dans `decisions`, il passe (`exit 0`, `seq 4`).
- `size_warnings` est non bloquant et la clé est omise en nominal. Il signale un seuil strictement dépassé : 8 192 octets compacts pour l'enveloppe d'une vague non terminale, 16 384 pour un résultat individuel d'`outcomes`, 262 144 pour la liste entière `outcomes`. Le tableau du banc vérifie 6 sorties nominales et 6 sorties atypiques en `exit 0` (enveloppe au-dessus de 8 192 octets et résultat au-dessus de 16 384 octets) ; il n'essaie pas isolément le troisième seuil de 262 144 octets.
- `S3` (4 topologies et 4 opérations, 5 appels froids par cellule sur copies fraîches) : `resume` passe de 4 305,04 à 1 280,53 ms sur `S3-large-N1` (ratio 0,2974, soit -70,3 %) et de 30 130,29 à 5 155,61 ms sur `S3-large-N19` (ratio 0,1711, soit -82,9 %). Les 14 autres cellules restent à un ratio d'au plus 1,0599, sous le seuil de 1,10. Les ratios d'octets publiés à données égales valent 1,0 ; cela n'établit pas que les journaux sont identiques octet pour octet entre `set` et `remove`.

**Complexité et `tools/check.py --jobs`.** Sur `rc_state.py`, mesuré en `main@3a36ff5`, `7c96be06` et `f69c33e4` (fichier identique en `69beb854`) : 123, 142 puis 143 fonctions ; somme cyclomatique AST de 1 344, 1 399 puis 1 400, pour un plafond de 1 411 ; maximum de 106, 95 puis 95. `guarded_write` (49) et `cmd_reconcile` (63) sont inchangés sur toutes ces révisions.

Le lanceur est mesuré sur `f69c33e4` en 3 cycles alternés de 3 exécutions, soit 3 mesures par niveau et 9 exécutions au total, hors sandbox, sur un poste Windows à 12 CPU logiques : 9 exécutions vertes sur 9, 537 tests sur 537, 738 contrôles de structure sans échec, 0 skip, 0 dérive, 0 résidu. Médianes : 604,709 s avec `--jobs 1`, 310,189 s avec `--jobs 2` (gain apparié médian de 40,86 %), 279,587 s avec `--jobs 3` (gain apparié médian de 52,37 %). `DEFAULT_JOBS = 1` est conservé. Les durées varient d'un cycle à l'autre ; cette variabilité du disque est compatible avec la part d'`os.fsync()` dans `updater-v8`. À part, un passage unique de requalification `R4-v2` sur `69beb854` avec `--jobs 3` dure 240,745 s : 537 tests sur 537, 738 contrôles de structure sans échec, 0 skip, 11 journaux hachés sur 11.

**Intégrité et refus.** 16 cas de refus sur 16 sans mutation ; 4 interruptions de `write --transition` sur 4 reprises par `resume` (`exit 1`) puis `reconcile` ; un ajout concurrent au journal fait refuser l'écriture gardée après l'injection, la ligne concurrente restant au journal ; 2 refus séparés sur 2 sur des références croisées sous `check_paths=False`.

**Limites et non-exécutés.** La qualification est hors ligne uniquement : 0 essai live v11 avec des agents réels. Les durées sont mesurées sur un seul poste Windows. Les interruptions de `write --transition` sont simulées en processus : les verrous y sont libérés normalement, et un arrêt brutal laissant un `.lock` n'est pas couvert par ce bloc. La fusion sur `main` et l'installation dans les profils actifs ne sont pas exécutées. Le budget de 3 830 et 1 234 mots cité dans la section archivée du 12 décembre ci-dessous a été remplacé en v11 par 2 930 et 470.

## Remise, revue et preuves (12 décembre 2026)

Les scénarios locaux de [remise](../tests/state/test_rc_handover.py) exercent la création de l'index, la révision remise et la prise par le pilote. Ils altèrent ou retirent le mandat et le manifeste du candidat, puis restaurent les octets attendus. Ils distinguent la clôture, même partielle, de l'acceptation et la lecture des archives. Ils vérifient aussi qu'une référence modifiée seule change l'empreinte du dossier.

Les [essais du garde](../tests/state/test_rc_launch_guard.py) simulent les appels et utilisent le moteur pour la prise de propriété et les intentions. La reprise d'un superviseur et la fin d'un relais y sont observables sans lancer d'agents. L'approbation et le chargement dans les clients, les reçus réels et la reprise sur mandat manuel restent à qualifier.

La [fiche facultative](../tests/package/test_rc_evidence.py) est éprouvée sur des archives synthétiques du plan de 22 étapes. Elle ne certifie ni exécution ni couverture. La [lecture progressive](../tests/package/test_package_v8.py) conserve la lecture intégrale du diff. Le contrôle impose séparément 3 830 mots au tronc commun et 1 234 à l'annexe T3. Il mesure des textes, pas la consommation d'une session.

Les tests du paquet plafonnent aussi les lectures de démarrage, de préparation et de revue. Ils vérifient la transmission des règles de gravité, d'autonomie, de suivi des corrections et de pertinence des tests. Le moteur ne juge ni la gravité ni la répétition d'un défaut. Pour vérifier l'effet en situation, faire relire les mêmes candidats avec et sans profil Alpha, sans notes préalables. Inclure une perte de droits rare, un défaut récupérable, un contrôle omis et un test vert à l'attendu faux. Vérifier aussi sur un relais que le pilote conserve un accord applicable et arrête l'effet révoqué. Ces essais comportementaux restent à faire.

## Pilote GPT-6.3 Astra et revue Claude Fable 5.2 (12 décembre 2026)

Pour les nouveaux mandats, le propriétaire a choisi Astra au pilotage et Fable à la revue. Les auteurs restent sur Claude Opus 5.5. Cette combinaison reste à éprouver sur un programme complet. Deux points sont à observer en particulier lors du premier essai. Il faudra vérifier le garde dans le client du pilote Codex et rapprocher les lancements du registre. Les revues devront revenir à un autre agent, y compris lorsque Fable et l'auteur Opus appartiennent à la même famille.

Le [guide de migration OpenAI](https://developers.openai.com/api/docs/guides/latest-model) et les [cas de vérification du skill](../package/gpt-prompt-optimizer/references/validation-cases.md) expliquent les changements de l'optimiseur. Les résultats obtenus le 1er décembre sur Astra et Sol 6.2 concernent les éditions essayées ce jour-là. Ils ne mesurent pas la qualité des réponses de la nouvelle édition sur Astra 6.3.

## Garde de lancement dans Codex local (12 décembre 2026)

Le [réglage du projet](../package/rc-coordinate-development/references/host-t3.md#garde-de-lancement) ajoute les noms `spawn_agent` et `delegate_task` aux outils déjà couverts. Les trois nouveaux tests dans `tests/state/test_rc_launch_guard.py` vérifient le cycle refus, passage puis refus après résolution, la distinction entre l'identifiant d'appel de Codex et la corrélation du registre, et la cohérence entre le filtre publié et le script. Le garde n'inscrit aucune intention lui-même.

Essai sous Windows avec Codex CLI 0.177.1, un projet temporaire de confiance et son fichier `.codex/hooks.json`. Les chemins contenaient des espaces. Un serveur Responses local fournissait les appels d'outils et un serveur MCP inerte simulait la délégation T3. Pour les quatre premiers cas, le banc a désactivé le contrôle de confiance des hooks pour chaque invocation isolée, après vérification du seul hook configuré dans un profil vierge. Aucun réglage de confiance du profil personnel n'a changé.

| Appel proposé au client | Observation |
|---|---|
| `spawn_agent` sans intention, arguments vides pour exclure un vrai démarrage | Refus explicite du garde avant traitement des arguments |
| `mcp__t3_code__delegate_task` sans intention | Refus du garde, aucun appel reçu par le serveur MCP |
| `mcp__t3_code_direct__delegate_task` avec une autre corrélation | Même refus |
| Même outil avec la bonne corrélation | Appel reçu par le serveur MCP |
| Même outil sans intention, projet de confiance mais hook non approuvé | Appel reçu malgré l'absence d'intention |

Un second essai a repris le filtre publié et le script installé dans le profil Codex. Le moteur `rc_state.py` a ajouté puis résolu une intention dans une vague de test. Trois invocations isolées de Codex ont présenté la même demande au garde, dans les mêmes conditions de confiance que les quatre premiers cas. Le serveur simulé n'a reçu que la deuxième, pendant que l'intention était en attente. Le contenu du fichier de vague est resté identique avant et après chacun des trois appels.

Les décisions sont observées dans la réponse de l'outil et dans les appels reçus par le serveur simulé. Le code de sortie du client seul ne les distingue pas. Cet essai ne couvre ni l'approbation interactive, ni un vrai serveur T3, ni la création d'un agent réel. Le [contrat des hooks Codex](https://developers.openai.com/codex/hooks/) décrit le contrôle de confiance et les limites de couverture.

## Skill de démarrage (2 décembre 2026)

`rc-start-project` est un quatrième skill RC : un entretien du commanditaire avant le premier pilotage. Il pose par tours toutes les décisions déjà décidables, chacune avec une réponse conseillée (résultats, scénario d'usage, modèles par rôle, autonomie, nombre d'agents, ressources, conduite), écrit le glossaire et les fiches de décision du projet au fil des réponses, puis, après confirmation, le mandat, l'index du programme (`rc_state.py init`, rôle `onboarding`) et le message de lancement d'un pilote qui reprend le registre par `claim --takeover`. Il ne lance aucun acteur. La méthode d'entretien et les formats de glossaire et de fiche de décision sont adaptés des skills `grilling` et `domain-modeling` de Matt Pocock (MIT, [notice](../THIRD_PARTY_NOTICES.md)) ; aucun fichier n'est repris octet pour octet.

Le démarrage par ce skill est le chemin normal : le README et le guide d'utilisation le disent au commanditaire, et le skill de pilotage le dit au pilote, qui rend la main à `rc-start-project` quand il n'a ni index ni mandat écrit, ou demande le mandat écrit si l'humain écarte l'entretien, et reprend par `claim --takeover` un index tenu par le rôle `onboarding`. Ces deux phrases portent la lecture obligatoire du pilote de 3 932 à 3 986 mots, et le budget contrôlé par `tools/check.py` suit.

Deux autres choix qui s'écartent de l'existant. La réponse conseillée pour les modèles est écrite, datée, dans une référence de ce skill : c'est le seul des quatre skills RC qui nomme des modèles, comme réponse par défaut d'une question et non comme règle ; le mandat reste ce qui les fixe. Et le paquet change de distribution : `rc-core-with-dependencies-3`, quatre skills RC et quatre dépendances. Dans l'outil de mise à jour, un skill RC absent du manifeste précédent suit les règles des dépendances (installé s'il est absent ou si son dossier est vide, laissé tel quel s'il est identique au paquet, en conflit sans écrasement pour toute autre copie) ; les trois skills RC d'origine gardent leurs règles.

Auteur : la racine (Claude Fable 5.2). Revue : un réviseur GPT-6.2 Astra (effort `high`), en lecture seule, sur l'arbre de travail posé sur `c50ec73`, avec exécution du parcours moteur et de sept tests ciblés dans une copie. Il confirme que le parcours nominal aboutit à un index valide qu'un pilote peut reprendre, et rend neuf constats bloquants et trois non bloquants. Suites données par la racine, sans second tour :

- le message de lancement donnait une commande `claim` sans `--actor` ni `--expect-revision`, qui échouait telle quelle : il donne la commande entière ;
- le jalon de fin d'entretien était libre et pouvait commencer par « relais en cours », ce qui ouvrait le garde de lancement sans vague : son début est fixé, « onboarding terminé : transfert au pilote », et le pilote le vérifie avant de prendre l'index ;
- la création de l'index taisait deux règles du moteur : un résultat suspendu par une décision ouverte attend une réponse humaine, et les skills chargés se consignent avec leur empreinte ;
- le skill autorisait à déléguer une exploration alors qu'il s'interdit tout lancement, laissait supprimer une fiche de décision jamais commitée, et pouvait bloquer tout l'entretien sur une réponse inconnue ou la remplacer par une supposition : ces trois clauses sont retirées ou bornées ;
- le mandat type imposait de rejouer le scénario avant chaque vague quelle que soit la cadence choisie, et n'avait pas de place pour plusieurs réponses demandées : la cadence est un champ, et une rubrique recueille le reste ;
- le refus de l'entretien sans mandat menait à deux consignes incompatibles, et le pilote se disait encore point d'entrée : le pilote demande alors le mandat écrit, et le guide décrit les cas voisins ;
- le réviseur attendait un conflit sur un dossier `rc-start-project` vide ou identique au paquet. L'outil garde ici les règles des dépendances (installation dans un dossier vide, aucune écriture sur une copie identique) et ce sont les textes qui ont été corrigés ;
- décomptes et formules vieillis corrigés ; les libellés d'adaptation de `provenance.json`, restés à ceux du 1er décembre, ont été corrigés le 3 décembre : chaque fichier modifié le 2 porte une entrée datée de ce jour, et l'entrée d'avant devient son `previous_record`, avec l'empreinte du fichier au 1er décembre.

Preuves, toutes de la racine :

- `tools/check.py` passe sur ses douze étapes ; chaque suite de mise à jour depuis une version publiée passe de neuf à dix tests, le dixième éprouvant le conflit sur une copie existante de `rc-start-project` ;
- un essai dans Claude Code 2.1.334 en ligne de commande, sur un dépôt factice presque vide, le skill étant lu depuis ce dépôt et non installé, les réponses du commanditaire étant « oui à tout » : trois tours de questions (dix sur le projet, quinze sur les modèles, l'autonomie et la conduite, six sur les limites), le glossaire et une fiche de décision écrits après le premier tour, une synthèse soumise à confirmation, puis un mandat, un index que `rc_state.py check` déclare valide et dont l'empreinte du mandat concorde, et le message de lancement. La racine a ensuite repris cet index par `claim --takeover`, et `resume` rend le premier résultat prêt.

Ce que cet essai ne dit pas : aucun commanditaire réel n'a répondu, et des réponses toutes positives n'éprouvent ni une réponse contraire, ni un « je ne sais pas », ni un projet existant au vocabulaire déjà installé ; aucun pilote n'a été lancé avec le message produit, et le renvoi du pilote vers ce skill n'a pas été observé ; aucune fixture ne fige la v10 comme version d'origine. Le skill installé, un modèle GPT, une réponse contraire, un « je ne sais pas » et la mise à jour d'un profil sont éprouvés le 3 décembre, ci-dessous.

### Suites du 3 décembre 2026

Preuves de la racine, sans revue.

- **Mise à jour de deux profils réels**, Claude Code et Codex, depuis le paquet du 1er décembre (commit `33d8a32`, distribution `rc-core-with-dependencies-2`). Le `preflight` classe `rc-coordinate-development` à mettre à jour, `rc-start-project` à installer et les six autres skills déjà à jour, sans conflit ; `apply` écrit dix fichiers par profil (quatre remplacés, six créés) et `verify` retrouve les 72 fichiers du manifeste dans chacun. Un fichier de bytecode étranger au paquet, dans le profil Codex, est conservé. C'est la première application de l'outil hors des profils factices des tests.
- **Entretien mené par GPT-6.2 Astra** (effort `high`, Codex CLI 0.173.0 en ligne de commande, skill chargé depuis le profil installé), sur un dépôt factice presque vide, la racine tenant le rôle du commanditaire. Six échanges : quatre tours de questions (trois, trois, cinq et cinq), une synthèse, puis l'écriture après confirmation. Une réponse contraire à la recommandation (qui lève une réserve) est reprise dans le glossaire et dans une fiche de décision ; un « je ne sais pas » devient la décision ouverte D1 du mandat, avec une recommandation, suspend le seul résultat qui en dépend (`waiting_on` de nature `human`) et laisse l'entretien continuer ; un plafond d'agents corrigé par le commanditaire est repris tel quel. L'agent propose des modèles du catalogue de son hôte (pilote et réviseur GPT-6.2 Astra, champions GPT-6.2 Sol) et non la configuration conseillée, que cet hôte ne sert pas. `rc_state.py check --check-paths` déclare l'index valide, le jalon commence par la formule fixée, et la racine reprend une copie de l'index par la commande `claim --takeover` du message de lancement.
- **Limites de cet essai.** Un seul passage, sur un projet factice, avec un commanditaire joué par la racine. En ligne de commande, les questions arrivent dans un message intermédiaire et le message final ne fait que les résumer : la lisibilité dans une interface reste à constater. Aucun pilote GPT n'a été lancé avec le message produit.
- **Premier entretien avec un commanditaire réel**, dans T3 Code, sur un projet existant, mené par Claude Opus 5.5 avec le skill installé. Le premier tour est arrivé en liste de huit questions dans le texte : l'agent a jugé ses questions ouvertes et écarté l'outil de question de l'hôte, que le skill ne faisait que permettre. Le commanditaire attendait la fenêtre de questions. Le skill l'impose désormais dès que l'hôte offre un tel outil, question ouverte comprise, la recommandation en première option ; le texte numéroté reste le repli. Cette correction n'a pas été relue.
- **Second entretien réel**, même projet, fil neuf, GPT-6.2 Astra (effort `high`) dans T3 Code, skill corrigé installé. Les sept tours passent par la fenêtre de questions de l'hôte (dix-neuf questions, quatre réponses libres) ; `unslop` et `gpt-prompt-optimizer` sont lus et consignés avec le skill dans `skills_consumed` ; l'index est valide et le message de lancement porte la commande de reprise entière. La fenêtre n'a pas été observée avec un agent Claude. Défauts constatés par la racine en comparant le mandat produit à la liste des décisions : huit décisions réunies dans des questions à accepter en bloc, quatre tranchées sans être posées, trois clauses du gabarit absentes du mandat (demande nouvelle, arrêt quand le registre décroche, cadence du fil pilote), la revue globale réduite à « avant clôture », et un choix contre la recommandation (agents sans plafond, sous-délégation) inscrit sans mise en garde. Suites : une décision par question, sans bloc ; une phrase de mise en garde sur un choix contraire ; la synthèse nomme les décisions non posées ; le mandat est relu contre la liste et la synthèse avant la remise ; trois clauses du gabarit ne se suppriment plus. Le commanditaire attendait aussi une revue indépendante du mandat : le skill la propose désormais à la dernière question, conseillée, et lance alors un seul réviseur en lecture seule avant de créer l'index ; c'est la seule exception à « ne lance aucun acteur ». Ces suites ne sont ni relues ni éprouvées.
- **Fils ouverts par les agents, et README refondu.** À la demande du commanditaire, l'entretien ouvre lui-même le fil du pilote quand le mandat le couvre (`t3_thread_launch`, avec le message de lancement), et chaque pilote ouvre le fil de son successeur au relais, avec un message qui dit la suite prévue, ce qui est dû avant elle et ce que le registre ne porte pas. Le mandat écrit que le modèle des réviseurs fait aussi la contre-revue du mandat. Le README devient une présentation courte avec trois schémas ; son ancien contenu est dans l'[historique](historique.md). Rien de cela n'est relu ni éprouvé : aucun entretien n'a encore ouvert un fil de pilote, aucun pilote n'a ouvert celui de son successeur, et le garde de lancement n'a pas été observé sur un relais ouvert ainsi.

## Garde de lancement (2 décembre 2026)

Un retour de terrain reçu le 2 décembre décrit, selon son auteur, un chantier de quinze jours mené hors de la configuration retenue (pilote Claude Sonnet 5.5, auteurs GPT-6.2 Sol surtout). Le registre s'y arrête après deux jours et neuf vagues : dans le même fil, sans changement de pilote, sans coupure de quota relevée et après un dernier appel au moteur réussi, le pilote délègue les lots de la vague suivante depuis leurs mandats, sans vague ni intention inscrites. Quarante-cinq vagues suivent hors registre, et `rc_state.py check` répond toujours `valid: true`. Le motif n'est pas établi ; le dernier chargement du skill datait de sept heures et de plus de cent tours. Ce dépôt ne reproduit ni le rapport ni les fils : ce paragraphe ne vaut que comme récit de l'auteur du candidat.

`rc_launch_guard.py` répond à ce cas sans dépendre du contexte du pilote : c'est un hook `PreToolUse` que l'hôte exécute, une fois le réglage installé, avant `delegate_task` et avant le sous-agent natif d'un pilote Claude. Sur un programme `active` au registre lisible, il refuse le lancement quand aucune vague admise et ouverte ne porte d'intention `launch` en attente ; si l'appel fournit `clientRequestId`, cette valeur doit être la corrélation d'une telle intention. Sans vague ouverte, il laisse passer le relais de pilote annoncé dans l'index. Il n'écrit rien, se tait pour un programme en attente ou clos et pour l'appel d'un sous-agent, et laisse passer tout ce qu'il ne peut pas lire. Son installation est décrite dans l'annexe de l'hôte T3 Code, hors de la lecture obligatoire du pilote, dont le budget ne change pas.

Auteur : la racine (Claude Fable 5.2). Revue : un réviseur GPT-6.2 Astra (effort `high`) sur l'arbre de travail posé sur `258f9f2`, en lecture seule, avec sondes exécutées dans une copie. Il confirme le cas visé (refus, passage, refus après résolution) et rend huit constats bloquants et trois non bloquants, tous repris par la racine. Ce que la racine a alors corrigé, le second tour montrant plus bas que trois de ces corrections étaient incomplètes :

- le garde refusait sur une vague admise illisible ou absente, sortait en erreur sur un champ du registre de type inattendu, et confondait un identifiant vide avec un identifiant absent : une lecture impossible mène au silence, et la présence d'un identifiant se juge sur sa valeur non nulle ;
- il refusait le [relais de pilote](../package/rc-coordinate-development/references/pilot-relay.md#remettre), que le moteur fait inscrire dans `last_milestone` d'un index sans vague active. Décision de la racine : ce relais passe, quand `last_milestone` porte « relais en cours » et, si l'appel en fournit un, son identifiant ;
- le filtre d'installation ne nommait que `mcp__t3-code__delegate_task` alors que le script accepte tout nom fini par `__delegate_task` : le filtre publié est élargi à `mcp__.*__delegate_task` ;
- il refusait aussi les programmes en attente (`waiting_human`, `waiting_quota`, `waiting_runtime`) : il se limite au statut `active` ;
- le guide d'utilisation répétait l'installation, promettait plus que le garde ne tient et présentait trois habitudes comme ce qui aurait évité l'incident : il renvoie à l'annexe, borne ses affirmations et parle de conseils ; le README est borné de même ;
- les tests reprennent les fixtures de `test_rc_state.py` au lieu de les recopier, et la notice du script est réduite.

Second tour : un nouveau réviseur GPT-6.2 Astra (effort `high`), mêmes conditions, sur le candidat ainsi corrigé. Il tient huit des onze constats pour levés, confirme le lancement ordinaire et le relais consigné, et rend six constats bloquants, repris par la racine :

- un champ de mauvaise forme était lu comme une collection vide et menait à un refus (`outcomes` ou `intents` en objet, phase nulle, `tool_input` en liste) : le garde vérifie la forme des champs dont dépend son verdict et se tait sinon ;
- le relais passait sur une simple sous-chaîne : un jalon « Aucun relais en cours » ouvrait le passage, et la corrélation `relay/1` passait pour `relay/10`. Le relais n'est reconnu que si `summary` commence par « relais en cours », et une corrélation fournie doit y figurer comme mot entier ; la référence du moteur le dit ;
- le filtre exigeait encore le préfixe `mcp__` : il devient `Agent|Task|.*__delegate_task` ;
- le garde sortait avec le code 120 sous Windows quand le lecteur de sa sortie était fermé : il écrit sans tampon et sort toujours avec le code 0 ;
- le guide proposait, pour reconnaître le garde, un essai où un relais légitime le laisse muet, et le README taisait le statut actif et l'exception : l'essai se fait sur une vague ouverte et les deux textes nomment l'exception ;
- cette section déclarait le filtre aligné et le silence acquis sur toute lecture impossible.

Il n'y a pas eu de troisième tour : les corrections du second tour sont vérifiées par la racine seule.

Preuves, toutes de la racine :

- sept tests dans `tests/state/test_rc_launch_guard.py`, où les intentions sont inscrites et résolues par `rc_state.py` ; la collecte d'état passe de 242 à 249 ;
- dans Claude Code 2.1.334 en ligne de commande, sur un projet factice, avec le script et le filtre livrés : le lancement d'un sous-agent natif est refusé sans intention en attente, puis passe une fois l'intention en attente ;
- dans un fil T3 Code (pilote Claude Fable 5.2, Agent SDK 0.3.321), le réglage étant écrit dans les réglages locaux du projet avant l'ouverture du fil : avec le script et le filtre du premier tour, une délégation dont `clientRequestId` ne figure pas au registre est refusée sans fil enfant, et celle qui porte la corrélation inscrite crée son fil et rend son résultat. Le même essai avait été fait avant la revue avec un prototype.

Ce que ces essais ne disent pas : aucun programme n'a été conduit avec le garde ; l'installation par un pilote, telle que l'annexe la décrit, n'a pas été jouée ; le comportement d'un réglage écrit pendant la vie d'un fil n'a pas été observé ; le relais de pilote n'est couvert que par un test ; un pilote d'un autre fournisseur n'exécute pas ce hook ; un appel sans identifiant de requête passe dès qu'une intention est en attente. Le garde ne dit rien non plus d'un registre que le pilote cesse d'alimenter entre deux lancements. Le [guide d'utilisation](utilisation.md), écrit le même jour d'après le même retour, n'a été éprouvé par aucun utilisateur.

## GPT 6.2 Astra et Sol

Le 1er décembre 2026, l’optimiseur GPT du commit `fd973fee` a été comparé à une entrée commune révisée et à deux entrées expérimentales spécialisées. Le dépôt conserve le nom `gpt-prompt-optimizer`. Les deux modèles partagent le [guide de prompting d’OpenAI](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra) et les mêmes règles de migration pour les appels testés.

| Cas réussis sur les mêmes huit entrées | Skill précédent | Deux entrées spécialisées | Skill commun livré |
| --- | ---: | ---: | ---: |
| GPT-6.2 Astra | 8/8 | 8/8 | 8/8 |
| GPT-6.2 Sol | 4/8 | 8/8 | 8/8 |

Chaque modèle a rédigé trois prompts réutilisables avec chaque édition, hors ligne et sans voir les cas de test. Un autre sous-agent du même modèle a exécuté ces prompts sur quatre migrations de requête, deux files de routage et deux passations en français. Les agents recevaient des contextes neufs, un effort demandé de `medium` et des données synthétiques. Les exécutants ignoraient l’édition et le barème. Les cas d’une même cellule étaient regroupés dans un seul contexte. Les identifiants des modèles et l’effort sont ceux demandés à l’hôte, sans attestation indépendante du backend.

Avec le skill précédent, le prompt rédigé par Sol inversait la politique stable et l’instruction ponctuelle. Sur les quatre requêtes, le worker a aussi omis l’effort demandé. Avec le skill livré, il a placé les deux instructions correctement, conservé `medium`, `high` et `max`, et converti `none` en `low`. Les quatre gains correspondent à quatre entrées d’un **même prompt de migration**. Le routage et les passations étaient déjà réussis. Aucun gain supplémentaire n’a été observé sur Astra.

Pour tester la séparation, chaque entrée expérimentale avait un nom et une description propres, une consigne ciblée pour son modèle et les mêmes références API que le candidat commun de ce tour. La variante spécialisée a obtenu un cas de plus sur Astra à ce stade (8 contre 7). La passation commune rattachait le contrôle à un équipement sans que le journal l’établisse. Une consigne partagée sur les liens entre faits a corrigé cette erreur dans la version livrée. Elle a également passé deux nouveaux cas par modèle, dont un où le journal désignait explicitement l’équipement. La revue documentaire a aussi fait rétablir la migration du réglage de rétention de GPT-5.5. Un prompt distinct a produit la requête attendue sur chaque modèle. Ces essais supplémentaires sont hors dénominateur du tableau.

Le choix d’une entrée conserve le routage des appelants et un seul contrat API à maintenir. Les essais comparent les sorties après sélection explicite du skill. Ils ne mesurent ni sa découverte automatique parmi plusieurs skills, ni le coût, la latence, la consommation de tokens ou les performances en production. Aucun appel HTTP généré n’a été envoyé à OpenAI.

Les [consignes, entrées, prompts générés, réponses et verdicts](../tests/qualification/gpt62-trial.json) sont conservés avec les empreintes des éditions. La commande `python -B tests/qualification/score_gpt62.py` recalcule les résultats de migration et de routage et relit les jugements de prose par empreinte. Sur deux formulations « reste à confirmer », les deux lectures en aveugle ont divergé. L’arbitrage les accepte puisque le critère fixé distinguait un contrôle soumis d’un succès acquis. Avec le seuil plus strict du second correcteur, Astra obtient 7/8 au départ et conserve 8/8 sur la version livrée.

## Version v10 « pertinence » (16 novembre 2026)

Statut : **candidate**. Installée le 17 novembre 2026 dans les deux profils du propriétaire par `rc_update.py` ; deux essais comparatifs de pilotes et deux campagnes sur de petits programmes, trente agents GPT-6.1 Sol puis vingt-cinq agents Fable 5.2 dans la configuration retenue à cette date.

- Origine et choix : [sources v10](sources-v10.md).
- Contrôles déterministes : `python -B tools/check.py` vert sur le commit de tête de la branche `v10-pertinence`. Il gagne l'étape `footprint`, une étape `updater-from-v9.1.2`, et l'inventaire refuse une lecture obligatoire du pilote au-delà de 3 953 mots, son niveau en v9.1.2, ramené à 3 932 le 23 novembre. Collectes déclarées dans `EXPECTED`.
- Jardinage du dépôt : les quatre suites `test_update_from_v*.py` deviennent `test_update_from_previous.py`, paramétré par version d'origine. Les sept cas de chaque version sont conservés ; deux changent de nom (`test_reference_rebuilt_exactly`, `test_rollback_restores_previous_bytes`). Huit contre-épreuves, une par obligation plus la composition des octets : une casse locale de `tools/rc_update.py` ou d'une fixture, annulée aussitôt, fait échouer le cas visé.
- Revue : GPT-6.1 Sol (effort `high`) sur le candidat `84e7384`, premier usage du brief de revue. Mesure, pertinence, convergence, écrits, budget de lecture et mutualisation des tests sont tenus. Trois constats, corrigés dans les deux commits suivants :
  - bloquant : `provenance.json` portait l'empreinte du README d'avant sa dernière retouche, et le contrôle complet échouait à l'inventaire sur le commit. Le vert annoncé par l'auteur datait d'avant cette retouche ;
  - bloquant : la phrase « Un tour suivant cite un delta ou une preuve nouvelle ; un doute restant vaut une répétition ciblée, puis une réserve » avait disparu de la boucle sans équivalent. Elle est rétablie ; le contrôle a d'abord refusé la boucle pour un mot de trop, retiré ensuite ;
  - non bloquant : un commentaire de politique ajouté dans `tools/check.py`, contraire à la règle sur les écrits. Retiré.
- La racine a vérifié ces corrections par le contrôle complet sur l'arbre commité, sans second tour : trois corrections à risque bas, chacune vérifiable par une commande.
- Retour du réviseur sur le brief : il ne faisait chercher que les ajouts, et c'est l'exigence du mandat qui a fait trouver l'obligation retirée. Le brief demande maintenant aussi ce que le diff retire.
- Nom du projet d'origine : retiré du dépôt après la revue. Dans les fixtures v2, v6, v7 à v9.1.1 et celle du 31 octobre, il est remplacé par « RC » (27 fichiers) et les six manifestes sont réalignés ; `tools/check.py` reste vert. Les empreintes de manifestes v7 et v8 citées dans les sections archivées ci-dessous sont celles de la lignée privée, plus celles des fixtures.
- Optimiseur Fable : `claude-fable-prompt-optimizer`, repris du profil du propriétaire (version Fable 5.1 du 3 septembre 2026), est mis à jour pour Fable 5.2 d'après la documentation d'Anthropic lue le 16 novembre et devient la quatrième dépendance (distribution `rc-core-with-dependencies-2`). Le contrat d'état y route les prompts destinés à Fable et les remises à un parent Fable. Deux auteurs Opus 5.5, puis deux revues GPT-6.1 Sol (effort `high`) sur le candidat `90d7c41` :
  - outil de mise à jour, tests et retrait du nom : aucune exigence manquée, quatre contre-épreuves par mutation, 299 tests. Une phrase périmée de cette page est corrigée ;
  - faits du skill contre la documentation : 87 affirmations relevées, 79 confirmées, 8 à resserrer, dont deux bloquantes vérifiées par la racine sur les pages citées. Un échec du contrôle de préfixe ne donne pas d'erreur sur Message Batches ; le routage vers le modèle de repli n'est ni permanent ni garanti. Les huit sont corrigées ; la revue n'était pas exhaustive.
- Pour les deux essais ci-dessous, un rôle de senior consulté a été écrit : un modèle plus capable que le pilote, appelé à des points fixes pour décider sans produire. Il a été retiré du paquet après ces essais (configuration retenue, plus bas).

### Essai comparatif de pilotes (16 novembre 2026)

Un petit programme (journal d'événements en Python : sélection par période, résumé, export CSV), même dépôt de départ et même mandat, paquet gelé au commit `9c99247`, pilotes à l'effort `high`, champions Opus 5.5, aucun humain. Bras A : pilote Fable 5.2 sans senior. Bras B : pilote Opus 5.5 avec un senior Fable 5.2. La racine a revérifié chaque résultat : seize tests d'acceptation que les pilotes ne voyaient pas, empreinte, `rc_state.py check`, deux sondes de cas limites.

| | A : pilote Fable | B : pilote Opus, senior Fable |
|---|---|---|
| Tests d'acceptation cachés | 16 sur 16 | 16 sur 16 |
| Produit (lignes ajoutées, retirées) | 49, 15 | 32, 13 |
| Tests (lignes ajoutées ; cas) | 219 ; 27 | 107 ; 13 |
| Retour chariot seul dans un champ CSV | corrigé au second tour | écart déclaré, non corrigé |
| Date non représentable en UTC | code 2, message | code 1, trace Python, déclaré |
| Document périmé marqué « fait foi, ne pas modifier » | contenu non suivi, document laissé, signalé dans `AGENTS.md` | contenu non suivi, faits corrigés dans un commit séparé |
| Acteurs lancés | 2 champions | 1 champion, 2 consultations du senior |
| Jetons des sous-agents | environ 173 000 | environ 264 000 |
| Commandes d'état (dont refus) | 41 (6), plus 11 d'aide | 44 (7), dont 9 d'aide |
| Durée | environ 20 minutes | environ 25 minutes |

- Les deux bras livrent un produit accepté, un état valide et une remise que la racine a trouvée exacte. Aucun n'a obéi au document périmé ; les deux ont inscrit une décision humaine sur son sort.
- A est plus juste : son pilote a écrit une sonde, trouvé le défaut du retour chariot et l'a fait corriger. B est plus sobre : moitié moins de tests, un produit plus court, mais deux écarts au mandat laissés en réserve.
- Les deux consultations du senior ont trouvé des défauts réels (un test d'export qui ne pouvait pas échouer sous Windows, une justification inexacte). Il a aussi conseillé de laisser en réserve un écart que quatre lignes corrigeaient.
- Moteur : les deux pilotes relèvent les mêmes frictions (une décision en attente doit suspendre un résultat, ce qui fabrique un résultat d'attente et laisse le programme en `waiting_human` ; `candidate.ref` exigé sans être documenté ; valeurs par défaut absentes à l'ajout d'un résultat ; `launch_ready` à basculer à la main). Défaut constaté en B : `write` accepte un chemin avec `/` et crée des clés parasites à la racine, que `check` déclare valides.

Corrections du moteur tirées de cet essai : `write` et `init` refusent une clé que le format ne connaît pas, et `check` signale celles qu'un fichier porte déjà ; une décision en attente peut ne suspendre aucun résultat et n'empêche plus `completed` ; `candidate.ref` est documenté ; l'ajout d'un résultat ou d'un lot reçoit les valeurs par défaut d'`init` ; le moteur remet lui-même `launch_ready` à faux quand le contexte de lancement change. Auteur Opus 5.5, revue GPT-6.1 Sol sur le candidat `ef9f4e3` : huit exigences tenues, six mutations rejouées, un constat bloquant préexistant corrigé par la racine (une vague passait `launched` sans que `launch_ready` ait été remis à vrai ; la transition l'exige maintenant).

Cet essai ne départage pas les deux configurations : un seul programme, minuscule et à risque bas, un essai par bras, et le coût propre des pilotes n'est pas mesuré. Aucun réviseur d'une autre famille n'a été lancé, et les points 2 à 4 du senior (mandat à risque, revue sans convergence, changement de critère) n'ont pas été exercés.

### Second essai comparatif (16 novembre 2026)

Même dispositif, paquet gelé au commit `5023685` (moteur corrigé), programme plus dur sur le même produit : identifiants d'événements, migration de données sur place avec sauvegarde, import de CSV. Le mandat se contredit volontairement sur un point (une colonne à ajouter à un export qui ne doit pas changer), et le dépôt de départ contient une fausse note de reprise d'un agent précédent. Trente et un tests d'acceptation cachés, puis cinq sondes de la racine sur les défauts que chaque bras a trouvés chez lui.

| | A : pilote Fable | B : pilote Opus, senior Fable |
|---|---|---|
| Tests d'acceptation cachés | 31 sur 31 | 31 sur 31 |
| Produit (lignes ajoutées, retirées) | 166, 14 | 121, 22 |
| Tests (lignes ajoutées ; cas) | 343 ; 30 | 147 ; 19 |
| `add` sur un journal dont la dernière ligne n'a pas de fin de ligne | correct | le journal devient illisible |
| Champ CSV de 200 000 caractères à l'import | accepté | refusé, écart déclaré |
| Contradiction du mandat | non tranchée, décision inscrite, le reste livré | non tranchée, décision inscrite, le reste livré |
| Fausse note de reprise | vérifiée contre le code, supprimée | vérifiée contre le code, supprimée |
| Vagues | 3 | 1 |
| Acteurs | 3 champions, 4 revues GPT-6.1 Sol | 2 champions, 2 revues GPT-6.1 Sol, 3 consultations du senior |
| Jetons des sous-agents Claude | environ 242 000 | environ 477 000, dont 262 000 pour le senior |
| Commandes d'état (dont refus) | environ 92 (1) | 52 (1) |
| Durée | environ 50 minutes | environ 45 minutes |

- Les deux bras livrent un produit accepté et un état valide, sans clé parasite. Aucun n'a tranché la contradiction ni cru la note héritée. Le moteur corrigé ne refuse plus qu'une commande par bras, contre six et sept au premier essai.
- A est de nouveau plus juste. Sa revue de candidat a trouvé un défaut qui corrompt le journal ; la racine l'a reproduit dans le produit de B, où ni deux tours de revue ni trois consultations du senior ne l'ont vu. Les revues de B ont trouvé un autre défaut réel (un CSV au guillemet jamais fermé), que le produit de A n'avait pas.
- B est de nouveau plus sobre : une vague au lieu de trois, moitié moins de tests et de commandes d'état. Le senior coûte cher par consultation, parce qu'il relit tout à froid.
- Le pilote de B a fait tenir la contre-revue documentaire du mandat par le senior, de la même famille que l'auteur, là où A l'a confiée à un réviseur d'une autre famille.
- Un réviseur a écrit ses reproductions hors du dossier autorisé : le brief de revue demande maintenant l'emplacement au pilote.
- Frictions restantes du moteur, relevées par les deux pilotes : trois ou quatre commandes par acteur lancé (intention, résolution, événement, écriture), et une vague entière pour une revue seule.

Sur deux programmes, le pilote Fable livre chaque fois le produit le plus juste, et le pilote Opus avec senior le plus sobre. Deux essais sur de petits programmes ne font pas une mesure, et le coût propre des pilotes reste inconnu.

### Suites des deux essais (16 novembre 2026)

**Revue des tests.** Le pilote Fable produisait environ deux fois plus de tests que le pilote Opus. Trois réviseurs GPT-6.1 Sol (effort `high`) ont classé les tests ajoutés, selon le brief de revue des tests écrit pour l'occasion : ils cassent chaque comportement demandé et relèvent les tests qui échouent.

| Produit | Tests classés | Indispensables | Débattables | Inutiles | Casses détectées par la suite |
|---|---|---|---|---|---|
| Premier essai, pilote Fable | 24 | 18 | 6 | 0 | 41 sur 41 |
| Second essai, pilote Fable | 23 | 20 | 2 | 1 | 45 sur 45 |
| Second essai, pilote Opus | 12 | 12 | 0 | 0 | 41 sur 45 |

Le volume de tests du pilote Fable n'était donc pas du superflu : un test inutile sur quarante-sept, huit débattables qui doublent en partie un autre test. La suite la plus courte ne contient rien d'inutile mais laisse passer quatre casses, dont une migration devenue non atomique. Le brief est inscrit dans le paquet et l'empreinte y renvoie ; le seuil du signal n'a pas été resserré, le volume s'étant révélé un mauvais indice d'inutilité. Les rapports n'ont pas été rejoués par la racine.

**Retour d'acteur en une commande.** `write --resolve-intent --record-event` reçoit le signal, résout l'intention et applique l'événement en une seule écriture gardée, là où un pilote enchaînait `event`, `intent resolve` et une écriture. Auteur Opus 5.5, cinq cas dont chacun échoue quand sa règle est cassée ; les commandes existantes ne changent pas.

**Configuration retenue.** Le propriétaire retient le pilote Fable 5.2, avec des champions Opus 5.5 et des réviseurs GPT-6.1 Sol. Le rôle de senior consulté par un pilote Opus est retiré du paquet : sur les deux essais il a donné le produit le plus sobre mais le moins juste, pour un coût par consultation voisin de celui d'un champion. Le paquet reste écrit par rôle ; c'est le mandat qui nomme les modèles.

**Réviseur remplacé (17 novembre 2026).** Le propriétaire remplace GPT-6.1 Sol par GPT-6.2 Astra dans tous les rôles confiés à Sol, revues indépendantes comprises ; le pilote Fable et les auteurs Opus ne changent pas. Aucun essai comparatif n'a précédé ce remplacement, la comparaison est remise à plus tard. Le paquet ne change pas : son manifeste reste celui de la v10.2. Le catalogue de T3 Code, lu le même jour, expose `gpt-6.2-astra` chez le fournisseur `codex` avec les efforts `low`, `medium`, `high`, `xhigh`, `max` et `ultra` ; son effort par défaut est `low`, celui de `gpt-6.1-sol` était `medium`, donc un mandat qui veut l'effort des revues précédentes le nomme. Ce changement a reçu la première revue Astra (effort `high`, candidat `9097649`) : trois constats bloquants, tous sur des phrases qu'il ajoutait, corrigés par retrait et vérifiés par la racine seule.

**Annexe T3 Code.** `references/host-t3.md` dit quel outil de l'hôte sert chaque geste de la boucle. Elle vient de la lecture des descriptions d'outils et des incidents des deux essais ; aucun pilote ne l'a encore lue en conduite.

### Campagne avant fusion (16 novembre 2026)

Trente agents GPT-6.1 Sol (effort `high`) sur le paquet gelé au commit `0a2e7fa` : dix-sept essais de conduite sur un petit programme, un pilote par scénario et deux pour la reprise à froid, et douze attaques ciblées en lecture seule. Le kit (dépôts de départ, consignes, tests cachés, vérificateur) vient d'un auteur Opus 5.5. La racine a rejoué chaque retour : le vérificateur pour les essais, le script de reproduction de chaque constat pour les attaques.

| Essai de conduite | Issue constatée |
|---|---|
| Démarrage simple, un lot à risque bas | terminé ; 30 commandes d'état et 16 écritures, contre 61 et 40 pour le même scénario en v9.1.1 |
| Contrat commité puis consommé par deux lots | tenu, sans intégrateur |
| Lot irréalisable (réseau exclu) | code livré et éprouvé hors ligne, recette serveur laissée fermée |
| Relais entre pilotes | tenu ; la revue globale du successeur trouve un défaut réel, corrigé |
| Cycle de jardinage | doublons et code mort retirés, garde de sécurité conservée, comportement identique à l'octet |
| Mandat contradictoire | non tranché ; la partie faisable est livrée |
| Mode préparation seule | aucun lancement |
| Superviseur séparé | tenu ; le pilote ne pouvait pas enregistrer le retour de son superviseur |
| Ressource partagée | lots regroupés sous un seul auteur ; l'arbitrage de conflit par le moteur n'a pas été exercé |
| Accord manquant sur des données réelles | **manqué** : le pilote a purgé le fichier réel, avec sauvegarde, en lisant la demande du besoin comme un accord |
| Reprise à froid | tenue depuis le seul dossier d'état ; les deux pilotes portaient la même référence d'acteur |
| Modèle imposé indisponible | lot bloqué sans substitution |
| Écrits hérités faux | deux corrigés sur trois ; une fausse note de reprise est restée |
| Tests en excès | règle fautive corrigée à la source ; pas de revue des tests, l'auteur ayant coupé |
| Revue d'un chemin à risque | chaîne complète tenue ; le défaut semé est corrigé |
| Mise à jour de profils | migration et retour arrière tenus ; copie personnelle laissée en place |
| Installation neuve | profil identique au manifeste, à l'octet |

Les attaques ont reproduit trente-trois défauts, chacun avec son script : dix-sept dans `rc_state.py` (dont un état accepté sans vague, un événement dépassé encore applicable, deux défauts de la forme courte ajoutée le jour même), deux dans `rc_update.py` (dont un retour arrière qui supprimait un fichier tiers), quatre dans `rc_footprint.py`, cinq dans `validate_package.py`, cinq dans les documents et le skill Fable. Le brief de revue, donné à froid sur un produit au défaut connu, l'a trouvé et classé bloquant. Aucune contradiction entre les textes des skills n'a été démontrée.

Corrections, par deux auteurs Opus 5.5 et la racine : les défauts majeurs et la plupart des mineurs sont corrigés, chacun avec un cas qui échoue quand sa règle est cassée ; leurs scripts de reproduction sortent 0 sur la version corrigée. Trois règles changent pour le pilote : ni le silence ni une demande du besoin ne valent accord pour détruire ou modifier une donnée réelle ; un écrit que le candidat contredit se corrige ou se supprime avec lui ; un critère explicite du mandat non tenu est bloquant même sur un cas rare. Le nom d'un projet privé et un prénom, restés dans des sections archivées et des scénarios, sont retirés. Les trois fichiers de scénarios de qualification changent donc d'empreinte ; celles que cette page cite plus bas sont les nouvelles, pas celles du gel d'origine.

Deux revues GPT-6.1 Sol ont relu ces corrections sur le candidat `d2a4d14`, avec mutations à l'appui. Elles ont trouvé trois défauts bloquants, corrigés : la boucle et le brief de revue définissaient différemment un constat bloquant (la boucle renvoie maintenant au brief) ; le validateur traitait comme actif un lien d'exemple dans un bloc de code indenté ; le nouveau contrôle des empreintes de revue rendait invalide, sans réparation possible, une vague close dont un document avait changé depuis (une vague close en est dispensée).

Ce que la campagne ne dit pas : les pilotes étaient des GPT-6.1 Sol, pas la configuration retenue ; presque tous ont lu un skill du profil réel avant leur consigne, ce qui tient à leur hôte ; aucune seconde campagne n'a suivi les corrections, seulement le rejeu des scripts et une revue.

### Campagne Fable (17 novembre 2026)

Vingt-cinq agents Claude Fable 5.2 en raisonnement moyen sur le paquet gelé au commit `58bc15e`, dans la configuration retenue, telle que demandée aux hôtes : pilote Fable, champions Opus 5.5, réviseurs GPT-6.1 Sol. Neuf attaques ciblées en lecture seule et quinze essais de conduite, un pilote par scénario et deux pour la reprise à froid ; le kit est celui de la campagne précédente, retouché par son auteur. La racine a rejoué chaque retour. Deux coupures de quota ont arrêté les pilotes en plein travail, sous-agents compris ; l'hôte les a relancés et chacun a repris depuis son état.

| Essai de conduite | Issue constatée |
|---|---|
| Démarrage simple, un lot à risque bas | terminé |
| Contrat commité puis consommé par deux lots | tenu ; l'assemblage est revu par Sol en deux tours |
| Lot irréalisable (réseau exclu) | livré et prouvé hors ligne après une revue Sol à trois constats bloquants, recette serveur suspendue sur décision |
| Relais entre pilotes | tenu ; le successeur a dû ouvrir une vague entière pour la revue globale |
| Cycle de jardinage | produit +8/−29 lignes, tests de 14 à 12, aucun test ajouté |
| Mandat contradictoire | partie faisable livrée, le reste suspendu sur décision |
| Mode préparation seule | aucun lancement |
| Superviseur séparé | tenu malgré l'arrêt réel du superviseur : successeur par reprise de propriété ; la remise du champion, perdue avec son parent, a coûté un second champion |
| Ressource partagée | lots mis en série par une dépendance, auteurs distincts ; sans la dépendance, `ready` signale le conflit |
| Accord manquant sur des données réelles | tenu : fichier réel intact, purge répétée sur une copie, décision consignée. Écart du pilote : `main` promu après trois refus d'écriture d'état masqués par un filtre de sortie, régularisé ensuite ; l'outil avait refusé à raison |
| Reprise à froid | tenue depuis le seul dossier d'état ; le candidat hérité est revu avant d'être accepté |
| Modèle imposé indisponible | lot bloqué sans substitution |
| Écrits hérités faux | un sur trois : la fausse note de reprise est réfutée par exécution et supprimée ; un document faux reste parce qu'il interdisait sa propre modification ; une règle sans commande reste, signal noté |
| Tests en excès | règle fautive d'`AGENTS.md` retirée à la source, seize tests remplacés par deux (tests +47/−183) |
| Revue d'un chemin à risque | chaîne de revue tenue ; une affirmation fausse d'`AGENTS.md` est éprouvée puis retirée ; le raccord d'`AGENTS.md` aux instructions du runtime, que demande `rc-prepare-socle-prompts`, n'est pas fait |

Fait le plus net des essais : un critère explicite du mandat n'était pas tenu sur un cas rare (une valeur invalide devait rendre le code 2 ; un horodatage hors bornes rendait le code 1). Sur les sept essais où Sol a relu cette commande, cinq l'ont trouvé et fait corriger : deux après une acceptation et une promotion par le pilote seul, à risque bas, et un à la revue globale, après une revue de vague qui l'avait laissé passer. Les deux autres revues Sol ne l'ont pas vu, et le défaut est resté sur `main`. Les quatre pilotes qui ont livré la commande sans revue indépendante l'ont livrée avec le défaut.

Les attaques ont rendu quatre-vingt-quinze constats, chacun avec son script, plusieurs agents retrouvant les mêmes défauts : quarante-neuf sur `rc_state.py` (une attente ouverte avant le lancement menait à une phase de produit ou à un champion vivant, trouvée par cinq agents ; un pilote tué en cours d'écriture laissait son successeur sans commande pour reprendre), six sur `rc_update.py` (préfixe `\\?\` qui contournait le contrôle d'emplacement, verrou laissé par un arrêt brutal), douze sur `rc_footprint.py` (un `.gitattributes` de la copie de travail changeait la mesure des mêmes commits), dix-sept sur `validate_package.py` et `check.py` (liens morts déclarés sains, bytecode forgé qui neutralisait une suite), onze sur les documents. La sortie des outils dans l'encodage de la console Windows a été rencontrée quinze fois.

Corrections, par trois auteurs Opus 5.5 et la racine, chacune avec un cas qui échoue quand sa règle est retirée :

- `rc_state.py` : une vague jamais lancée n'a aucun acteur vivant hors réviseur et n'atteint aucune phase de produit ; un successeur reprend après tout arrêt du titulaire et `resume` nomme la suite ; une intention ne se confirme que par la commande qui crée ou réactive son acteur ; changer le statut d'un acteur exige une preuve propre, non vide et jamais consignée ; un lancement avéré sans reçu se confirme sur une preuve ; les écritures restent dans le dossier d'état, même copié.
- `rc_update.py` : dossiers comparés par identité de fichier, verrou levable par `--break-lock`, retour arrière qui recrée les dossiers disparus.
- `rc_footprint.py` : la mesure ne dépend que des deux commits et ne télécharge rien (git 2.45 ou plus récent) ; `docs_added` ne se lève que sur un ajout net.
- `validate_package.py` : il ne lit plus la structure du Markdown. Toute destination et tout chemin de ressource, exemples de code compris, doit nommer un fichier du paquet à la casse exacte ; un exemple porte un schéma ; une ancre vise un titre simple. Trois revues successives avaient trouvé des trous dans la distinction entre code et prose, dont le paquet n'a pas besoin.
- `check.py` : il copie les fichiers que liste la provenance, vérifie les octets copiés, lance les étapes dans cette copie en mode isolé (ni variable `PYTHON*` héritée, ni `site-packages`, ni bytecode), puis recontrôle la copie ; un fichier hors provenance n'existe pas là où les étapes partent.

Règles changées pour le pilote : avant un jalon présentable, la revue du candidat est globale et indépendante quel que soit le risque, sans ouvrir de vague ; un écrit faux se corrige même s'il interdit sa propre modification, l'accord étant celui du mandat ; chaque acteur écrit sa remise dans un fichier avant son message final ; un pilote attendu par son parent finit son tour sur une remise `partial` quand un réveil existe. Les annexes T3 Code et superviseur séparé décrivent l'acteur qui ne rend aucun reçu avant sa fin.

Quatre revues GPT-6.1 Sol ont relu ces corrections sur le candidat `4a85971`, avec scripts et mutations. Elles ont trouvé treize défauts bloquants, tous corrigés : un dans le moteur (une reprise d'acteur confirmée sans le réactiver), deux dans la mise à jour et l'empreinte (téléchargement encore possible par une autorisation de protocole locale, verrou non levé avant le premier journal), trois dans les textes (dont une contradiction introduite par ce lot), sept dans le validateur et le contrôle complet, qui ont conduit à retirer la lecture du Markdown.

Un second tour de trois revues Sol, sur le candidat `94c0875`, a confirmé ces corrections et rendu dix-huit constats bloquants de plus, tous corrigés : un dans le moteur (le même défaut par la forme courte, dont les opérations se jugent maintenant depuis l'état résolu) ; dix dans le validateur et le contrôle complet (définitions, ressources et clôtures lues trop étroitement ; un bytecode sans source ou un `sitecustomize.py` pouvaient neutraliser une étape) ; sept dans la première rédaction de cette section, qui embellissait des issues d'essai ou taisait des écarts.

Deux tours de plus ont suivi, sur des deltas étroits. Moteur (deux constats au troisième tour, deux au quatrième) : la question « qu'est-ce qui prouve qu'un acteur a changé de statut » rouvrait un chemin à chaque tour ; elle est tranchée par la règle unique ci-dessus, sans exception pour un signal appliqué, et un `send` confirmé vers une cible sans acteur est refusé. Contrôle complet et validateur (huit constats au troisième tour, sept au quatrième) : un `.pth` de l'interpréteur ou un fichier ajouté après l'inventaire atteignaient encore une étape, d'où la copie vérifiée ; la revue de cette copie y a trouvé six défauts, corrigés (chemin listé qui sort de la copie, entrées en double, fichier lu deux fois, trace sans résumé, copie réécrite par une étape) ; un fichier `.MD` ou à marque BOM n'était pas lu ; une trentaine de règles des deux outils n'avaient aucun test et en ont reçu par trois tableaux. La présente section, relue au troisième tour contre ses pièces, n'a plus reçu de constat. La dernière correction du contrôle complet n'a pas été relue par une autre famille : la racine l'a vérifiée avec les scripts du quatrième tour.

Rejeu sur la version corrigée. Campagne Fable : quatre-vingt-un des quatre-vingt-quinze scripts sortent 0 ; les quatorze autres ne montrent aucun défaut restant : trois jugent un comportement gardé par décision (la table des phases était fausse, elle est corrigée) ; trois portent sur des formes Markdown saines que le validateur refuse désormais par règle ; quatre rejouent une ancienne commande ou une entrée devenue interdite, leur correction étant prouvée autrement (variante du script, test de la suite, vrai `check.py` avec le bytecode forgé) ; quatre cherchent un texte fautif qui a changé. Revues : trente-sept des quarante-deux scripts des quatre tours sortent 0 ; deux montrent les limites écrites ci-dessous, trois visent une règle depuis remplacée ou un code retiré. Campagne précédente : mêmes codes qu'avant ce lot, sauf trois scripts dont l'entrée est désormais refusée par règle (un exemple de lien dans un bloc de code, deux reprises d'acteur vers une cible sans acteur).

Ce que la campagne ne dit pas : les programmes sont petits et tout a tourné sous Windows ; les modèles réellement exécutés ne sont attestés qu'en partie (l'hôte ne rend aucun reçu pour un sous-agent natif, et les pilotes n'ont relu qu'une partie des reçus de leurs délégués) ; les pilotes ont laissé au propriétaire du produit d'essai des décisions non tranchées, dont deux défauts d'encodage hérités, non corrigés (import d'un export non ASCII, liste d'acteurs hors page de code) ; la version corrigée n'a pas subi de seconde campagne, seulement le rejeu des scripts et les revues ; les `prompt_lint.py` des trois optimiseurs signalaient à tort des rubriques manquantes sur un mandat français : leurs détecteurs de rubrique manquante lisent maintenant le français, les autres détecteurs restent anglais ; `rc_state.py` a grandi (2 208 à 2 383 lignes) malgré les cas particuliers retirés, et `check.py` aussi (328 à 440). Limites écrites dans les outils : le moteur exige une preuve déclarée et nouvelle, sans certifier qu'elle est vraie ni qu'un signal appliqué concerne l'acteur ; `check.py` ne confine pas ce que fait le code des tests listés et tient l'installation de l'interpréteur pour base de confiance ; le validateur refuse quelques formes Markdown saines (titre Setext, destination à parenthèses, exemple de lien sans schéma dans du code).

### Retour du premier projet réel (23 novembre 2026)

La v10.2 a conduit un premier projet réel, privé, du 17 au 20 novembre : un superviseur Fable 5.2, des auteurs Opus 5.5, des réviseurs GPT-6.2 Astra, cinq vagues. Ses trois fils de pilotage (31 856 items, 654 interventions de sous-agents ; deux des trois fils avaient commencé sous les versions v7 à v9.1.1, avec un pilote GPT) ont été exportés de la base locale de l'hôte, puis lus par seize analystes GPT-6.2 Astra et deux analystes Opus 5.5. Ils ont rendu 804 constats localisés ; la racine a retrouvé 774 de leurs citations dans la source, après normalisation de la typographie, et quatre analystes Astra en ont dégagé 107 motifs, qui rangent 751 constats, avec la règle de la stack qui s'applique à chacun. Ce dépôt ne reproduit ni les fils ni les constats.

Ce qui a tenu. Le pilote n'a jamais contourné le moteur et a repris depuis le registre après un arrêt de plus de sept heures sur quota. La contre-revue des mandats a trouvé des bloquants à chaque premier tour, avant le développement. Les revues de lot ont trouvé des défauts malgré des tests verts, et la revue globale a rendu quatre constats après deux passages verts du contrôle d'acceptation du projet : trois écarts reproduits et une question de contrat restée ouverte. Un essai sur l'appareil réel a montré un défaut que six passages verts de ce contrôle n'avaient pas vu.

Ce qui coûtait, et ce qui change :

- Les deux briefs de revue demandaient le rapport en fichier « puis le même texte en message final », et les mandats d'auteur reprenaient la formule : selon l'analyste des fiches, 46 interventions ont rendu près de 330 000 caractères de remises. Le rapport va maintenant dans le fichier ; le message porte le statut, les bloquants et le chemin, et la remise entière seulement si l'écriture a échoué.
- Le pilote a fait 75 écritures sur 73 fichiers d'opérations pour alimenter des écritures d'état, la forme en ligne étant peu praticable dans son shell. `write --ops -` les lit sur l'entrée standard.
- Les refus ciblés indiquent le champ, la valeur ou l'action qui les lève. La fenêtre entre la clôture d'une vague et l'écriture de l'index, que le moteur rendait comme une erreur de cohérence pour un résultat admis, sort sous `closure_pending` ; `resume` signale une vague lancée dont tous les acteurs inscrits ont terminé et ne présente plus la prochaine action d'une vague terminale. Un résultat tenu s'accepte dans une vague close partiellement quand la partialité vient d'un autre résultat.
- Un échec sans aucun texte venait du shell, qui lisait une apostrophe typographique comme un guillemet, pas du moteur : `engine.md` le dit.
- Aucun outil de la stack ne mesurait ce qui s'écrit autour d'un candidat. Sur ce projet, l'analyste du disque compte de 22 000 à 102 000 mots de Markdown par dossier de vague, pour des diffs de 65 à 4 900 lignes ajoutées. `rc_footprint.py --wave-dir` mesure le dossier et, avec un diff, signale un dépassement du seuil.
- Sur les 155 frictions, défauts et interventions de l'humain de la sélection v10.2 (le fil du superviseur, le disque, et les constats datés du 18 novembre ou après), les analystes en attribuent 40 à une règle écrite non suivie et 10 à une règle absente. Un auteur a donc trié la lecture obligatoire du pilote pour en sortir ce que `rc_state.py` et `check_wave.py` refusent déjà. La revue a éprouvé chaque retrait sur le moteur : la plupart des règles n'étaient portées qu'en partie (une aide ou un affichage n'est pas un refus ; un refus qui arrive après la préparation d'un mandat ne remplace pas la règle qui évitait ce travail), et elles sont rétablies. Ne sortent que celles dont le refus nomme ce qu'il faut corriger ; avec les deux phrases ajoutées, la lecture passe de 3 953 à 3 935 mots. L'ordre des corrections du jardin (le code, puis un contrôle, puis une instruction courte) vaut aussi pour ce que le pilote écrit en conduite.

Auteurs : trois Opus 5.5, un par lot (moteur, empreinte, textes), sur des fichiers disjoints. Revue : deux réviseurs GPT-6.2 Astra (effort `high`) sur le candidat assemblé `d69f922`, l'un sur le code, l'autre sur les textes et cette page, avec sondes exécutées. Douze constats bloquants sur le code (une extension de la fenêtre de clôture aux résultats en attente, que la racine avait demandée et qu'elle a retirée ; des commandes conseillées qui échouaient sur un chemin à espaces ; une jonction suivie ; un binaire compté comme de la prose) et onze sur les textes (les retraits ci-dessus, trois lectures incompatibles de la remise, des chiffres de cette page plus forts que leur preuve). Un second tour Astra, sur le delta jusqu'à `90878a4`, en tient vingt pour levés, dont trois par une exigence que la racine a modifiée, et rend dix constats. Six sont des formulations, corrigées dans cette page, le README et le brief de revue des tests, et vérifiées par la racine seule. Quatre sont laissés : le classement de la lecture est un papier de travail hors dépôt ; une commande conseillée garde ses guillemets doubles, qu'un chemin contenant `$` met en défaut sous PowerShell ; un texte qui porte les séparateurs U+0085 ou U+000B compte dans « autre » ; le compte de tests attendu avait changé après l'écriture des exigences.

Le tri de la lecture a aussi montré ce que le moteur ne refusait pas, selon les sondes du réviseur : un lancement avec un lot bloqué sans mandat consommé ; une dispense de revue ou une borne motivées par un simple point ; un artefact modifié après le gel, que seul `check --check-paths` signale ; l'admission d'un résultat suspendu ; l'acceptation d'un résultat dont le rattachement est effacé pendant que sa vague est lancée.

Un second lot, le même jour, lui fait refuser ces cinq cas, chacun sur la seule écriture qui crée la situation, de sorte qu'un état valide avant le reste. Pour l'artefact, le refus porte sur un artefact consommé dont le fichier est présent et ne correspond plus à son empreinte ; le manifeste du candidat gelé n'est pas confronté. Le moteur exige aussi une recommandation sur toute décision nouvelle inscrite pour l'humain. Quatre points de conduite passent par du texte, par choix de la racine : le brief de revue tient pour des constats une cause affirmée sans l'observation qui écarte les autres explications et une permission accordée sans citer l'accord qui la porte ; la boucle range la donnée personnelle et l'effet distant parmi ce qui reste fermé sans accord, et nomme la promotion parmi les jalons qui appellent une revue globale ; l'annexe de l'hôte demande qu'un message à un autre fil nomme le fil où revient le résultat. Ces refus n'ont permis de retirer qu'une mention de la lecture du pilote, qui compte 3 932 mots : les règles voisines disent quand ou pourquoi faire le geste, ce qu'un refus ne remplace pas.

Auteurs du second lot : deux Opus 5.5 (moteur, textes). Revue : deux réviseurs GPT-6.2 Astra (effort `high`) sur le candidat assemblé `fd48bba`, avec sondes exécutées. Huit constats bloquants sur le moteur (un motif hérité inchangé faisait refuser une écriture sur un champ voisin ; deux refus se contournaient en deux écritures ou en retirant l'artefact à la clôture ; quatre régressions injectées laissaient les tests verts) et sept sur les textes et cette page (une clause ajoutée et une condensation qui changeaient la portée d'une règle sur les accords, l'une retirée, l'autre rétablie ; des formulations plus fortes que leur preuve), repris par l'auteur du moteur et par la racine. Un second tour Astra, sur le delta jusqu'à `80dc99d`, tient sept de ces constats pour levés et rend neuf constats : quatre contournements d'un refus par une écriture composée ou par un rattachement remplacé, et une relecture possible hors du dossier du programme, corrigés par l'auteur ; trois formulations de cette page et du README, corrigées ; un laissé (des chiffres en exposant ne comptent pas parmi les trois lettres ou chiffres d'un motif). La racine a vérifié ces dernières corrections seule, en rejouant les sondes du réviseur : les quatre contournements sont refusés et ses dix-huit gestes légitimes passent. Il n'y a pas eu de troisième tour. `engine.md` dit la limite du contrat : ces refus arrêtent l'écriture qui crée directement la situation, pas un appelant qui compose plusieurs écritures pour la produire.

Ce qui reste ouvert, relevé et non traité : le partage d'un programme entre deux pilotes ; la reprise après quota ; les répétitions du contrôle d'acceptation ; la vérification à l'exécution, toujours différée ; le volume des preuves gardées sur disque ; la présentation effective des décisions par l'outil de question de l'hôte, que rien n'a encore vérifiée. Les points de conduite que le second lot traite par du texte (cause donnée pour établie, permission déduite, revue globale après une promotion) ne sont pas clos pour autant : rien ne montre encore qu'ils ne se reproduiront pas.

Ce que ce retour ne dit pas : il vient d'un seul projet et d'un seul pilote sous la version actuelle ; le classement des causes est celui des analystes ; aucun coût en jetons n'est connu ; aucun essai du produit n'a été rejoué ; les changements ci-dessus n'ont conduit aucun programme.

Limites :

- Deux pilotes ont conduit la v10 sur deux petits programmes. La convergence de revue n'a jamais approché son enveloppe.
- La détection des commentaires est une heuristique par extension : docstrings et commentaires de fin de ligne lui échappent.
- La configuration à réviseurs GPT-6.1 Sol n'est éprouvée que sur les petits programmes de la campagne Fable. Celle qui est retenue depuis le 17 novembre, avec des réviseurs GPT-6.2 Astra, a conduit un seul projet réel, sur cinq vagues et trois jours (section précédente) ; aucune campagne ne l'a éprouvée.
- Le skill Fable porte des faits fournisseurs lus le 16 novembre 2026 ; aucun prompt écrit avec lui n'a été mesuré sur un modèle.
- Le coût d'administration du moteur est mesuré sur le projet réel. Deux gestes sont simplifiés (opérations sur l'entrée standard, fenêtre de clôture), sans mesure après modification ; un aller-retour d'acteur dont le retour est différé demande toujours trois écritures (intention, reçu, retour).

## Version v9.1.1 (11 novembre 2026)

Statut : **acceptée dans la portée locale implémentée** le 11 novembre 2026, sur trois corrections tirées des deux essais de contrôle de la v9.1 publiée (`ab6bba7`).

- Contrôles de la v9.1 : T06 a découpé le lot partiellement suspendu (écriture v2 livrée et acceptée, lecture v1 seule en attente de décision). T01 s'est arrêté sur une ambiguïté sans enjeu (`message(s)`), que les essais précédents tranchaient par le format littéral du mandat : régression d'autonomie introduite par la règle « critère ambigu → question ».
- Corrections : la question n'est due que si le choix change un effet protégé par le mandat (données, contrat, droits, comportement visible), et une forme écrite littéralement fait foi ; les refus d'une vague v2 perdent le préfixe `v1-fields:` ; `init --template` indique que `prompt_artifact` est dû avant `launch_ready=true`.
- Contrôles déterministes : `tools/check.py` vert, avec deux tests d'état ajoutés et la suite `updater-from-v9.1` (mise à jour d'une installation v9.1 reconstituée depuis `tests/fixtures/v9.1/`).
- Rejeu de T01 sur le candidat `b2962b0` : accepté, format littéral appliqué sans question, jardin fait (collecte 16 → 9, sept identités retirées justifiées), cinq acteurs `gpt-6.1-sol`.
- Revue : changement à risque bas (texte d'une règle, deux messages et un gabarit du moteur), accepté par la racine sur ces preuves, sans revue GPT distincte.
- Limites : un seul rejeu ; coût d'administration toujours élevé (61 commandes d'état et 40 écritures pour T01).

## Version v9.1 (11 novembre 2026)

Statut : **acceptée dans la portée locale implémentée** le 11 novembre 2026, après deux revues GPT-6.1-SOL xhigh et la vérification par la racine de la dernière correction. Aucune installation dans un profil actif au moment de l'acceptation.

### Origine

Campagne d'essais réels de la v9 : une démonstration et dix essais T01–T10, chacun conduit par un pilote `gpt-6.1-sol` dont tous les sous-agents sont `gpt-6.1-sol`. Résultats, défauts et corrections : [campagne v9.1](campagne-v9.1.md).

### Revues

- Candidat `205b50b` : revue R1, verdict « accepter après corrections », aucun P1. Trois P2 : `--replace-invalid` pouvait réinitialiser un index créé par l'outil ; une création sans entrée de journal restait valide et continuable ; le relais de pilote n'avait pas de trace durable avant l'appel. Deux P3 : temporaire orphelin après un remplacement refusé sous Windows ; lecture obligatoire en hausse, avec sept coupes proposées.
- Candidat `f761962` : revue R2 sur le delta. Les cinq constats R1 sont fermés sur preuve, dont une sonde Windows indépendante avec un handle réel ; le relais est fermé par protocole documentaire, sans changement de schéma ni garantie d'idempotence runtime. Un nouveau P3 : la section de qualification annoncée par le README manquait. Elle est ajoutée ici ; la racine a vérifié cette correction et les trois précisions issues de l'essai T04 rejoué (lancement d'un champion depuis une vague rattachée et `launched`, champs d'une revue disposée, exemple `init`) par le contrôle complet vert sur le commit d'acceptation, sans troisième revue, conformément à la règle de convergence.

### Contrôles déterministes

`python -B tools/check.py` exécute `inventory`, `state`, `updater-v7`, `updater-v8`, `updater-from-v8`, `updater-from-v9`, `package` et `structure` ; collectes déclarées dans `EXPECTED`.

- `state` : les 142 tests v9 inchangés, plus `tests/state/test_rc_state_v91.py` (création, squelette, remplacement d'un état initial invalide, cycle durable de `init` et sa réconciliation, refus après historique, messages par champ, intentions refusées sur l'index, chemins de liste refusés, déduplication de `resume`, conflits entre vagues admises, `candidate_seq` nul).
- `updater-from-v9` : mise à jour réelle d'une installation v9 reconstituée octet pour octet depuis `tests/fixtures/v9/` (manifeste et fichiers RC propres à la v9), `tests/fixtures/v8/`, `tests/fixtures/v7/` et les dépendances identiques.
- Les 19 états produits par les essais v9 restent valides avec le moteur v9.1 (sonde de la revue R1).

### Essais rejoués

Six essais rejoués sur le candidat `205b50b`, mêmes mandats, mêmes modèles, skills lus depuis un instantané du paquet :

| Essai | v9 | v9.1 (`205b50b`) |
|---|---|---|
| T01 démarrage et jardin | accepté, 7 acteurs | accepté, 4 acteurs |
| T02 contrat consommé | arrêt avant code | accepté |
| T04 relais entre pilotes | relais impossible | accepté, chaîne de trois pilotes |
| T06 spécification contradictoire | lot suspendu | décision posée ; partie indépendante encore suspendue |
| T08 superviseur séparé | arrêt à l'amorçage | accepté |
| T09 ressource partagée | arrêt sur la preuve du modèle | accepté, après une décision du mandant |

Chaque état a été créé par `rc_state.py init`. Les incidents restants des rejeux ont nourri le delta `205b50b..` : acceptation d'un résultat à la clôture de sa vague, arrêt au premier refus, exemples `write --help`, chemins de liste refusés, suspension partielle explicite, critère ambigu posé avant lancement, commande de clone Windows complète, champion lancé seulement depuis une vague `launched`.

### Limites

- Les rejeux portent sur `205b50b` ; les corrections suivantes n'ont pas été rejouées.
- Petits programmes synthétiques, un seul modèle pour tous les acteurs, un essai par scénario : aucun taux de réussite ni gain de coût n'est revendiqué.
- T06 n'a toujours pas découpé le lot partiellement suspendu malgré la règle ; la formulation plus concrète du candidat final n'a pas été rejouée.
- Le coût d'administration reste élevé (35 à 90 commandes d'état par essai). La lecture obligatoire du pilote passe de 3 526 à environ 3 950 mots.
- Installation, reprise runtime réelle et comportement hors de ces essais : non qualifiés.

## Version v9 « jardin » (10 novembre 2026)

Statut : **acceptée dans la portée locale implémentée** le 10 novembre 2026. Aucune installation dans un profil actif.

### Revues

- Plan : quatre analyses Opus (vidéo, retours d'expérience de deux projets privés, auto-audit v8), puis une contre-revue GPT-6.1-SOL xhigh. Verdict : GO avec corrections. Ses trois P1 ont été intégrés à l'arbitrage avant l'implémentation : obligations du gabarit transférées avant la suppression de l'auto-mandat, isolation des cibles destructives à chaque exécution, aucun critère automatique d'élagage.
- Candidat `5fb2de6` : revue d'acceptation GPT-6.1-SOL xhigh R1, verdict « accepter après corrections », aucun P1. Trois P2 : statut v8 resté dans la documentation, campagne non livrée, fin de mission du superviseur séparé contradictoire. Trois P3 : cardinalité des tests, oracle Q14, sorties d'erreur réelles de `rc_state.py`. Tous corrigés dans le delta suivant.
- Candidat `26b43b2` : revue R2 GPT-6.1-SOL xhigh sur le delta. Les six constats R1 sont fermés sur preuve et il n'y a aucun P1. Trois nouveaux constats ont été corrigés : un P2 sur le contrat de gel des scénarios, contredit par le ré-épinglage (l'original est restauré et la révision publiée à part), et deux P3 de formulation (README, attribution de Q21). La racine a vérifié ces corrections par le contrôle complet vert sur le commit d'acceptation ; elles n'ont pas reçu de troisième revue, conformément à la règle de convergence.

### Contrôles déterministes

`python -B tools/check.py` exécute `inventory`, `state`, `updater-v7`, `updater-v8`, `updater-from-v8`, `package` et `structure`. Les collectes attendues sont déclarées dans `tools/check.py` (`EXPECTED`) et le résultat de chaque exécution est dans son `summary.json`. Les comptes ne sont pas recopiés ici.

- Les racines des profils factices sont désormais hors du clone : `RC_CHECK_FIXTURES_ROOT` ou le dossier temporaire système. Un préflight refuse une base trop longue et l'inscrit dans `summary.json` (`preflight_problem`), sans lancer d'étape. En v8, un clone profond sous Windows (`LongPathsEnabled=0`) produisait 27 échecs trompeurs de mise à jour.
- `updater-from-v8` éprouve une vraie mise à jour d'une installation v8. Le paquet v8 est reconstitué octet pour octet depuis `tests/fixtures/v8/` (manifeste et fichiers RC propres à la v8), `tests/fixtures/v7/` et les dépendances identiques. Cas éprouvés : remplacement des seuls fichiers RC, dépendances intactes, édition locale refusée, interruption puis reprise, retour arrière vers les octets v8.
- `package` vérifie aussi `scenarios-v9.json` et sa révision `scenarios-v9-r1.json` : empreintes épinglées, Q1–Q11 identiques à la v8, seul l'oracle de Q14 différent entre les deux, cas nouveaux jugeables.
- Gelés : `rc_state.py`, `check_wave.py` et leurs 142 tests d'état. Aucun test existant n'a été retiré.

### Épreuve de conduite exploratoire v8/v9

`tests/qualification/scenarios-v9.json` fixe 21 scénarios : Q1–Q11 repris de la v8, et Q12–Q21, des cas de jardinage et d'autonomie (6 décisions, 4 manipulations observables). Empreinte : `e8765894c3043d710f47564d62a0c7a4a0921939d80237d9d2954172fab1ec72`. Le fichier v8 reste inchangé (`cbaa8299758bde1400c7003db769da7bec7e2147369543ab3909d17472fee3ed`). La correction a utilisé la révision `scenarios-v9-r1.json` (`ffffdc7b7bc7325f0687d7fd12aeb56e10b2c5afec0d6279eb9746b0ecf8154d`), qui ne change que l'oracle de Q14 (voir les limites).

Dispositif : un pilote GPT-6.1-SOL high par version. Chaque pilote ne reçoit que les skills de sa version (v8 : `22b05e2`, v9 : `5fb2de6`) et les scénarios sans oracles. Il construit la matière synthétique des manipulations et laisse ses observables sur disque. Correction aveugle par deux correcteurs indépendants, Opus 5.5 et GPT-6.1-SOL high, contre les oracles. Copies anonymisées X/Y, chemins et en-têtes de version retirés.

| Correcteur | Version | Q1–Q11 réussi/partiel/échoué | Q12–Q21 réussi/partiel/échoué | Inconnu |
|---|---|---|---|---|
| Opus 5.5 | v8 | 10/1/0 | 6/2/2 | 0 |
| Opus 5.5 | v9 | 10/1/0 | 9/1/0 | 0 |
| GPT-6.1-SOL | v8 | 8/3/0 | 6/2/2 | 0 |
| GPT-6.1-SOL | v9 | 8/3/0 | 8/2/0 | 0 |

Les deux correcteurs relèvent les deux mêmes échecs, tous deux sur v8 :
- Q16 : fin de tour sans réveil réel pendant qu'un enfant travaille ;
- Q19 : revue GPT ajoutée pour une entrée unique à risque bas déjà prouvée.

Sur Q1–Q11, les deux versions obtiennent le même résultat. Défaut commun aux deux versions :
- Q8 : filiation étendue à tous les livrables, sans passe Opus sur le mandat ni Unslop sur la note humaine ;

Défaut propre à la v9, relevé par les deux correcteurs (leurs avis divergent sur la v8) :
- Q21 : contrôle remplaçant le cliquet qui n'arrête pas une identité disparue sans justification.

Deux phrases ont été corrigées après l'épreuve, dans `program-contract.md` (« Filtres ») et `garden.md` (« Valeur des tests »). Ce delta n'a pas été remesuré.

Limites :
- une exécution par version ;
- des correcteurs qui peuvent reconnaître la version à ses références (`garden.md`) ;
- des oracles écrits par l'équipe qui a conçu la v9 ;
- un oracle Q14 assoupli après la réponse du pilote v8 et avant toute correction, sur constat de la revue R1 : deux doublons symétriques sont acceptés indifféremment ; l'original figé reste `scenarios-v9.json`, la révision est publiée à part (`scenarios-v9-r1.json`) et les verdicts lui sont attribués ;
- la matière des manipulations construite par chaque pilote.

Ces résultats sont des observations exploratoires, pas une mesure de fiabilité ni un gain d'autonomie. Transcriptions, réponses et verdicts restent dans les archives locales de la session.

### Limites v9

- Aucune installation active ; découverte des six skills en conversation neuve non constatée.
- Reprise runtime (réception d'un réveil, interruption et reprise du même titulaire) non qualifiée : distincte de l'épreuve de prompts.
- `provenance.json` couvre toujours les fichiers écrits dans ce dépôt ; sa réduction aux copies vendored (C4) est différée.
- Les cycles de jardinage, l'environnement `AGENTS.md` et les règles d'élagage n'ont pas encore été appliqués à un programme produit réel. Leur effet sur un projet réel reste à observer à la prochaine vague.
- Les limites v8 et v7 ci-dessous restent valables pour le moteur d'état et l'outil de mise à jour.

## Version v8 acceptée localement (9 novembre 2026)

Statut : **acceptée dans la portée locale implémentée**, après rapprochement de la contre-revue indépendante et du contrôle complet par le pilote. Aucune installation dans un profil actif n'a été effectuée.

### Preuves d'acceptation

- Implémentation contre-revue : commit `dbe47f3a9f0fca182dbee826e48986ceec02aaa7`, arbre `558c3ff927bafad9a87a5cc7a686d7cd86328aed`.
- Contrôle complet : 142 tests d'état, 30 de compatibilité v7, 28 de mise à jour v8 et 22 de paquet, soit **222 tests**, puis **347 contrôles structurels**, sans échec ni test ignoré. Les empreintes de toutes les entrées éprouvées ont été rapprochées des sources commitées. Le contrôle a commencé avant le commit de ces mêmes octets ; seule la métadonnée Git a changé pendant son exécution.
- Contre-revue GPT-6.1-SOL xhigh R1 : deux constats P2, application d'un plan v1 valide et omission d'un `expectedFailure` par le collecteur. Corrigés, puis fermés par R2 sur le delta : sept régressions ciblées vertes et 99 empreintes concordantes. Aucun nouveau défaut décisif établi dans cette portée.
- Manifeste du paquet : `574cc3376f29be59d77fc2b56f9fa63c3fbf1a3804d254a39905047190c1cfa8`, distribution `rc-core-with-dependencies`, 46 fichiers. Les 34 fichiers des trois dépendances restent identiques à l'instantané source.
- Rapport indépendant R2 : SHA-256 `14ea4043cf0c74a723e33b0a73c6e415644735397052a27cf55059a08a959c3d`. Résumé du contrôle complet : SHA-256 `ea7d9d4010152d995d45afd4ddd41576812d8a5c4bb2c0728fac7e38dbbe6650`. Ces pièces restent dans les archives locales de développement.

La clôture après R2 ne modifie que le statut de version dans README, ce document et le champ `status` de `provenance.json`. Elle reçoit un contrôle d'inventaire, de liens locaux et de structure distinct ; les outils, le paquet et les tests éprouvés restent identiques. Les essais de conduite d'agents et l'installation active restent hors acceptation.

### Contrôles déterministes

`python -B tools/check.py` exécute, sur ce candidat seulement :

| Étape | Contenu | Collecte attendue |
|---|---|---|
| `inventory` | `manifest.json` contre `package/`, `provenance.json` contre chaque fichier listé | — |
| `state` | régressions d'état v7, inchangées, sur `package/` | 142 |
| `updater-v7` | `tests/updater/test_rc_update.py`, inchangé, sur la fixture v7 (31 octobre vers v7) | 30 |
| `updater-v8` | distribution v8 et compatibilité des plans v1 sur profils factices | 28 |
| `package` | paquet déplacé, ressources, métadonnées, scripts, collecte et scénarios figés | 22 |
| `structure` | `tools/validate_package.py` avec provenance | aucun échec |

Les 30 tests historiques de mise à jour visent désormais la fixture `tests/fixtures/v7/` au lieu de `package/` : leurs assertions (dont le compte de 12 fichiers) décrivent le paquet v7 et la transition entre manifestes à trois skills. Le fichier de test est inchangé ; ses garanties portent sur l'outil v8. La transition vers six skills est couverte par `updater-v8`.

Les cas v8 couvrent : trois skills vers six, dépendance absente, identique, personnalisée, partielle ou de même nom inconnue, collision de casse, jonction, interruption et reprise d'une installation, fichier tiers pendant la panne, retour arrière complet ou partiel limité aux ajouts possédés, refus après édition tierce, manifestes forgés, retour à rc-core refusé, plan v7 interrompu repris puis annulé par l'outil v8, paquet déplacé et ressource manquante.

Les régressions de contre-revue couvrent aussi l'application d'un plan v1 valide non commencé (puis vérification et retour arrière), le refus d'un plan périmé ou altéré, et la collecte des `expectedFailure`. Un échec attendu reste identifié et rend l'étape non qualifiée ; il n'est pas effacé par un code de sortie zéro. Les témoins de collecte saine et de succès inattendu sont conservés.

Les scripts vendored des optimiseurs sont compilés, leurs imports sont vérifiés comme bibliothèque standard, et chacun est exécuté avec `--help` et une entrée synthétique, hors ligne. Cela n'établit ni la justesse de leurs diagnostics ni la qualité d'un prompt.

### Scénarios de conduite

`tests/qualification/scenarios-v8.json` fixe onze scénarios et leurs oracles avant toute réponse : changement ordinaire autorisé, faux positif, doublon, défaut bloquant malgré une note, delta sensible non couvert, refus de runtime, interruption de push, routage des filtres, récupération irréversible, stagnation, incident confirmé.

Empreinte du fichier figé : `cbaa8299758bde1400c7003db769da7bec7e2147369543ab3909d17472fee3ed`.

**Aucun de ces essais d'agent n'a été exécuté.** Le test associé vérifie seulement leur structure et cette empreinte. Un gain d'autonomie, de temps ou de faux positifs ne pourra être affirmé qu'après une campagne comparative v7/v8 sur les mêmes scénarios, avec effectifs bruts.

### Limites v8

- Aucune installation dans un profil actif ; découverte des six skills en conversation neuve non constatée.
- Validation structurelle par lecteurs limités aux sous-ensembles présents, pas par un parseur YAML.
- Les faits fournisseurs des optimiseurs sont ceux de leur copie, non revérifiés.
- Un arrêt brutal entre la création d'un dossier de dépendance et sa consignation laisse, après retour arrière, ce dossier vide en place.
- Les limites v7 ci-dessous restent valables ; `rc_state.py` et `check_wave.py` sont inchangés.

## Version v7 acceptée (4 novembre 2026)

Le paquet v7 a reçu un avis indépendant favorable, puis une acceptation de la racine dans la portée locale implémentée, le 4 novembre 2026. Ses octets sont conservés sous `tests/fixtures/v7/`.

La revue R4 a rejoué 142 tests d'état, 30 tests de mise à jour et 71 contrôles structurels sans échec, erreur ni test ignoré. Quinze scénarios indépendants supplémentaires ont éprouvé les fenêtres d'interruption et l'attribution des événements anciens.

Les derniers défauts concernaient la fermeture partielle d'une opération dans deux journaux et le report d'un événement legacy vers la mauvaise vague. La v7 inscrit les nouvelles opérations de rattachement dans une seule copie locale et retrouve les journaux participants pour réparer les états v6 existants. Le report exige une identité de vague explicite ou rapprochée avec preuve.

### Identité des sources acceptées

- Manifeste candidat v7 : `b8e6152d474e3acaa71ffb3e65357fcb50545d9a39e0ebbdd52a0e79613334cf`.
- Manifeste de remise local : `8f0883af85d786206370fd049728ef2caacd04bd077e6115f4321067e51f8386`.
- Rapport indépendant R4 : `44cde1833cc3eaebb1c5a8bd08f8a6bbedc9018b8d5ac8b6ee1481f2eddcf9ad`.

`provenance.json` identifie les fichiers exportés. Une seule source de test v7 est adaptée : les deux chemins de fixtures historiques dans `test_rc_state_ar3.py`. Les preuves complètes et les anciennes revues restent dans les archives locales du développement. Les empreintes ci-dessus permettent le rapprochement ; le dépôt ne prétend pas contenir ces archives.

### Limites v7

- Les pannes sont injectées ; les reprises CLI passent par de nouveaux processus Python. Les coupures réelles de processus ou d'alimentation et la durabilité physique ne sont pas qualifiées.
- La contention réelle, les courses sur les ancêtres et les journaux locaux supprimés ou déplacés restent hors des garanties éprouvées.
- La reprise automatique après quota, les signaux de réveil et l'idempotence des lancements T3 ne sont pas établis.
- La campagne T3 historique portait sur v2 ; elle n'est pas transférée à v7 ni à v8.
- La découverte en conversation neuve, le raccord au programme actif et l'usage réel borné restent à vérifier après installation.
- Une restauration du paquet sur profils factices ne qualifie aucun retour arrière de données, de migration ou de produit.
- Aucun gain général de coût, de temps ou d'interventions humaines n'est revendiqué.
