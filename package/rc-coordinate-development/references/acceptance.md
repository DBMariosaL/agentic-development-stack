# Acceptation, revues et convergence — annexe de la boucle

À lire dès le cadrage d'entrées couplées, avant qu'un candidat ne soit à accepter, qu'une revue de candidat ne soit à lancer ou à arbitrer, qu'un nouveau tour ne soit envisagé ou qu'un rapport de revue ne soit à écrire, lire ou disposer. Renvois depuis la [boucle](operating-loop.md#3-livrer-juste) et le [contrat](program-contract.md#rapport-de-revue), dont le risque, la preuve d'auteur et la remise restent la base.

## Acceptation

Applique le [choix de modèle du contrat](program-contract.md#règles-communes) à chaque revue. Si la [fiche facultative pour check-summary.json](evidence.md) est demandée, joins à l'envoi le chemin absolu vérifié de cette notice.

- Risque bas, entrée unique, preuve d'auteur complète, hors revue globale due (boucle, section 1) : vérifie la preuve sur le candidat exact et accepte sans réviseur distinct ; inscris sur ce candidat une revue `done` dont `reference` est ta note de vérification.
- Risque moyen ou haut, entrées couplées ou revue globale due : réviseur indépendant en lecture seule sur candidat figé. Transmets le [brief de revue](review-brief.md) intact, lecture progressive, profil, exigences, base..candidat, delta et preuves, sans suggérer de verdict. S'il ne peut jouer le cas, nomme l'exécutant. Sans exécution, portée non qualifiée. Exige une passe sécurité ciblée sur tout delta sensible. Refus : portée non acceptée, sans contournement ni substitution par une pré-revue.
- Pour des entrées couplées, même sans fichier commun (interfaces, migrations, lockfiles, droits, cycle de vie, configuration), exige plan d'assemblage contre-relu, intégrateur distinct, gel des auteurs et revue d'intégration sur les périmètres transférés, sauf allègement autorisé. Prouve l'assemblage exact. Les lots disjoints lisant un contrat commité inchangé suivent leur risque, sans plan ni intégrateur. Un fichier partagé n'implique aucun couplage si le second auteur part du candidat accepté du premier.

Toute approbation humaine exigée vise les seuls octets présentés du candidat final revu. Ni risque ni avis ne donnent permission. N'accepte aucune portée avec bloquant ouvert ou delta sensible non couvert. Toute réduction autorisée nomme les critères non qualifiés. Le clone propre complet n'est exigé qu'à l'acceptation finale de vague ou d'assemblage.

## Revues et convergence

Arbitre selon le [barème](review-brief.md#constats) du mandat. Distingue produit, preuve et intégration. Un non bloquant décliné ne justifie aucun tour. Corrige les bloquants connus avant renvoi. Même si seules les preuves changent, revois le delta et rejoue le contrôle final requis sur le candidat exact. Toute nouvelle passe cite un delta ou une preuve nouvelle et couvre les constats ouverts et les changements. Relance l'empreinte avec `--previous` et réduis d'abord toute croissance injustifiée.

Suis chaque problème dans son rapport par scénario et invariant, même après relais. Après deux tours sans convergence sur le même problème, regroupe les variantes. Avant un troisième et à chaque récidive, consigne dans `decisions` l'approche abandonnée, la nouvelle et la preuve discriminante (reproduction, test ou source), sinon découpe, réduis si autorisé ou suspends la portée. Changer de candidat ne remet aucun compteur à zéro. Fixe `envelope` selon le risque (sauf mandat, trois tours par lot, cinq sur chemin sensible avec bloquant prouvé). À la borne ou faute de preuve, motive le report admissible ou suspends la portée bloquée. Changer le risque accepté hors mandat revient au commanditaire.

## Rapport de revue

`reviews.reference` pointe au rapport résumé par `disposition`. Par problème : ID stable, scénario et invariant, historique par `candidate.seq` (persistant, variante, corrigé ou régression liée), impact, gravité motivée selon profil, origine (`introduit`, `préexistant` si exposé ou aggravé, `inconnu`), effet (`bloquant` sur portée nommée ou `non bloquant`), preuve et issue :

- `corrigé` : preuve sur le nouveau candidat ;
- `faux positif` ou `intentionnel` : réfutation, ou contrat et décision cités, sans toucher le code sain ; intentionnel ne veut pas dire sûr ;
- `doublon` : relié au constat canonique, sans second correctif ;
- `reporté` : responsable, portée, suivi, autorité si le risque l'exige ;
- `ouvert`.

Un bloquant ouvert interdit d'accepter sa portée, quels que soient votes ou tours. Réouverture sur preuve nouvelle seulement. Aucune retouche hors portée pour un non bloquant.
