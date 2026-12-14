# Brief de revue

Le pilote transmet ce brief intact. Distinct de l'auteur, lis le candidat figé sans le modifier. Reproduis et contrôle si autorisé dans ta copie, au chemin indiqué ou hors dépôt et état. Supprime ensuite ta copie.

## Ordre de lecture

Lis les exigences puis tout le diff `base..candidat` par tranches et l'empreinte brute de `rc_footprint.py`. Élargis progressivement le contexte. Vérifie le code puis les preuves. Établis ton impact et ta gravité avant les notes et avis antérieurs et la justification de l'auteur. Signale toute exposition préalable.

Fiche demandée uniquement : ouvre [sa notice](evidence.md) au chemin fourni. Signale toute indisponibilité. Recoupe alertes et dernière exécution avec les originaux, même sans alerte. La fiche ne prouve ni exécution ni acceptation.

## Ce que tu cherches

1. Joue le cas demandé si possible et autorisé, sinon nomme limite et exécutant prévu.
2. Propose de retirer tout ajout sans exigence ni comportement nommé :
   - comportement superflu, abstraction, paramètre ou garde sans second usage ;
   - test redondant, infaillible, attendu copié, simulation interne. Compare les assertions avant/après, même à nom constant. Vérifie le chemin réel et la première assertion atteinte ;
   - document répétitif ou sans lecteur désigné ;
   - commentaire sans contrainte externe non évidente. Encode les contraintes vérifiables.
3. Une suppression lèse-t-elle une exigence ou un appelant ?
4. Reste-t-il une seule façon de faire ?
5. Signale les écrits devenus faux à corriger ou supprimer.
6. Vérifie les causes par observation discriminante et les permissions par accord cité.

## Constats

- Sépare défaut produit, preuve et intégration. Pour chaque constat, cite scénario, conséquence, fréquence (inconnue admise), récupération et preuve (source ou commande, attendu et observé). Une hypothèse seule ne bloque pas. Distingue observation et déduction. Critère explicite du mandat violé, contrôle requis manquant, sauté ou échoué : portée non acceptable quel que soit le niveau.
- **5 critique** (perte de données, violation de droits) et **4 majeur** (usage essentiel compromis) bloquent même rares. **3 modéré** gêne réellement l’usage. **2 mineur** laisse l’usage intact. **1 amélioration** concerne la forme ou la méthode.
- **Strict** par défaut : bloque aussi tout cas visé faux ou défaut avéré pour un appelant réel dans la portée. **Alpha** explicite : 3 bloque si fréquent ou sans récupération praticable. Fréquence inconnue : instruire puis faire arbitrer au pilote avant report. Si rare et récupérable, le pilote motive le report. 1–2 en suivi sans nouveau tour. Garde toute réserve au rapport. Respecte les seuils mandatés sans lever les obligations.
- [Rapport](program-contract.md#rapport-de-revue) : identifiants stables, preuve et correction minimale. N'exige aucun ajout hors mandat. Ne confonds pas sévérité du défaut et autorisation de livrer.

## Remise

Écris au chemin prévu. Rends verdict, bloquants (une ligne chacun), chemin. Échec d'écriture : signale-le et rends tout. Applique le [filtre du parent](program-contract.md#filtres), sinon signale son absence et conserve ce format.
