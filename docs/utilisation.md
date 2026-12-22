# Utiliser RC dans T3 Code

Ce guide dit comment lancer et tenir un chantier avec RC. Il commence par l'[entretien de démarrage](#commencer-par-lentretien-de-démarrage), complète l'[installation](installation.md) et s'adresse à la personne qui commande le travail, pas au pilote : le pilote lit les skills.

Il est tiré d'un retour de terrain du 2 décembre 2026. Sur ce chantier de quinze jours, RC a piloté les deux premiers. Le pilote a ensuite cessé d'appeler le moteur d'état sans incident ni message, et quarante-cinq vagues ont suivi avec l'état du projet tenu dans la conversation. Trois conseils en sont tirés. La cause du décrochage n'est pas établie et aucun de ces conseils n'a été éprouvé sur un autre chantier :

1. prendre un pilote de la configuration conseillée ;
2. ouvrir un fil pilote neuf régulièrement ;
3. demander de temps en temps où en est le registre, et vérifier que la réponse vient du moteur.

## Choisir les modèles

L'entretien de démarrage propose cette configuration pour un nouveau projet. Tu choisis le modèle de chaque rôle et le mandat consigne tes choix. Une mise à jour de RC ne change aucun mandat existant.

| Rôle | Ce qu'il fait | Configuration conseillée |
|---|---|---|
| Pilote | Découpe, lance, vérifie, accepte, tient le registre | GPT-6.3 Astra, effort `high` |
| Champions | Écrivent le code d'un lot | Claude Opus 5.5 |
| Réviseurs | Relisent un candidat figé, en lecture seule | Claude Fable 5.2, effort `high` |

L'[historique](historique.md#configurations) distingue les configurations essayées de celles qui restent à éprouver. Trois points comptent au démarrage.

- **Le pilote tient le registre.** Avec Astra dans Codex, autorise le [garde de lancement](#le-garde-de-lancement) pendant l'entretien et approuve son exécution dans Codex. Continue à vérifier la tenue du registre.
- **Précise l'effort.** Le catalogue T3 Code consulté le 12 décembre 2026 proposait par défaut `low` pour Astra et `medium` pour Fable. Pour suivre la recommandation, sélectionne `high` pour les deux.
- **Le réviseur travaille indépendamment de l'auteur.** Fable et Opus sont deux modèles Claude. La revue par un autre agent préserve la séparation des rôles, mais pas la diversité des familles de modèles. Si tu l'exiges, indique dans le mandat quel modèle d'une autre famille doit relire le travail d'Opus.

## Commencer par l'entretien de démarrage

Un projet commence par le skill `rc-start-project`, pas par le pilote. Dans un fil neuf du projet, demande :

```markdown
Utilise `rc-start-project` pour démarrer ce projet.
```

L’agent lit le projet, puis te pose une question par décision. Il explique son conseil pour ton cas. Tu peux autoriser séparément l’écriture du glossaire, celle des fiches de décision, la relecture du mandat, l’ouverture du premier fil du pilote et celle des suivants. Le mandat n’est écrit qu’après confirmation de la synthèse. Si tu as accepté la contre-revue, elle précède la création du registre. L’entretien ne lance aucun développement.

Tu reçois le mandat, le registre et le message de lancement. Ce message est destiné au premier pilote uniquement. Une fois le registre repris, utilise la procédure de relais. Si tu ignores si un fil s’est ouvert, vérifie d’abord les fils existants.

C'est le chemin normal, et le pilote le sait : appelé sur un projet sans mandat écrit, il te renvoie à ce skill. Trois cas voisins :

- **Tu as déjà un mandat écrit**, ou tu préfères l'écrire à la main (section suivante) : donne-le au pilote, qui crée alors le registre lui-même. Si tu écartes l'entretien sans mandat, le pilote te demandera ce mandat avant de rien lancer.
- **L'entretien est fait** : le registre existe et attend le pilote, qui le reprend avec le message de lancement rendu par l'entretien.
- **Un programme est déjà en cours** : ce n'est pas un démarrage, utilise le [message de reprise](#ouvre-un-fil-pilote-neuf-régulièrement).

Le reste de ce guide sert à relire ce que l'entretien a produit, ou à écrire le mandat à la main.

### Jusqu’où le pilote avance seul

Fixe le résultat à atteindre sans nouveau feu vert, les décisions déléguées et les actions qui exigent encore ton accord. Par exemple, tu peux autoriser les compilations locales jusqu’à la démonstration et réserver l’installation sur téléphone. Le pilote transmet les accords, leurs limites et leurs révocations à son successeur. Si l’outil exige ta confirmation directe, seul le travail concerné attend.

Le [barème de revue](../package/rc-coordinate-development/references/review-brief.md#constats) reste strict sans choix explicite. En Alpha, les niveaux 1 et 2 restent au suivi. Le niveau 3 bloque si le cas est fréquent ou si l’utilisateur ne peut pas reprendre son travail. Le pilote doit éclaircir une fréquence inconnue avant de reporter le défaut. Les niveaux 4 et 5 bloquent même les cas rares. Les contrôles exigés restent obligatoires.

Après deux retours sur le même problème, le pilote doit changer d’approche avant de recommencer. Avant d’ajouter des tests, l’auteur vérifie ce que les tests existants demandent réellement. Un bouton peut rester bloqué alors que tous les tests passent si l’un d’eux exige ce blocage à tort.

Une vague peut déclarer une borne facultative `envelope.max_candidate_rounds` sur les tours de revue candidat distincts déjà évalués, c’est-à-dire les candidats portant une revue `done`. Avec `rounds_per_batch: true` dans la même enveloppe, les tours se comptent par lot, que le candidat et ses revues nomment dans `batch` ; sinon ils se comptent sur toute la vague. Le moteur refuse tout gel au-delà, sauf dérogation préalable inscrivant conjointement une entrée dans `envelope.overrides` et sa ligne canonique `envelope-override:` dans `decisions`.

## Écrire le mandat à la main

Le pilote a besoin de quatre choses que le skill ne peut pas deviner : les résultats attendus, ce qu'il peut faire sans demander, les ressources disponibles et le critère de fin.

Ajoute un **scénario d'usage qui peut faire refuser une livraison** : un parcours joué sur le produit assemblé, comme un utilisateur. Des tests qui passent ne disent pas qu'une page tient sur un téléphone ou qu'un poste est accessible en jeu. La boucle prévoit une revue globale au moins toutes les trois vagues, qui joue ce scénario ; elle ne peut le faire que si le mandat le nomme.

Nomme aussi les ressources qui ne se partagent pas : éditeur, build, appareil, port, base de données. Le parallélisme du pilote suit ce que tu déclares.

### Message de lancement

L'entretien de démarrage rend ce message déjà rempli. Sans lui, ouvre un fil neuf du projet sur GPT-6.3 Astra, effort `high`, puis colle ce message après avoir rempli les champs entre chevrons. Si tu choisis un autre pilote, adapte aussi le message.

```markdown
Tu pilotes le développement de <projet> avec le skill `rc-coordinate-development`. Charge-le maintenant, puis lis l'annexe de l'hôte T3 Code qu'il référence.

## Pourquoi ce cadre

Ce projet avance par vagues de plusieurs lots menés en parallèle par des agents. Le registre RC (`program.json`, un `wave.json` par vague) est la seule source de vérité sur ce qui est lancé, livré et accepté : je reprends souvent le chantier depuis un fil neuf, et un état tenu dans la conversation est perdu à ce moment-là.

## Ce que j'attends

- Résultats visés : <liste courte, par ordre de priorité>
- Scénario d'usage qui peut faire refuser une livraison : <parcours précis sur le produit assemblé>. Il se rejoue sur le produit assemblé <à chaque revue globale, ou avant chaque acceptation de vague>.
- Critère de fin : <ce qui doit être vrai pour que tu t'arrêtes>

## Modèles

- Toi, pilote : GPT-6.3 Astra, effort `high`.
- Champions : Claude Opus 5.5.
- Réviseurs : Claude Fable 5.2, effort `high`, en lecture seule. Mandate un agent distinct de l'auteur et signale dans la revue qu'Opus et Fable sont de la même famille.

Si l'un de ces modèles est indisponible, dis-le et suspends le lancement concerné en attendant ma réponse. Continue le travail indépendant autorisé.

## Ressources

- Au plus <n> agents en même temps.
- <ressources exclusives : éditeur, build, appareil, port>
- Dossier du registre : <chemin>
- Garde de lancement : <installation autorisée ou non, approbation éventuelle dans Codex, vérification exigée ou non avant délégation>

## Ce que tu fais sans me demander

Lire, chercher, écrire dans le dépôt du projet et dans le dossier du registre, lancer les tests et les builds locaux, déléguer des lots et des revues dans les limites ci-dessus, corriger après une revue.

## Ce qui demande mon accord

<push, publication, dépense, suppression de données : adapte>

## Tenue du registre

Chaque lancement d'agent est précédé de son intention inscrite dans la vague, et chaque retour d'agent est enregistré avant que tu en tires une conclusion. Quand une nouvelle demande de ma part arrive en cours de vague, inscris-la comme résultat du programme avant de la traiter. Si tu constates que le registre ne reflète plus le travail en cours, arrête les lancements, dis-le-moi et propose le rattrapage : c'est le seul cas où je préfère une question à une initiative.
```

## Tenir le chantier

### Ouvre un fil pilote neuf régulièrement

Un fil de plusieurs centaines de tours finit par perdre les instructions du skill, chargées au début. Sur le chantier cité, le dernier chargement datait de sept heures et de plus de cent tours quand le pilote a décroché ; le lien de cause n'est pas prouvé, mais le remède coûte peu. Le registre est fait pour qu'un fil neuf reprenne le travail : un par jour, ou toutes les trois vagues. Quand le mandat l'autorise, le pilote sortant ouvre lui-même ce fil et y écrit le message de relais : la suite prévue, ce qui est dû avant elle et ce qu'il a appris. Sinon, ouvre le fil toi-même avec ce message :

```markdown
Tu reprends le pilotage de <projet> avec le skill `rc-coordinate-development`. Charge-le, puis lance `rc_state.py resume` sur le programme du dossier <chemin du registre> et traite les actions qu'il rend avant tout lancement.

Donne-moi ensuite, d'après la sortie de cette commande et non de mémoire : la vague en cours, les acteurs encore actifs, la date du dernier jalon, et ce que tu comptes lancer.

Les modèles, les ressources et les autorisations sont ceux du mandat inscrit dans le programme. Si le registre et l'état réel du dépôt ne concordent pas, dis-le avant de lancer quoi que ce soit.
```

### Vérifie le registre

Demande au pilote : « Lance `rc_state.py resume` et dis-moi la date du dernier jalon. » Une date vieille de plusieurs heures alors que des agents travaillent est un signal à recouper, pas une preuve : un jalon s'inscrit après une acceptation, et une vague longue peut ne pas en avoir de récent. Demande alors quelles intentions de lancement figurent au registre. `rc_state.py check` ne le voit pas : il vérifie la cohérence du registre, pas son âge, et répond `valid: true` sur un registre arrêté depuis des jours. `rc_state.py check` et `resume` émettent des avertissements non bloquants `size_warnings` (clé absente en nominal) lorsque l'enveloppe d'une vague non terminale, un résultat individuel d'`outcomes` ou la liste entière `outcomes` dépasse strictement son seuil de taille (8 192, 16 384 ou 262 144 octets compacts), sans empêcher la validation.

### Comment les agents explorent le code

Le pilote et les agents qu’il mandate commencent par les chemins et les symboles connus. Ils filtrent les résultats sur la machine avant de les envoyer au modèle. Les [consignes de lecture progressive](../package/rc-coordinate-development/references/operating-loop.md#3-livrer-juste) donnent un ordre de grandeur, sans couper une preuve pour tenir dans une limite.

Par exemple, pour modifier une règle de positionnement vidéo, l’agent repère d’abord la fonction et ses appels. Il suit ensuite le parcours jusqu’au lecteur et vérifie les tests qui couvrent le retour au début. Si la recherche ne trouve rien, il vérifie le périmètre et essaie d’autres termes. Une revue intégrale reste intégrale, même si l’agent lit le code par morceaux.

### Vérifier les rapports de tests à la demande

Tu peux dire au pilote « Pour cette vague, utilise la fiche de vérification des preuves sur les rapports compatibles. » Sans cette demande, la revue habituelle continue. Aucun réglage global ni changement de registre.

La [fiche du pilote](../package/rc-coordinate-development/references/evidence.md) compare une exécution au candidat attendu, recoupe les journaux et recompte les assertions unitaires. Elle reconnaît deux présentations du contrôle à 22 étapes. Une relance de cinq étapes réussies sur une fusion reste partielle. Si le format diffère, le réviseur lit les pièces directement. Il garde la responsabilité du verdict et vérifie notamment ce qui a été exclu des tests.

### Ne fais pas sonder les agents

La fin d'un agent délégué réveille déjà le pilote. Un contrôle toutes les dix minutes réveille le pilote pour rien et consomme du quota. Pour un long programme, autorise dans le mandat une reprise périodique par tâche planifiée, à trente minutes ou plus ([hôte T3 Code](../package/rc-coordinate-development/references/host-t3.md)).

### Change de modèle à une frontière de vague

Un changement de pilote est un relais : le nouveau pilote reprend le registre par `rc_state.py resume`, il ne continue pas la conversation de l'ancien.

### Sur une panne de fournisseur, ne relance pas à l'identique

Après un second échec identique au lancement, demande au pilote de changer de fournisseur ou de marquer la vague en échec avec sa condition de reprise. Trois relances chez un fournisseur en panne coûtent une heure et n'apprennent rien.

### Regroupe les commandes d'un testeur

Chaque fin de commande de fond réveille l'agent qui l'a lancée. Un testeur qui lance une commande par vérification se réveille vingt fois en une heure. Demande dans son brief un build, puis un seul lot de contrôles.

## Demander un conseil

Un conseil consulte plusieurs modèles de fournisseurs différents sur la même question, puis te remet une seule recommandation. Il sert quand un seul avis ne te suffit pas : choisir la suite d'un chantier, trancher une décision qui se défait mal, faire essayer une fonctionnalité ou relire un candidat par des regards qui n'ont pas les mêmes angles morts. Il se demande dans n'importe quel fil, avec ou sans programme RC en cours, et l'agent du fil charge alors le skill `rc-council`.

Trois formes, de la plus légère à la plus lourde. L'agent prend la plus légère qui répond à ta demande et te l'annonce.

| Forme | Tu la demandes ainsi | Ce qui se passe |
|---|---|---|
| Avis croisés | « Fais un conseil avec Astra medium, Neon high et Fable medium et propose-moi quoi faire d'ici demain. » | Un tour. Chaque modèle lit le même dossier et répond seul. L'agent vérifie ce qui porte leurs avis et synthétise. |
| Délibération | « Prépare un conseil où ils échangent, je veux une recommandation acceptée par les trois. » | Trois tours : chacun écrit sa position sans voir les autres, répond ensuite aux deux autres, puis vote un texte commun. Un blocage se motive par un risque concret et la phrase qui le lèverait. |
| Revue croisée | « Fais relire ce candidat par un conseil », « fais essayer cette fonctionnalité par un conseil ». | Chaque modèle relit le même candidat figé sans voir les autres. L'agent recoupe les constats et vérifie chacun contre le code. |

Ce que tu reçois, dans cet ordre : la recommandation et le degré d'accord, l'avis de l'agent du fil donné à part, les faits vérifiés, la façon dont l'accord s'est formé, les désaccords qui restent avec la réserve de chaque membre, ce qui n'a pas été fait, puis la décision qui t'est demandée. Les positions, votes et fils des membres restent consultables.

À savoir avant de le demander :

- **Tu choisis les membres.** Sans précision, l'agent prend trois modèles de trois fournisseurs et te les annonce. Si un modèle manque au catalogue, il te le dit et ne le remplace pas de lui-même.
- **Le conseil lit, il n'agit pas.** Les membres ne modifient rien et ne lancent aucun test, sauf essai que tu as ouvert explicitement. Une recommandation, même unanime, n'autorise rien : l'agent attend ton accord.
- **L'agent du fil ne vote pas.** Il prépare un dossier sans y mettre son avis, pour ne pas orienter les réponses, et te donne son avis séparément.
- **Pas de note qui tranche.** Une note sur dix n'apparaît que si tu la demandes, et elle reste indicative. Un vote porte sur un texte de recommandation, jamais sur l'acceptation d'un code. Deux versions du texte sont votées au plus : au-delà, le désaccord t'est rapporté tel quel.
- **Le coût.** Trois délégations pour des avis croisés, neuf à douze tours d'agent pour une délibération. Un membre Claude consomme le même quota qu'un pilote Claude.
- **Pendant un programme avec garde de lancement**, chaque membre est une délégation à inscrire au registre comme les autres. Sans vague ouverte, le garde la refuse et l'agent te le signale.

Le skill reprend le déroulé de deux conseils tenus à la main le 17 décembre 2026 sur un projet réel, l'un en un tour (quatre minutes), l'autre en trois tours avec un blocage levé au second vote (un quart d'heure). Il n'a pas encore été exécuté tel quel, ni essayé dans un programme dont le garde est actif.

## Demander un check visuel

Un check visuel est un point d'avancement que tu lis en quelques secondes : un visuel affiché dans le fil, puis une réponse d'une centaine de mots. Il répond à cinq questions, dans cet ordre : dois-tu intervenir, qu'est-ce qui a changé, qui fait quoi, qu'est-ce qui est prouvé, quelle est la suite. Il se demande dans n'importe quel fil de T3 Code, sur ce fil ou sur un autre, sur un pilote, une vague ou des sous-agents, et l'agent du fil charge alors le skill `check-visuel`.

| Tu écris | Ce que tu reçois |
|---|---|
| « Check visuel de l'avancement du pilote depuis le dernier check. » | Ce qui a changé depuis la fin du check précédent, dont l'agent reprend l'heure. |
| « Où en est ce fil ? Que font ses sous-agents ? » | L'état présent : qui travaille, qui attend, qui a fini. |
| « Check visuel de la vague en cours. » | L'avancement lot par lot et ce qui reste avant le prochain jalon. |

À savoir avant de le demander :

- **Le check lit, il n'agit pas.** Il n'écrit à aucun des fils observés, ne répond à aucune demande en attente, ne lance, n'arrête et ne relance rien, et n'exécute aucune commande qui écrit. Si une action s'impose, l'agent la recommande et attend ton accord.
- **Le verdict vient en premier.** Il tient en un mot ou deux : « Attend ta décision », « Bloqué », « À l'arrêt, travail restant », « Avance », « Terminé » ou « Au repos ». Une décision qui t'attend passe avant tout le reste.
- **Chaque fait porte son statut.** L'agent sépare ce qu'il a vérifié lui-même, ce qu'un acteur a rapporté et ce qui reste inconnu. Une preuve vaut pour la version testée : des tests passés sur PC ne disent rien du téléphone, une branche locale n'est pas `main`.
- **Le dosage est fixé.** Un bandeau, un verdict, puis deux à quatre blocs choisis parmi dix selon ce qu'il y a à montrer. Le visuel fait 400 à 700 pixels de haut sur ordinateur et reste lisible sur téléphone. Si l'hôte n'affiche pas de visuel, l'agent répond en Markdown avec la même structure.
- **Le coût.** Aucune délégation. Le check d'un pilote et de ses sous-agents sur une journée a demandé une vingtaine de lectures à l'agent qui l'a essayé.

Le skill reprend la forme des checks demandés à la main les 16 et 17 décembre 2026 sur un projet réel, et la méthode du skill `catch-up` de tstack : constater l'état réel avant de résumer, donner le verdict d'abord, finir par une seule prochaine étape. Un agent GPT-6.3 Astra sans contexte l'a exécuté une fois, le 18 décembre, sur le pilote de ce projet ; ses remarques ont été intégrées. Il n'a pas été essayé avec un exécutant Claude ou Gemini, ni hors de T3 Code.

## Le garde de lancement

Le pilote doit annoncer au registre chaque agent qu'il s'apprête à lancer. Le garde fourni par la stack, `rc_launch_guard.py`, demande à Codex local ou Claude Code de bloquer le lancement si cette annonce manque. Par exemple, si Astra envoie une revue à Fable sans intention de lancement en attente, l'appel doit être refusé avant la création du délégué.

1. L’entretien distingue deux décisions. Veux-tu installer le garde dans ce projet ? Si tu l’installes ou qu’il est déjà en place, veux-tu que les délégations attendent une preuve de fonctionnement ? Pour un travail en solo sans délégation, le garde est inutile. Pour une revue ponctuelle, le suivi manuel peut suffire. Pour plusieurs équipes, des relais ou une traçabilité sensible, les deux précautions sont conseillées. Le pilote reste responsable du suivi, même avec le garde. Pour un programme en cours, demande au pilote de vérifier le registre et la configuration selon [l’annexe de l’hôte](../package/rc-coordinate-development/references/host-t3.md#garde-de-lancement).
2. Avec Codex, ouvre `/hooks` dans le CLI du même projet et du même profil, ou la section des hooks dans les réglages de l'application. Vérifie les chemins du script et du registre avant d'approuver. [Codex ignore une définition nouvelle ou modifiée tant qu'elle reste à valider](https://developers.openai.com/codex/hooks/).
3. Vérifie dans un fil neuf du projet cible le garde chargé, son approbation et le chemin du registre. Si le pilote a déjà ouvert le fil avec un mandat manuel, reprends dans un fil neuf après configuration. Si le client ne montre pas ce qui est chargé, signale que le chargement reste à prouver. Garde les chemins personnels hors des fichiers publiés.
4. Avec ton accord pour les appels et leur coût, utilise un autre projet, son propre garde approuvé et son propre registre. Sur une vague admise ouverte, sans intention en attente, attends un refus « RC launch guard ». Inscris l'intention, vérifie que le même appel passe, puis résous-la et vérifie le nouveau refus. Chaque mode de lancement testé peut créer un agent. Ce test ne prouve pas le chargement dans le projet cible.

Le garde intervient sur un programme actif au registre lisible. Une délégation avec identifiant doit correspondre à l'intention enregistrée. En vague, sans identifiant, notamment pour un sous-agent natif, une intention concernant un autre lot peut suffire. Entre deux vagues, seules les délégations T3 avec l'identifiant exact d'un relais ou d'une revue globale annoncés dans l'index passent ce contrôle. La prise de propriété désarme l'annonce. Le garde ne vérifie ni le contenu de la mission ni l'usage unique de cet identifiant. Il ne contrôle ni l'ouverture des fils de premier niveau ni les appels que l'hôte ne lui transmet pas. Un registre illisible ou un incident d'exécution du garde peut laisser passer l'appel.

## Signaux d'alerte

- Le pilote annonce une livraison dans la conversation sans citer le registre.
- Un dossier de vague existe sans fichier `wave.json`.
- Le pilote lance un agent en pointant directement vers un mandat Markdown.
- La date du dernier jalon ne bouge plus.
- Une vague est acceptée sans revue indépendante alors que plusieurs lots ont été assemblés.

## Reprendre un chantier dont le registre a décroché

Ne fais pas reconstituer les vagues manquantes : ce serait de la prose écrite après coup, que le paquet traite comme un contexte et non comme une preuve. Demande au pilote, dans un fil neuf, de constater l'état réel du dépôt, de clore dans le registre la dernière vague inscrite avec la preuve de ce qu'elle a livré, d'inscrire un jalon qui nomme le candidat actuel comme nouvelle base, puis d'ouvrir la vague suivante depuis cette base. La mécanique est dans la [référence du moteur](../package/rc-coordinate-development/references/engine.md) ; ce parcours n'a pas été éprouvé sur un registre réel dans cet état.

## Ce que le paquet ne fait pas

Sans garde actif, la tenue du registre repose sur le pilote. Même actif, le garde ne détecte pas un registre délaissé entre deux lancements. `rc_state.py check` ne signale pas un registre arrêté. Les skills ne créent pas non plus de service de réveil ni d'ordonnanceur ; ils utilisent ceux que l'hôte expose.
