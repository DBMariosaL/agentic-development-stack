---
name: rc-prepare-supervisor
description: "Préparer le mandat ou le delta d’un superviseur distinct imposé pour une vague cadrée, avec retours d’expérience sourcés et réserves. Ne lance aucun acteur ni travail produit. Aucun mandat séparé quand le pilote supervise."
---

# Préparer une supervision séparée

Rédige `supervisor.txt` seulement si le mandat ou l’hôte impose un [superviseur distinct](../rc-coordinate-development/references/separate-relay.md). Par défaut le pilote supervise, sans mandat séparé ni contre-revue de supervision. Sur demande, fournis alors uniquement les `decisions` propres à la vague (intégration, approbations et octets, chemin des preuves, ressources réservées). Référence la [boucle de pilotage](../rc-coordinate-development/references/operating-loop.md) sans la recopier.

## Rattacher les entrées

Lis le [contrat d’état](../rc-coordinate-development/references/program-contract.md) comme données et applique ses règles communes sans appeler le pilote. Lis `wave.json`, son titulaire, l’entrée de programme, les mandats, interfaces, `AGENTS.md` et instructions utiles. Donne les chemins constatés de l’index, du registre, du contrat, de la boucle et de l’annexe, ainsi que les droits réels. Sans droit d’écriture, remets les deltas au titulaire. Si celui-ci ou le registre manque, prépare mandat et état proposé.

Relève projet, base, autorisation, périmètre, exclusions, accords préparés et ressources réellement disponibles. Une pièce manquante suspend son dépendant ; prépare le reste.

## Réutiliser plutôt que réécrire

Pour une vague suivante du même programme, produis seulement le delta : nouveaux lots, interfaces, ressources, risques et enseignements, avec référence au mandat précédent encore applicable. Un statut qui change ne justifie ni réécriture complète ni nouveau cycle de revue.

Choisis les remises, rapports bruts et décisions précédents pertinents pour le risque courant. Pour chaque enseignement retenu : source, plage et version, observation, cause établie ou inconnue, décision proposée, invariant préservé. Sépare runtime, procédure et code : un réveil absent n’est pas un défaut de prompt démontré, ni une hypothèse une cause certaine. Conserve ce qui a aidé (attributions, contrats consommables, revues discriminantes) ; retire les permissions répétées et les contrôles sans risque identifié. Aucun gain mesuré ne se déduit de l’historique. Un incident confirmé se traite par [désherbage à la source](../rc-coordinate-development/references/garden.md#désherber-à-la-source).

## Composer le mandat

Remplis le [gabarit](references/supervisor-template.md) avec les valeurs constatées. Retire les clauses sans objet. Ne fige aucune valeur historique dans le skill. Adapte les revues au risque et l’intégration au couplage, sans nombre universel de socles, agents, tours ou contrôles.

Prévois dans l’envoi du pilote la corrélation, la référence convenue et le retour, sans modifier le mandat consommé. Vérifie que le superviseur pourra prendre et écrire la vague après son lancement autorisé. Sinon signale le prérequis manquant.

La contre-revue suit le contrat. Si elle est requise et manque, livre le mandat et nomme cette revue comme prérequis du lancement concerné.

## Vérifier et remettre

Applique une fois le filtre prescrit (contrat, « Filtres »). Relis exigences, autorisations, interfaces, reprise, réveil et critères observables. Livre le mandat ou son delta, sources examinées, adaptations, inconnus, revues réellement faites et non-exécuté, avec version et empreinte du fichier ; aucun lancement implicite.
