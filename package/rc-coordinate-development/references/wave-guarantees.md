# Cible destructive, migrations, promotion — annexe de la boucle

À lire avant toute exécution destructive, toute migration à préparer, attribuer ou appliquer et toute promotion. Renvoi depuis les [garanties de toute vague](operating-loop.md#4-garanties-de-toute-vague), qui gardent ressources disjointes et qualification.

- **Cible destructive** : chaque exécution destructive (`fresh`, reset, purge) vise une cible isolée, possédée et revérifiée à cet usage ; un `fresh` exige une instance neuve hors cache partagé ; un helper réutilisé s'inspecte selon sa version et ses effets. Le clone propre complet n'est exigé qu'à l'acceptation finale de vague ou d'assemblage.
- **Migrations** : préfixes et dépendances reconstatés, sans numéro inventé ; source et manifeste commités avant application par le runner du projet, seule voie, sans DDL déguisé en fixture ; immuables dès la première application ou le premier partage consommé ; base vide et montée peuplée contrôlées si concernées ; un banc incompatible se préserve et un banc neuf le remplace, sans reset masquant.
- **Promotion** : si le mandat l'autorise, exacte (fast-forward du candidat accepté) et vérifiée ; un mouvement concurrent de la cible impose réconciliation et requalification.
