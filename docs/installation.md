# Installer ou mettre à jour les onze skills

La création de ce dépôt n'installe rien dans les profils actifs. Une installation demande un mandat couvrant les profils visés et une frontière de vague stable : un acteur en cours peut encore lire les anciennes instructions.

## Première installation

Les onze dossiers sous `package/` sont les dossiers de skills complets. Selon le profil utilisé, les racines habituelles sous Windows sont :

- Codex : `%USERPROFILE%\.codex\skills` ;
- Claude Code : `%USERPROFILE%\.claude\skills` ;
- Antigravity dans T3 : `%USERPROFILE%\.gemini\config\skills` (utiliser le dossier réel).

Vérifier les chemins réellement utilisés par le client. Copier uniquement les onze dossiers, après contrôle de leurs empreintes et de l'absence de dossiers existants de même nom. Contrôle des empreintes : `python -B tools/rc_update.py manifest --package package --out <fichier neuf>` doit produire un fichier identique à `manifest.json` ; après la copie, un `preflight` sur le dossier de skills installé, avec `manifest.json` comme manifeste précédent et comme nouveau manifeste, doit classer les onze skills `already-new` (les autres dossiers du profil ne sont pas lus). Les cinq dépendances (`gpt-prompt-optimizer`, `claude-opus-prompt-optimizer`, `claude-fable-prompt-optimizer`, `unslop`, `gemini-neon-prompt-optimizer`) sont souvent déjà présentes dans un profil personnel : si une version existe déjà, suivre la procédure de mise à jour ci-dessous, qui ne remplace jamais une copie personnalisée.

La prise en compte des skills par une nouvelle conversation doit ensuite être constatée dans le client concerné. Unslop reste en invocation explicite (`allow_implicit_invocation: false`).

## Mise à jour d'une installation existante

`tools/rc_update.py` fournit `manifest`, `preflight`, `apply`, `verify`, `resume` et `rollback`. Lancer `python -B tools/rc_update.py <commande> --help` pour les paramètres d'une commande. L'outil n'installe aucune dépendance Python.

Exemple de préflight sous PowerShell, avec une racine de profil explicitement choisie :

```powershell
python -B tools/rc_update.py preflight --previous-manifest "chemin/ancien-manifeste.json" --new-package package --new-manifest manifest.json --target "chemin/profil/skills" --plan-out "chemin/etat-neuf/plan.json"
```

Le dossier du plan (`chemin/etat-neuf`) doit exister : le préflight le refuse sinon.

Le manifeste précédent doit être celui de la version réellement installée : `tests/fixtures/v7/manifest.json` pour la v7 acceptée, `tests/fixtures/v8/manifest.json` pour la v8 acceptée, `tests/fixtures/v9/manifest.json` pour la v9 acceptée, `tests/fixtures/v9.1/manifest.json` pour la v9.1 acceptée, `tests/fixtures/v9.1.1/manifest.json` pour la v9.1.1 acceptée, `tests/fixtures/v9.1.2/manifest.json` pour la v9.1.2 (première version publique), `tests/fixtures/previous/release-manifest.json` pour la version du 31 octobre 2026. Ces fichiers identifient des versions ; ils ne détectent pas l'installation courante. Depuis la v10, les fixtures v7 à v9.1.1 et celle du 31 octobre portent « RC » à la place du nom du projet d'origine : leurs manifestes ne décrivent plus une installation issue de la lignée privée, qui se met à jour avec son manifeste d'origine, hors de ce dépôt.

### Distributions et transitions

L'outil connaît sept distributions, définies dans son code ; un manifeste ne peut ni en ajouter ni changer les rôles :

| Distribution | Skills | Manifeste |
|---|---|---|
| `rc-core` | trois skills RC | format absent ou `rc-update-manifest/1` (31 octobre, v7) |
| `rc-core-with-dependencies` | trois skills RC et trois dépendances | `rc-update-manifest/2` (v8 à v9.1.2) |
| `rc-core-with-dependencies-2` | trois skills RC et quatre dépendances, dont `claude-fable-prompt-optimizer` | `rc-update-manifest/2` (v10) |
| `rc-core-with-dependencies-3` | quatre skills RC, dont `rc-start-project`, et quatre dépendances | `rc-update-manifest/2` (2 décembre 2026) |
| `rc-core-with-dependencies-4` | quatre skills RC et cinq dépendances, dont `gemini-neon-prompt-optimizer` | `rc-update-manifest/2` (16 décembre 2026) |
| `rc-core-with-dependencies-5` | cinq skills RC, dont `rc-council`, et cinq dépendances | `rc-update-manifest/2` (18 décembre 2026) |
| `rc-core-with-dependencies-6` | six skills RC, dont `check-visuel`, et cinq dépendances | `rc-update-manifest/2` (18 décembre 2026) |

Transitions acceptées : `rc-core` vers `rc-core`, `rc-core` vers `rc-core-with-dependencies`, `rc-core-with-dependencies` vers elle-même, et vers `rc-core-with-dependencies-2` depuis `rc-core`, `rc-core-with-dependencies` et elle-même, et vers `rc-core-with-dependencies-3` depuis les trois précédentes et elle-même. Un retour de v8 à v7 passe par `rollback` du plan appliqué ; l'outil ne retire jamais un skill par simple changement de distribution.

La distribution `rc-core-with-dependencies-4` ajoute `gemini-neon-prompt-optimizer` aux huit skills précédents. Elle accepte les cinq premières origines, y compris elle-même. La distribution `rc-core-with-dependencies-5` ajoute `rc-council` aux neuf skills précédents et accepte les six origines, y compris elle-même ; aucun retour de -5 vers -4 par changement de distribution. La distribution `rc-core-with-dependencies-6` ajoute `check-visuel` aux dix skills précédents et accepte les sept origines, y compris elle-même ; aucun retour de -6 vers -5 ou -4 par changement de distribution. Conserver le manifeste installé avant la mise à jour.

### Décisions par skill

- Skills RC : règles inchangées depuis la v7. Copie de la version précédente : mise à jour ; déjà à jour : rien ; fichier personnalisé : conflit ; fichiers manquants ou versions mélangées : profil refusé.
- Skill RC absent du manifeste précédent (`rc-start-project`, `rc-council` ou `check-visuel` depuis une version antérieure) : traité selon les règles des dépendances ci-dessous : installé s'il est absent ou si son dossier est vide, laissé tel quel s'il est déjà identique au paquet, en conflit sans écriture pour toute autre copie.
- Dépendances : absente ou dossier vide : installation (`install`) ; identique : aucune écriture (`already-new`) ; copie exacte de la version précédente du manifeste : mise à jour ; personnalisée, partielle ou dossier existant sans fichier géré : conflit, sans écriture.
- Une ancienne copie de `claude-fable-prompt-optimizer` peut déjà exister dans un profil : la mise à jour depuis une version à trois dépendances la classe en conflit sans l'écraser ; pour installer la version du paquet, son propriétaire écarte lui-même ce dossier hors de la racine de skills avant le préflight. Sans cet accord, la copie reste en place et la migration reste partielle.
- Fichiers inconnus dans un dossier de skill : conservés (`preserve-unknown`) ; un fichier inconnu à la place d'un chemin géré (même chemin à la casse près, ou dossier d'un fichier géré) fait refuser le profil. Dossiers hors de la distribution : ni lus ni modifiés.

Un conflit bloque le plan. `apply --allow-blocked` met à jour les seuls skills non bloqués : les sorties d'`apply` et de `verify` listent alors les skills non migrés (`not_migrated`), et `migration_complete` reste faux tant qu'il en reste, même quand `ok` est vrai. Relire le plan, ses conflits, les fichiers inconnus et les actions prévues avant application. L'outil sauvegarde les octets remplacés dans le dossier d'état et refuse les états inattendus ou un plan périmé.

```powershell
python -B tools/rc_update.py apply --plan "chemin/etat-neuf/plan.json" --state-dir "chemin/etat-neuf"
python -B tools/rc_update.py verify --plan "chemin/etat-neuf/plan.json"
```

Une issue partielle se traite avec `resume` sur le même plan et le même dossier d'état. Après un arrêt brutal, le verrou `lock` du dossier d'état fait refuser `resume` et `rollback` : une fois constaté qu'aucune mise à jour ne tourne sur ce dossier d'état, les relancer avec `--break-lock`. Si l'arrêt a précédé le journal, rien n'a été publié : `--break-lock` retire le verrou et le dit, et la mise à jour se reprend par un nouvel `apply` dans un autre dossier d'état. `rollback` restaure l'état précédent si les contrôles le permettent : il retire les fichiers que le plan a lui-même publiés, reconnus à l'identité de fichier consignée au journal, et les dossiers qu'il a créés et consignés, s'ils sont vides ; il recrée les dossiers parents disparus des fichiers qu'il restaure. Un fichier sans cette preuve, même identique au paquet, ou une édition postérieure, fait refuser le retour arrière sans rien supprimer. Une destination à plusieurs liens physiques fait refuser `apply`, `resume` et `rollback` avant toute écriture. Conserver plan, sauvegardes, journaux et rapports ; reconstater l'état après une erreur avant de relancer.

### Formats et compatibilité

- `rc-update-manifest/1` (ou sans champ `format`) reste lu tel quel : trois skills RC ; son empreinte `digest`, quand elle est présente, est vérifiée.
- `rc-update-manifest/2` ajoute `distribution`, la liste ordonnée `skills` avec leur rôle (`rc` ou `dependency`) et une empreinte `digest` calculée sur ces trois champs ; un écart avec le registre de l'outil ou une empreinte incohérente est refusé.
- Les plans sont écrits au format `rc-update-plan/2` (ajout de `roles` et `distributions`). Un plan `rc-update-plan/1` écrit par l'outil v7 reste lisible par `apply`, `resume`, `rollback` et `verify`.

Limite connue : si un arrêt brutal survient entre la création d'un dossier de dépendance et sa consignation au journal, le retour arrière laisse ce dossier vide en place. Un dossier vide est ensuite traité comme une dépendance absente.

## Raccord à un projet

L'installation des skills et la modification des instructions du projet sont deux opérations distinctes. À une frontière stable, rapprocher l'état réel du programme et désigner son titulaire avant toute reprise. Le mode habituel conserve le même pilote pour coordonner et superviser ; l'annexe `separate-relay.md` traite le cas où une mission impose un autre superviseur.

Préserver les règles du projet et les autorisations déjà accordées. La présence des skills ne constitue pas une autorisation de développement, de publication, de dépense ou d'accès à des données réelles.
