# Utiliser RC dans T3 Code

Ce guide dit comment lancer et tenir un chantier avec RC. Il commence par l'[entretien de démarrage](#commencer-par-lentretien-de-démarrage), complète l'[installation](installation.md) et s'adresse à la personne qui commande le travail, pas au pilote : le pilote lit les skills.

Il est tiré d'un retour de terrain du 2 décembre 2026. Sur ce chantier de quinze jours, RC a piloté les deux premiers. Le pilote a ensuite cessé d'appeler le moteur d'état sans incident ni message, et quarante-cinq vagues ont suivi avec l'état du projet tenu dans la conversation. Trois conseils en sont tirés. La cause du décrochage n'est pas établie et aucun de ces conseils n'a été éprouvé sur un autre chantier :

1. prendre un pilote de la configuration conseillée ;
2. ouvrir un fil pilote neuf régulièrement ;
3. demander de temps en temps où en est le registre, et vérifier que la réponse vient du moteur.

## Choisir les modèles

Le paquet est écrit par rôle : aucun skill ne fixe de modèle, c'est le mandat qui les nomme ; l'entretien de démarrage propose la configuration conseillée ci-dessous comme réponse par défaut. Tu peux donc placer le modèle de ton choix dans chaque rôle. Si le mandat n'en nomme aucun, le pilote choisit seul.

| Rôle | Ce qu'il fait | Configuration conseillée |
|---|---|---|
| Pilote | Découpe, lance, vérifie, accepte, tient le registre | Claude Fable 5.2 |
| Champions | Écrivent le code d'un lot | Claude Opus 5.5 |
| Réviseurs | Relisent un candidat figé, en lecture seule | GPT-6.2 Astra, effort `high` |

L'[historique](historique.md#configurations) dit ce qui a été essayé avec chaque configuration. Trois points pèsent plus que les autres :

- **Le pilote d'abord.** C'est lui qui tient le registre. Si ton quota impose un compromis, garde le pilote conseillé et descends les champions. Sur le chantier cité, le pilote était un modèle plus léger avec lequel le paquet n'avait jamais été essayé.
- **L'effort du réviseur se nomme.** Dans T3 Code, GPT-6.2 Astra démarre par défaut à l'effort `low`.
- **Le réviseur vient d'une autre famille que l'auteur.** La boucle de pilotage le demande dès que le risque n'est pas bas.

## Commencer par l'entretien de démarrage

Un projet commence par le skill `rc-start-project`, pas par le pilote. Dans un fil neuf du projet, demande :

```markdown
Utilise `rc-start-project` pour démarrer ce projet.
```

Ce skill lit le projet, puis te pose ses questions par tours, chacune avec une réponse conseillée : résultats visés, modèles par rôle, autonomie, nombre d'agents, ressources. Il écrit le glossaire et les décisions du projet au fil de tes réponses, te soumet une synthèse, puis rend le mandat, le registre du programme et le message de lancement du pilote. Il ne lance aucun agent de développement. Si tu l'acceptes à la dernière question, il fait relire le mandat par un réviseur indépendant, sur le modèle que tu as choisi pour les réviseurs, avant de te le remettre. Si tu as accepté que les agents ouvrent les fils, il ouvre ensuite lui-même le fil du pilote avec ce message ; sinon tu le colles dans un fil neuf.

C'est le chemin normal, et le pilote le sait : appelé sur un projet sans mandat écrit, il te renvoie à ce skill. Trois cas voisins :

- **Tu as déjà un mandat écrit**, ou tu préfères l'écrire à la main (section suivante) : donne-le au pilote, qui crée alors le registre lui-même. Si tu écartes l'entretien sans mandat, le pilote te demandera ce mandat avant de rien lancer.
- **L'entretien est fait** : le registre existe et attend le pilote, qui le reprend avec le message de lancement rendu par l'entretien.
- **Un programme est déjà en cours** : ce n'est pas un démarrage, utilise le [message de reprise](#ouvre-un-fil-pilote-neuf-régulièrement).

Le reste de ce guide sert à relire ce que l'entretien a produit, ou à écrire le mandat à la main.

## Écrire le mandat à la main

Le pilote a besoin de quatre choses que le skill ne peut pas deviner : les résultats attendus, ce qu'il peut faire sans demander, les ressources disponibles et le critère de fin.

Ajoute un **scénario d'usage qui peut faire refuser une livraison** : un parcours joué sur le produit assemblé, comme un utilisateur. Des tests qui passent ne disent pas qu'une page tient sur un téléphone ou qu'un poste est accessible en jeu. La boucle prévoit une revue globale au moins toutes les trois vagues, qui joue ce scénario ; elle ne peut le faire que si le mandat le nomme.

Nomme aussi les ressources qui ne se partagent pas : éditeur, build, appareil, port, base de données. Le parallélisme du pilote suit ce que tu déclares.

### Message de lancement

L'entretien de démarrage rend ce message déjà rempli. Sans lui, colle celui-ci dans un fil neuf du projet, après avoir rempli les champs entre chevrons. Il est écrit pour un pilote Fable ; adapte les modèles si tu en choisis d'autres.

```markdown
Tu pilotes le développement de <projet> avec le skill `rc-coordinate-development`. Charge-le maintenant, puis lis l'annexe de l'hôte T3 Code qu'il référence.

## Pourquoi ce cadre

Ce projet avance par vagues de plusieurs lots menés en parallèle par des agents. Le registre RC (`program.json`, un `wave.json` par vague) est la seule source de vérité sur ce qui est lancé, livré et accepté : je reprends souvent le chantier depuis un fil neuf, et un état tenu dans la conversation est perdu à ce moment-là.

## Ce que j'attends

- Résultats visés : <liste courte, par ordre de priorité>
- Scénario d'usage qui peut faire refuser une livraison : <parcours précis sur le produit assemblé>. Il se rejoue sur le produit assemblé <à chaque revue globale, ou avant chaque acceptation de vague>.
- Critère de fin : <ce qui doit être vrai pour que tu t'arrêtes>

## Modèles

- Toi, pilote : Claude Fable 5.2.
- Champions : Claude Opus 5.5.
- Réviseurs : GPT-6.2 Astra, effort `high`, en lecture seule.

Si l'un de ces modèles est indisponible, dis-le et attends ma réponse au lieu d'en choisir un autre.

## Ressources

- Au plus <n> agents en même temps.
- <ressources exclusives : éditeur, build, appareil, port>
- Dossier du registre : <chemin>

## Ce que tu fais sans me demander

Lire, chercher, écrire dans le dépôt du projet et dans le dossier du registre, lancer les tests et les builds locaux, déléguer des lots et des revues dans les limites ci-dessus, corriger après une revue. Tu peux aussi écrire dans les réglages du dépôt pour y installer le garde de lancement que décrit l'annexe de l'hôte T3 Code ; dis-moi quand c'est fait.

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

Demande au pilote : « Lance `rc_state.py resume` et dis-moi la date du dernier jalon. » Une date vieille de plusieurs heures alors que des agents travaillent est un signal à recouper, pas une preuve : un jalon s'inscrit après une acceptation, et une vague longue peut ne pas en avoir de récent. Demande alors quelles intentions de lancement figurent au registre. `rc_state.py check` ne le voit pas : il vérifie la cohérence du registre, pas son âge, et répond `valid: true` sur un registre arrêté depuis des jours.

### Ne fais pas sonder les agents

La fin d'un agent délégué réveille déjà le pilote. Un contrôle toutes les dix minutes réveille le pilote pour rien et consomme du quota. Pour un long programme, autorise dans le mandat une reprise périodique par tâche planifiée, à trente minutes ou plus ([hôte T3 Code](../package/rc-coordinate-development/references/host-t3.md)).

### Change de modèle à une frontière de vague

Un changement de pilote est un relais : le nouveau pilote reprend le registre par `rc_state.py resume`, il ne continue pas la conversation de l'ancien.

### Sur une panne de fournisseur, ne relance pas à l'identique

Après un second échec identique au lancement, demande au pilote de changer de fournisseur ou de marquer la vague en échec avec sa condition de reprise. Trois relances chez un fournisseur en panne coûtent une heure et n'apprennent rien.

### Regroupe les commandes d'un testeur

Chaque fin de commande de fond réveille l'agent qui l'a lancée. Un testeur qui lance une commande par vérification se réveille vingt fois en une heure. Demande dans son brief un build, puis un seul lot de contrôles.

## Le garde de lancement

Le paquet fournit un garde, `rc_launch_guard.py`. Une fois dans les réglages du projet, l'hôte l'exécute avant chaque lancement d'agent d'un pilote Claude. Sur un programme actif dont le registre est lisible, il refuse le lancement quand aucune vague n'est ouverte ou qu'aucune intention de lancement n'est en attente, et son message dit au pilote quoi inscrire. Seule exception : sans vague ouverte, il laisse passer le relais vers un pilote successeur que le pilote a annoncé dans le registre. Il ne dépend pas de ce que le pilote a encore en tête, et c'est son intérêt.

Le message de lancement ci-dessus autorise le pilote à l'installer ; l'[annexe de l'hôte T3 Code](../package/rc-coordinate-development/references/host-t3.md) dit comment, et ses limites. Les trois qui comptent pour toi :

- il ne vaut que pour un pilote Claude ;
- un lancement qui ne porte pas d'identifiant de requête passe dès qu'une intention est en attente, ou un relais annoncé, même s'ils en concernent un autre ;
- il se tait quand il ne peut pas lire le registre, et il ne dit rien d'un registre mal tenu entre deux lancements : les vérifications de ce guide restent utiles.

Pour voir s'il est en place, pendant qu'une vague est ouverte et qu'aucune intention de lancement n'est en attente, demande au pilote de lancer un agent sans rien inscrire : l'appel doit revenir avec un message qui commence par « RC launch guard ».

## Signaux d'alerte

- Le pilote annonce une livraison dans la conversation sans citer le registre.
- Un dossier de vague existe sans fichier `wave.json`.
- Le pilote lance un agent en pointant directement vers un mandat Markdown.
- La date du dernier jalon ne bouge plus.
- Une vague est acceptée sans revue indépendante alors que plusieurs lots ont été assemblés.

## Reprendre un chantier dont le registre a décroché

Ne fais pas reconstituer les vagues manquantes : ce serait de la prose écrite après coup, que le paquet traite comme un contexte et non comme une preuve. Demande au pilote, dans un fil neuf, de constater l'état réel du dépôt, de clore dans le registre la dernière vague inscrite avec la preuve de ce qu'elle a livré, d'inscrire un jalon qui nomme le candidat actuel comme nouvelle base, puis d'ouvrir la vague suivante depuis cette base. La mécanique est dans la [référence du moteur](../package/rc-coordinate-development/references/engine.md) ; ce parcours n'a pas été éprouvé sur un registre réel dans cet état.

## Ce que le paquet ne fait pas

Sans le garde de lancement, ou avec un pilote qui n'est pas un modèle Claude, rien n'empêche de déléguer hors registre : la tenue du registre repose alors sur le pilote, et les habitudes de ce guide sont la seule protection. `rc_state.py check` ne signale pas un registre arrêté. Les skills ne créent pas non plus de service de réveil ni d'ordonnanceur ; ils utilisent ceux que l'hôte expose.
