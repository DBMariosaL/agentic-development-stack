# Fiche facultative de vérification

Sur demande ou mandat uniquement, pour les deux formats de `check-summary.json` du plan de 22 étapes (`PLAN`). Sinon, lis directement les pièces. Aucun service, installation, écriture au registre ou permission supplémentaire. N’exécute aucun script de l’archive.

Depuis `rc-coordinate-development`, indique le dossier de `check-summary.json` dans une archive locale figée sans lien ni jonction. Pour chaque essai, même antérieur, prends le commit complet et son arbre (`git rev-parse <commit>^{tree}`) dans une référence indépendante du rapport.

```text
python -I -S -B scripts/rc_evidence.py DOSSIER --commit COMMIT --tree ARBRE
```

Pour vérifier la remise, ajoute `--wave DOSSIER_VAGUE --wave-sha256 EMPREINTE`. Utilise le SHA-256 de `wave.json` conservé indépendamment à la clôture, jamais celui recalculé sur la copie reçue. Le moteur ne renseigne ni `closure.wave.sha256` ni `acceptance.source.sha256`. Sans référence, omets les deux options et signale `wave_not_checked`. Vérifie révision et candidat. Recommence après changement de candidat, remise ou rapports.

## Périmètre

Vérifie le plan convenu et l’un des formats UTF-8 suivants.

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
