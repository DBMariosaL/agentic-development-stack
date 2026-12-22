# Dépendances de filtre

Les skills RC routent leurs livrables vers des filtres (section « Filtres » du contrat d'état). Depuis la v8, ces skills sont livrés dans `package/` pour que le paquet fonctionne sans le profil personnel d'origine ; la v10 ajoute `claude-fable-prompt-optimizer` aux trois premiers, et la distribution `rc-core-with-dependencies-4` ajoute `gemini-neon-prompt-optimizer` le 16 décembre 2026.

| Skill | Fichiers | Usage dans la stack |
|---|---|---|
| `gpt-prompt-optimizer` | 15 | Prompt destiné à GPT ; remise d'un enfant à un parent GPT. |
| `claude-opus-prompt-optimizer` | 16 | Prompt destiné à Opus ; remise d'un enfant à un parent Opus. |
| `claude-fable-prompt-optimizer` | 14 | Prompt destiné à Fable ; remise d'un enfant à un parent Fable. |
| `gemini-neon-prompt-optimizer` | 3 | Prompt ou mandat destiné à Gemini 4 Neon ; remise d'un enfant à un parent Neon. |
| `unslop` | 4 | Livrable destiné à un humain ; invocation explicite seulement. |

## Opus 5.6

Depuis le 22 décembre 2026, une demande sans version vise [Opus 5.6](../package/claude-opus-prompt-optimizer/SKILL.md). Une cible explicite 5.5 ou 5 garde sa propre documentation. Le filtre ne modifie ni les affectations de modèles, ni les instructions personnelles du client. La [fiche API](../package/claude-opus-prompt-optimizer/references/opus-5-6-configuration.md) distingue les adaptations du client des conseils de rédaction pour Claude Code.

Le vérificateur signale les fichiers qui citent plusieurs modèles. Il conserve les erreurs communes à Opus 5.5 et 5.6 et demande confirmation quand la compatibilité dépend du modèle ou du fournisseur. Les en-têtes absents du fichier peuvent venir du client commun. Le contrôle du texte accepte l’option `--model 5.6` (par défaut), `5.5` ou `5`. Les avertissements ne prouvent ni la conformité ni l’efficacité du prompt.

## Origine

- Les optimiseurs GPT et Opus et le skill Unslop proviennent du profil Codex du propriétaire, relevé le 9 novembre 2026 à 09:29 UTC. Leurs deux scripts de lint de prompts reconnaissent les rubriques françaises depuis le 17 novembre. Le 1er décembre, le dépôt a mis à jour l’optimiseur GPT pour Astra 6.2 et Sol 6.2. Les [essais comparatifs](qualification.md#gpt-62-astra-et-sol) portent sur cette édition. Le 12 décembre, la mise à jour pour GPT-6.3 Astra a révisé les [sources OpenAI](../package/gpt-prompt-optimizer/references/official-sources.md), la migration et les cas de vérification. Le même skill continue de respecter les cibles 6.2 explicites.
- `claude-fable-prompt-optimizer` : repris du profil Claude du propriétaire (`%USERPROFILE%\.claude\skills`, version du 3 septembre 2026 écrite pour Fable 5.1), puis mis à jour dans ce dépôt le 16 novembre 2026 pour Fable 5.2 et Mythos 5.2, d'après la documentation d'Anthropic lue ce jour-là. Ce n'est donc pas une copie octet pour octet : ce dépôt en est la source, et `provenance.json` garde l'empreinte de chaque fichier d'origine.
- `gemini-neon-prompt-optimizer` : créé dans ce dépôt le 16 décembre 2026, d'après `provenance.json`. Son icône est partagée avec `gpt-prompt-optimizer` et il ne contient aucun script Python.
- Exclus : `gpt-prompt-optimizer/scripts/__pycache__/` (cache), archives `.zip` du profil, tout autre skill.
- Droits et origine déclarés : les optimiseurs GPT et Opus (12 novembre 2026) et l'optimiseur Fable (16 novembre 2026) ont été créés par le propriétaire du dépôt ; Unslop est une adaptation de pstack de Lauren Tan (Poteto), sous MIT. Voir [la notice tierce](../THIRD_PARTY_NOTICES.md). La révision initialement reprise d’Unslop n’est pas connue ; le rapprochement et la licence amont vérifiée sont consignés dans `provenance.json`. Une copie installée intacte est mise à jour par `rc_update.py`, une copie retouchée reste en conflit.

## Ce qui est contrôlé

`tools/validate_package.py` vérifie sur ces copies, sans les réécrire : nom et description, sous-ensemble de `agents/openai.yaml` effectivement utilisé, icônes résolues depuis la racine du skill, politique d'invocation enregistrée (Unslop non implicite et sans `default_prompt`), liens Markdown et ancres, lus sur le texte brut, exemples de code compris : toute destination, y compris le premier mot de toute ligne qui commence par `[étiquette]:`, porte un schéma, vise l'identifiant d'un titre ATX simple, ou nomme un fichier du paquet à la casse exacte, avec une ancre seulement vers un fichier Markdown, sinon elle est refusée en nommant la règle ; tout chemin `references/`, `scripts/` ou `assets/` cité, lu en entier, nomme un fichier du skill depuis sa racine ; un nom de fichier à blanc, un commentaire HTML ou un bloc HTML hors bloc de code est refusé ; compilation et imports de bibliothèque standard des scripts. Avec `--provenance`, toute modification d'octet est détectée.

`tests/package/` exécute en plus `--help` et une entrée synthétique de chacun des huit scripts, hors ligne, sans écriture. Ces contrôles ne mesurent pas la qualité des optimiseurs ; un lint de prompt ne certifie pas un prompt.

## Renvois externes et limites

- Pour GPT, la [fiche des modèles](../package/gpt-prompt-optimizer/references/current-model.md) distingue le modèle qui rédigera le prompt de celui qui l’exécutera. Un choix explicite de l’utilisateur prévaut, y compris pour un modèle plus ancien.
- Une consigne générale d'une dépendance ne prime ni le mandat ni les règles RC : un filtre ne remplace pas l'action demandée, ne change pas de modèle et ne supprime pas une revue exigée.

## Rafraîchir une dépendance

1. Copier la nouvelle version amont dans un instantané hors dépôt, avec empreintes.
2. Comparer à `package/<skill>/`, relire le diff et ses effets sur le routage RC.
3. Remplacer les fichiers, mettre à jour `provenance.json`, la politique attendue du validateur si l'amont l'a changée, puis régénérer `manifest.json` (`python -B tools/rc_update.py manifest --package package --out <nouveau-fichier>`).
4. Lancer `python -B tools/check.py` et faire contre-relire le delta avant publication. Dans un profil installé, la mise à jour passe par `rc_update.py` : une copie locale personnalisée reste en conflit.
