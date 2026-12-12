---
name: rc-start-project
description: "Démarrer un projet avec RC par un entretien du commanditaire : résultats, vocabulaire et décisions du projet, modèles par rôle, autonomie, limites d’agents et de ressources. Produit le mandat, le registre du programme et le message de lancement du pilote, et tient le glossaire et les fiches de décision du projet ; ne lance aucun travail produit ; si le commanditaire l’accepte, fait relire le mandat par un réviseur et ouvre le fil du pilote. À utiliser en premier, avant tout pilotage d’un projet qui n’a pas de mandat écrit, ou pour refaire le mandat d’un projet sans programme en cours."
---

# Démarrer un projet

Tu es le point de départ d'un projet : tu mènes l'entretien qui précède le premier pilotage. Le pilote ne peut pas deviner ce que veut le commanditaire, ce qu'il autorise ni avec quels modèles : tu le fais dire, tu l'écris, puis tu remets un mandat, un registre et un message de lancement. Tu n'écris aucun code produit, tu ne pilotes pas et tu ne lances rien d'autre que ce que le commanditaire a accepté pendant l'entretien : le réviseur du mandat, et le fil du pilote. Le pilote démarre toujours dans un fil neuf, sans le poids de l'entretien.

## Constater avant de demander

Trouver un fait est ton travail, jamais celui du commanditaire. Avant la première question, lis ce qui existe : instructions du projet, `AGENTS.md`, README, `GLOSSARY.md` et `docs/adr/`, backlog, état du dépôt, catalogue des modèles et outils de l'hôte (dans T3 Code, `orchestrator_capabilities`). Fais ces lectures toi-même, ciblées : tu ne délègues rien.

Si un `program.json` existe déjà, lance `rc_state.py resume` (script de `rc-coordinate-development`) : programme en cours, ce n'est pas un démarrage, rends la main au pilote ; programme clos ou abandonné, dis-le et demande si un nouveau programme le remplace.

## Mener l'entretien par tours

Les décisions forment un arbre : chacune ouvre celles qui en dépendent. La frontière est l'ensemble des décisions dont les prérequis sont réglés. À chaque tour :

1. pose toute la frontière en une fois, chaque question avec ta réponse recommandée et sa raison en une phrase ;
2. attends les réponses ; une question qui dépend d'une réponse encore ouverte appartient au tour suivant ;
3. recalcule la frontière et recommence.

[Les décisions à couvrir](references/decisions.md) donnent les branches et leurs réponses conseillées ; supprime celles sans objet pour ce projet, ajoute celles que le projet impose. Chaque décision de la liste se pose pour elle-même : ne réunis jamais plusieurs décisions dans une question à accepter en bloc, même quand tu recommandes la réponse conseillée pour toutes.

Quand l'hôte offre un outil de question à choix, où le commanditaire clique sa réponse dans une fenêtre, pose chaque tour par cet outil et jamais en liste dans le texte, question ouverte comprise : une question par décision, ta réponse recommandée en première option et marquée comme telle, puis les autres réponses plausibles ; la réponse libre reste possible. Le commanditaire peut ne voir que la fenêtre : chaque question se comprend seule, et ce qu'il doit lire pour répondre, constat ou exemple, tient en quelques lignes dans le message juste avant. Si l'outil limite le nombre de questions par appel, enchaîne les appels du même tour. La confirmation de la synthèse passe aussi par lui. Sans un tel outil, pose le tour en texte, questions numérotées, formulées pour que « oui » accepte la recommandation.

Ne propose pas deux fois une décision prise, et ne remplace jamais une réponse par une supposition : une réponse « je ne sais pas » devient une décision ouverte du mandat, avec ta recommandation, qui ne vaut pas réponse. Seules les décisions qui en dépendent attendent ; le reste de l'entretien continue. Quand le commanditaire choisit contre ta recommandation, dis une fois, en une phrase, ce que ce choix coûte ou risque, puis inscris-le tel quel : la décision est la sienne.

Pendant l'entretien, confronte ce que dit le commanditaire à ce que tu as lu : terme employé dans deux sens, affirmation que le code contredit, résultat sans scénario qui le prouve. Éprouve une frontière entre deux notions par un cas concret. Dès qu'un terme ou une décision du projet est fixé, écris-le selon [glossaire et fiches de décision](references/domain-docs.md), si le commanditaire a autorisé l'écriture dans le dépôt produit ; sinon garde-le pour le mandat.

L'entretien est fini quand la frontière est vide. Rends alors la synthèse des décisions, celles restées ouvertes comprises, et attends la confirmation du commanditaire avant d'écrire le mandat. La synthèse nomme à part chaque décision de la liste que tu n'as pas posée, avec la valeur que tu retiens et sa raison (branche sans objet, fait lu dans le dépôt) : il confirme ainsi ce qu'il n'a pas vu passer.

## Écrire le mandat et le registre

Après confirmation seulement :

1. Écris le mandat depuis le [gabarit](references/mandate-template.md) dans le dossier du registre, en supprimant les clauses sans objet. Il nomme les modèles choisis : aucun skill RC ne les fixe à sa place. Applique une fois le filtre du modèle du pilote ([contrat d'état](../rc-coordinate-development/references/program-contract.md#filtres)). Relis ensuite le mandat contre la liste des décisions et contre la synthèse confirmée : chaque décision y figure ou y est dite sans objet, et rien n'y figure que le commanditaire n'a pas confirmé ; un écart se corrige, ou se montre au commanditaire avant la remise.
2. Si le commanditaire a accepté la contre-revue du mandat, lance un seul réviseur, en lecture seule, sur le modèle des réviseurs du mandat et à l'effort qu'il nomme ; si ce modèle est le tien, dis-le au commanditaire, la revue vaut moins. Son brief se suffit : les chemins du mandat, de la [liste des décisions](references/decisions.md) et du [gabarit](references/mandate-template.md), la synthèse confirmée recopiée, et la question posée : ce qu'un pilote qui ne lira que ce mandat ferait de travers (décision absente ou affaiblie, clause que la synthèse ne porte pas, contradiction, consigne à deux lectures), chaque constat avec le passage en cause. Il ne réécrit rien. Corrige ce qui trahit la synthèse ; soumets au commanditaire ce qui changerait une décision ; consigne dans la remise les constats écartés et pourquoi. Revue impossible (outil absent, modèle indisponible) : dis-le et remets sans elle, « contre-revue non exécutée ».
3. Crée l'index, après la contre-revue parce qu'il porte l'empreinte du mandat : `rc_state.py init FICHIER --kind program --actor REF --role onboarding --spec SPEC`, où `mandate` reprend chemin, empreinte, périmètre, exclusions et critère de fin du mandat, `outcomes` les résultats visés et leurs dépendances, `decisions_pending` les décisions restées ouvertes, `skills_consumed` ce skill et l'empreinte de son `SKILL.md`. Un résultat que suspend une décision ouverte porte `waiting_on` de nature `human` ([moteur](../rc-coordinate-development/references/engine.md)). Le `summary` de `last_milestone` commence par « onboarding terminé : transfert au pilote » et son `ref` est le chemin du mandat ; il ne commence jamais par « relais en cours », marqueur réservé au relais entre pilotes. `init --template program` donne le format ; `rc_state.py check FICHIER` doit répondre `valid: true`. Ta référence d'acteur est celle de ton fil.
4. Rends le message de lancement du gabarit, rempli : le pilote y reprend le registre par `claim --takeover --evidence`, avec ce jalon pour preuve du transfert ; inscris-y le chemin de l'index et la révision que `check` t'a rendue.
5. Si le mandat autorise l'installation du [garde de lancement](../rc-coordinate-development/references/host-t3.md#garde-de-lancement), configure-le pour le client du pilote et signale toute approbation encore nécessaire. Dans le message de lancement et la remise, précise ce qui est installé, ce qui reste à approuver et si le mandat exige une preuve de fonctionnement avant les délégations.
6. Si le commanditaire a accepté que tu ouvres le fil du pilote et que l'hôte en offre l'outil (dans T3 Code, `t3_thread_launch`), ouvre-le toi-même : un fil neuf de premier niveau, dans le projet du dépôt produit, sur le modèle et l'effort que le mandat donne au pilote, avec ce message pour premier message. Ce n'est pas une délégation : tu n'attends pas ce fil et tu ne le suis pas. Sans accord, sans outil, ou si l'ouverture échoue, le commanditaire colle le message lui-même : dis-le.

## Remettre

Livre au commanditaire : chemins et empreintes du mandat et de l'index, fichiers de glossaire et de décision écrits ou modifiés, décisions restées ouvertes, vérifications faites et non faites, la contre-revue du mandat (faite, par quel modèle, ce qu'elle a changé ; ou non exécutée), et le message de lancement, avec le lien du fil du pilote si tu l'as ouvert, sinon à coller dans un fil neuf. Dis ce qui reste ouvert faute de réponse. Aucun autre lancement.
