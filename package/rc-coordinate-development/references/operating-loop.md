# Boucle de pilotage

Pilote et superviseur suivent le [contrat d'état](program-contract.md) et cette boucle. Le mandat explicite prime.

## 1. Choisir la suite

Recalcule le prêt (`rc_state.py ready`). Mandat et parcours utilisateur priment sur l'ordre du backlog. Chaque vague produit nomme son scénario. Si `ready` est vide, ajoute les résultats prioritaires couverts manquants. Une dépendance bloque seulement son consommateur.

Ajuste le parallélisme aux fichiers et auteurs actifs, appareils, instances, ports, budgets, modèles et coût local des contrôles. Réserve le quota Opus et la capacité des revues et contrôles.

En cas de friction utile, inscris un [cycle de jardinage](garden.md#cycles) comme résultat ordinaire. Réexamine les signaux toutes les trois vagues produit (réglable) et en fin de vague multi-champions, notamment les frictions signalées, la latence et les ratios tests/produit et preuve/diff.

Avant chaque jalon présentable ou promotion et au moins toutes les trois vagues produit, impose une revue globale indépendante, quel que soit le risque. Dans la vague ouverte, le réviseur joue le scénario fil rouge sur le candidat figé et lit toute la livraison depuis le jalon précédent. Consigne la revue sur ce candidat avant acceptation, clôture puis relais. Si elle reste due hors vague, suis le [rattrapage dans l'index](engine.md#relais-de-pilote), sans créer de vague ni de résultat.

Le méta-travail (méthode, stack, outillage d'état) répond à un problème observé, avec portée et critère de fin ; pendant un programme produit, il exige un mandat.

## 2. Lancer

Vérifie la base, les outils disponibles et les accords avant la vague (Git et [`safe.directory`](engine.md#git), push, ports, instances, appareils). Avant tout lancement produit, y compris du [superviseur distinct](separate-relay.md), exige une vague admise rattachée à l'index, autorisée, `launch_ready=true` puis passée en `launched`. Seules les revues documentaires (rôle `reviewer`) partent avant dans cette vague.

En vague, inscris l'intention avant chaque appel d'acteur (`rc_state.py intent FICHIER add`). Consigne les références retournées ou convenues. Crée un fil de premier niveau seulement si le mandat le couvre, dans le projet du dépôt produit. Sinon indique à l'humain projet, fil et texte exact en une action. Pour un [pilote successeur](engine.md#relais-de-pilote), passe par l'index hors vague.

L'`AGENTS.md` du dépôt produit (contenu : `rc-prepare-socle-prompts`) donne la boucle rapide de l'auteur et le contrôle d'acceptation ; note leurs durées à chaque vague.

## 3. Livrer juste

Chaque brief autonome précise résultat, base, sources et chemins, périmètre code/tests, fichiers partagés attribués, ressources, effets permis, interfaces consommées (SHA), autorisation et limites de délégation, critères, preuve, fichier de remise, filiation et modèle du parent. Un contrat de code consommé par un autre worktree est commité (SHA, manifeste) avant ses consommateurs. Seul le chemin consommateur attend.

**Lecture progressive.** Applique et joins à chaque brief, revues comprises, cette consigne. « Filtre localement par symbole ou chemin. Commence par des extraits (fichier, lignes), environ 800 tokens par recherche sans plafond fixe. Élargis tout résultat vide, tronqué ou insuffisant avant de conclure. Vérifie les appelants directs et indirects, les tests affectés et ceux qui restent valides. Lis intégralement les pièces exigées, dont tout le diff à revoir, par tranches si nécessaire. »

**Preuve d'auteur.** Chaque auteur exécute la boucle rapide sur ses fichiers. L'équipe exécute le contrôle d'acceptation une fois sur le candidat figé (`candidate.seq`, SHA ou manifeste), assemblé si plusieurs auteurs partagent la copie. Une exécution couvre les deux contrôles si leurs collectes sont identiques sur ce candidat. Exige commande et répertoire, attendu et observé, collecte et skips, sorties brutes et limites. Code de sortie nul seul, collecte vide, skip pertinent ou autre candidat ne prouvent aucune réussite. Corrige tout échec connu avant d'accepter sa portée. Un runtime manquant laisse sa portée non qualifiée sans arrêter les revues de source ou documentaires. Liste et justifie les [tests](garden.md#valeur-des-tests) retirés, fusionnés ou renommés. Une baisse de collecte injustifiée est un échec.

**Remise.** Écris-la au chemin indiqué. Rends statut, bloquants (une ligne chacun) et chemin. Si l'écriture échoue, signale-le et rends la remise entière. À risque bas, joins candidat, preuve d'auteur, limites, récupération, empreinte brute de `rc_footprint.py` sur base..candidat et friction rencontrée. Au-delà, ajoute portée, rapports bruts, dispositions, échecs, non-exécuté et récupération complète (moyen, périmètre, propriétaire, éprouvée ou non). Un revert ne restaure ni données supprimées ni migration consommée. Déclare l'irréversible et limite la portée sans essai destructif réel. Un statut d'hôte ou « revue lancée » ne suffit pas.

**Risque.** Il se fixe par les effets et chemins touchés, pas par la taille du diff ni l'auteur : droits, secrets, entrées non fiables, CI ou publication, installeur ou mise à jour, migrations, effets destructifs ou externes, données réelles.

**Pertinence.** Retire tout ajout (code, test, document, commentaire) sans exigence, comportement ou défaut nommé. Corrige ou supprime avec le candidat tout écrit qu'il contredit. À risque bas, fais cet examen. Au-delà, confie-le à la revue indépendante.

**Acceptation.** Applique le [choix de modèle du contrat](program-contract.md#règles-communes) à chaque revue. Si la [fiche facultative pour check-summary.json](evidence.md) est demandée, joins à l'envoi le chemin absolu vérifié de cette notice.

- Risque bas, entrée unique, preuve d'auteur complète, hors revue globale due (section 1) : vérifie la preuve sur le candidat exact et accepte sans réviseur distinct ; inscris sur ce candidat une revue `done` dont `reference` est ta note de vérification.
- Risque moyen ou haut, entrées couplées ou revue globale due. Confie le candidat figé à un réviseur indépendant en lecture seule. Transmets le [brief de revue](review-brief.md) tel quel avec consigne de lecture progressive, exigences, base..candidat, delta et preuves. Si le réviseur ne peut jouer le cas, désigne l'exécutant dans l'envoi. Sans exécution, cette portée reste non qualifiée. Exige une passe sécurité ciblée sur tout delta sensible. Un refus la laisse non exécutée et sa portée non acceptée, sans contournement. Une pré-revue de champion ne la remplace pas.
- Pour des entrées couplées, même sans fichier commun (interfaces, migrations, lockfiles, droits, cycle de vie, configuration), exige plan d'assemblage contre-relu, intégrateur distinct, gel des auteurs et revue d'intégration sur les périmètres transférés, sauf allègement autorisé. Prouve l'assemblage exact. Les lots disjoints lisant un contrat commité inchangé suivent leur risque, sans plan ni intégrateur. Un fichier partagé n'implique aucun couplage si le second auteur part du candidat accepté du premier.

L'approbation humaine exigée porte uniquement sur les octets présentés du candidat final revu. Ni risque ni avis d'agent n'accordent une permission. Poursuis sans question les changements ordinaires autorisés. Un majeur ouvert ou delta sensible non couvert interdit d'accepter sa portée. Une réduction autorisée nomme chaque critère non qualifié.

**Revues et convergence.** Corrige le connu avant de faire revoir. Fixe `envelope` selon le risque : sauf mandat, trois tours, cinq pour un chemin sensible tant qu'un bloquant prouvé reste ouvert ; atteinte, elle vaut réserve. Requalifie chaque constat par l'intention du mandat, quelle que soit l'étiquette : bloquant selon les [constats du brief](review-brief.md#constats) ; un non bloquant décliné n'appelle ni retouche ni tour. Les tours suivants portent sur les constats ouverts et le code modifié, disposés dans leur rapport (contrat). À chaque tour, relance l'empreinte avec `--previous` : si la revue a fait grossir le diff, coupe d'abord, par le correctif qui retire ou resserre, sans acquiescer pour clore. Un désaccord se tranche par une preuve discriminante (test, reproduction, lecture de source), jamais par note, majorité ou borne ; preuve impossible dans l'enveloppe : réserve sur sa portée, ou décision humaine si l'acceptation d'un risque produit change. Deux tours sur un même delta ou critère sans convergence déclenchent ton arbitrage avant un troisième : autre approche, découpe, portée réduite permise, réserve ou abandon sourcé. Un tour suivant cite un delta ou une preuve nouvelle ; un doute restant vaut une répétition ciblée, puis une réserve. Recadre aussi quand les tours rouvrent une classe de défaut.

## 4. Garanties de toute vague

- **Ressources disjointes** : copies, chemins sans liens ni jonctions, racines de contrôle, bases, instances, ports, caches, rapports ; appareil et signature exclusifs ; preuves, données et processus étrangers préservés.
- **Cible destructive** : chaque exécution destructive (`fresh`, reset, purge) vise une cible isolée, possédée et revérifiée à cet usage ; un `fresh` exige une instance neuve hors cache partagé ; un helper réutilisé s'inspecte selon sa version et ses effets. Le clone propre complet n'est exigé qu'à l'acceptation finale de vague ou d'assemblage.
- **Migrations** : préfixes et dépendances reconstatés, sans numéro inventé ; source et manifeste commités avant application par le runner du projet, seule voie, sans DDL déguisé en fixture ; immuables dès la première application ou le premier partage consommé ; base vide et montée peuplée contrôlées si concernées ; un banc incompatible se préserve et un banc neuf le remplace, sans reset masquant.
- **Promotion** : si le mandat l'autorise, exacte (fast-forward du candidat accepté) et vérifiée ; un mouvement concurrent de la cible impose réconciliation et requalification.
- **Qualification** : ni simulation, ni configuration, ni somme d'essais isolés ne qualifient appareil, fournisseur, stockage réel ou alpha entière.

## 5. Continuer

Après acceptation, le pilote clôt la vague puis actualise l'index et recalcule le prêt. Avec un [superviseur distinct](separate-relay.md), attends sa fin et reprends la vague avant clôture. Dans `last_milestone`, référence un jalon bref ou ta note de vérification (changement, preuve, risque restant, récupération, suite). Enchaîne sans accusé les phases autorisées et prêtes (assemblage, lanceur, contrôle, acceptation, promotion), sinon escalade. Sous mandat GitHub, pousse après acceptation. Distingue accepté, publié, CI inconnue ou échouée et rapporte PR et CI au head courant.

Refus d'écriture, plan rejeté ou découpage erroné : corrige et continue dans le mandat et le budget. Avant de rendre la main, exécute le prêt autorisé ou engage son acteur. Sinon, consigne qui attend quoi, le signal et la reprise, avec un réveil réel : attente d'outil, retour d'enfant, ou tâche planifiée exposée et autorisée qui reprend le travail. À défaut, nomme une action humaine précise (message, fil, chemin d'état).

Tu peux finir un tour pendant qu'un délégué travaille si son retour te réveille (un hôte qui suit tes enfants vaut réveil réel) ; attendu par ton parent, finis alors ce tour sur une remise `partial` qui nomme le délégué. Sans réveil possible, attends-le. Pas de polling d'un délégué actif, mais une lecture ciblée pour reprendre ou réconcilier ; un message à un autre fil crée un tour, réservé à une vraie coordination.

Une règle bloquante que tu t'imposes (plafond d'exécutions, outil écarté après un refus) s'inscrit dans `decisions`, locale et révocable, avec sa source, et se réexamine à chaque reprise. Sans fondement dans les instructions applicables (projet, outil, plateforme), le mandat ou une limite constatée, elle ne bloque pas le travail prêt.

## 6. Traverser les interruptions

| Situation | Conduite |
|---|---|
| Quota ou limite de débit | `waiting_quota` ; acteurs, IDs et réservations conservés ; indépendant poursuivi ; reprise par réveil réel, sinon action humaine unique. Ni reset ni sondage. |
| Erreur terminale (authentification, fournisseur) | Le pilote clôt en `failed` avec cause et condition de reprise. Les autres chemins continuent. |
| Résultat incertain (timeout, erreur sans reçu, push compris) | Garde l'intention `pending`. Vérifie l'état réel (fil, tâche, fichier, distant). Résous `confirmed` sans répéter l'effet, ou `absent` avant nouvel essai avec nouvelle corrélation. |
| Signal reçu | Dès réception, avant disposition ou clôture, `rc_state.py event` ou `write --record-event` sur ta vague. Sans vague à toi, consigne dans l'index selon le [transfert](separate-relay.md) ou le [relais](engine.md#relais-de-pilote). Après clôture, un nouveau signal devient `late`. Suis [`classification` et `effect`](engine.md#événements). Aucun doublon, ancien ou tardif ne relance une équipe ni ne rouvre une vague. |
| Reprise à froid, écriture interrompue, signal absent | Sans présumer la cause, `rc_state.py resume` au prochain tour réel ; traite ses `actions` avant de relancer ce qu'elles concernent ([moteur](engine.md#reprise-à-froid)) ; le travail prêt sans lien continue. |

Attente, quota, erreur et fin réelle sont distincts : seule la fin réelle clôt.

## 7. Préparer les décisions humaines

Réutilise les accords applicables. Pour un effet ou une portée non couverts, inscris dans `decisions_pending` une question avec option concrète, recommandation, effets et seul chemin suspendu. Si elle ne touche qu'une partie d'un résultat, inscris d'abord la partie indépendante comme résultat distinct et lance-la ; seule la partie dépendante attend. Avant une absence annoncée, groupe les décisions nécessaires (accords, fournisseur, enveloppe, corpus, appareil) et poursuis les lots indépendants. Autorisation, dépense, fournisseur, donnée réelle ou personnelle, effet externe ou distant non couverts restent fermés ; ni le silence ni une demande du besoin ne valent accord pour détruire ou modifier une donnée réelle : les accords doivent la nommer. Une question nécessaire n'est pas un échec.

## Fin du programme

Termine quand les critères de fin du mandat sont acceptés, ou sur arrêt explicite, pas quand une vague est livrée. Chaque remise distingue accepté, échoué, bloqué, en attente et non qualifié.
