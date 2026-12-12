# Fiche facultative de vérification

Sur demande pour une revue ou si le mandat le prévoit, le pilote ou le réviseur lance la commande ci-dessous sur chaque exécution utile. Sinon, conserve la revue ordinaire. Aucun service, installation supplémentaire, écriture au registre ou changement des permissions. N’exécute aucun script de l’archive.

Depuis le dossier installé de `rc-coordinate-development`, sur une archive locale figée sans lien ni jonction, indique le dossier contenant `check-summary.json`. Fournis les identifiants complets attendus depuis la référence indépendante du candidat et son arbre Git (`git rev-parse <commit>^{tree}`). Ne les déduis pas du rapport. Pour un échec antérieur, prends le candidat de cet essai.

```text
python -I -S -B scripts/rc_evidence.py DOSSIER --commit COMMIT --tree ARBRE
```

Pour contrôler aussi la remise du candidat de clôture, ajoute `--wave DOSSIER_VAGUE --wave-sha256 EMPREINTE`. Prends l’empreinte de `wave.json` dans l’entrée correspondante de l’index, sous `closure.wave.sha256` ou `acceptance.source.sha256`. Vérifie sa révision et le candidat attendu. Relance la vérification si le candidat, la remise ou les rapports changent.

## Périmètre

Le plan ordonné de 22 étapes est fixé dans `PLAN` du script. Vérifie que le mandat et le contrôleur du projet prévoient ce plan. Deux formats sont reconnus en UTF-8.

- `controle-…-run-ID`, `relance-db-upgrade-…-run-ID` ou `db-tests-…-run-ID`, avec état et console voisins et double JSON pour les contrôles généraux.
- `rapports-ID` avec `etat.txt`, `console.log`, `latest.json` et `SHA256-G1.txt` voisins. Seuls les fichiers lus sont rapprochés du manifeste.

La fiche JSON distingue le résultat déclaré (`reported`), les contradictions (`alerts`) et les limites (`limits`). Elle vérifie l’identité, la propreté déclarée, les étapes, durées, totaux et code de fin, et recompte les assertions de `vitest-unit.json` quand l’étape unitaire réussit.

| Code du script | Interprétation |
|---|---|
| 0 | Rapport complet cohérent sur ces points. |
| 1 | Écart documentaire à résoudre sur les pièces natives. |
| 2 | Argument invalide, pièce absente, illisible ou format non pris en charge. Reprends la lecture directe. |
| 3 | Échec ou contrôle partiel documenté. Les étapes omises restent non qualifiées. |

Recoupe les alertes, la dernière exécution et les causes d’échec avec les originaux. Une tête finale non consignée (`final_head_not_recorded`) reste inconnue. Un écart de durée ne prouve aucune panne. Les empreintes ne démontrent ni provenance indépendante, ni exécution réelle, ni couverture fonctionnelle. Contrôle séparément les exclusions, changements de tests, autres preuves requises et autorisations. Conserve la revue indépendante et les règles d’acceptation ordinaires. Cite les pièces et les écarts utiles sans recopier la fiche.
