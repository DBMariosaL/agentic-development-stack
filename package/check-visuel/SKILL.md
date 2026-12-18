---
name: check-visuel
description: Produire un check visuel, c'est-à-dire un point d'avancement lisible en quelques secondes sur ce que font un fil, un pilote, une vague ou des sous-agents dans T3 Code. Utiliser quand l'humain demande un « check visuel », un point ou un suivi visuel, où en est un fil ou ce que font ses sous-agents, avec ou sans « depuis le dernier check ». Lecture seule, sans lancement, message, arrêt ni dépense.
---

# Check visuel

L'humain a lancé des agents et revient voir où ils en sont. Il n'a lu ni les fils ni les journaux, et il lit souvent sur son téléphone. Rends-lui un visuel qui se lit en moins de trente secondes, puis une réponse courte. Après lecture il sait s'il doit intervenir, ce qui a changé depuis son dernier passage, qui fait quoi en ce moment, ce qui est réellement prouvé et ce qui vient ensuite.

## Ce que la demande autorise

Un check est une lecture. Tu peux lire les fils, leurs sous-agents, les registres, les journaux, les rapports de tests, l'état local de Git et l'état d'une PR.

La demande n'autorise rien d'autre. En particulier :

- aucun message vers un fil observé (un message le réveille) et aucune réponse à une demande qu'il a en attente ;
- aucun arrêt, aucune relance, aucun nouvel acteur ;
- aucune commande qui écrit ou qui occupe une ressource partagée : suite de tests, build, appareil, service payant, `git fetch` ou toute écriture dans un dépôt où un agent travaille ;
- aucune installation, publication, dépense, clôture ou rangement de fil.

Quand le check montre qu'une action serait utile, recommande-la sans la faire. Si tu es toi-même responsable du travail observé, ton mandat reste ce qu'il était avant la demande : le check ne le suspend pas et ne l'élargit pas.

## 1. Cadrer

**Cible.** C'est ce que l'humain nomme : un fil (lien, titre, « le pilote »), les sous-agents d'un fil, une vague, ou « le développement », c'est-à-dire le fil qui pilote, ses enfants et les fils qu'il coordonne. Sans cible nommée, reprends celle du check précédent dans ce fil, sinon ton propre travail et tes sous-agents. Si plusieurs cibles restent plausibles, prends la plus récemment active et dis-le en une phrase. Ne pose une question que si le choix change tout le check.

**Fenêtre.** « Depuis le dernier check » commence à la fin de fenêtre du check précédent de ce fil, lisible dans le bandeau et le titre de son visuel. Si ton contexte ne le contient plus, relis les messages de ton propre fil. Pour un premier check, pars du début du travail de la cible, ou des dernières vingt-quatre heures si elle est plus ancienne. La fenêtre se termine à ta dernière lecture (section 2). T3 horodate en UTC : convertis vers l'heure locale de l'humain.

## 2. Constater

Lis du plus fiable au moins fiable et arrête-toi dès que tu peux répondre aux cinq questions du premier paragraphe.

1. **État vivant des fils** : statut, tour actif, demandes en attente, heure du dernier élément, modèle exécuté, branche, PR liée. Fais de même pour les acteurs de la cible : ses enfants directs et les fils qu'elle coordonne, en te limitant à ceux qui sont actifs ou qui ont contribué dans la fenêtre. N'inventorie pas tout le projet.
2. **Preuves hors conversation** : registre du programme s'il existe (pour RC, `program.json` et `wave.json`, lisibles sans effet avec `rc_state.py resume` et `rc_state.py ready`, ou directement si leur sortie est trop longue), journaux et rapports cités par les agents, écart entre la branche de travail et la branche principale, état de la PR et de ses contrôles. Git se lit avec `--no-optional-locks` pour ne poser aucun verrou.
3. **Messages de la cible** sur la fenêtre, du plus récent au plus ancien.
4. **Détail d'activité** (appels d'outils et leurs sorties), seulement pour établir un fait précis.

Le message d'un agent est une affirmation. Classe chaque fait que tu gardes : **vérifié** (tu as lu la preuve), **rapporté** (l'agent le dit, tu ne l'as pas recoupé) ou **inconnu**. Tu ne rejoues rien pour vérifier : une preuve illisible laisse le fait « rapporté ».

« Ça marche » a plusieurs niveaux : sur des données simulées, en tests automatiques, en essai réel (appareil, service réel, utilisateur), sur la branche principale, en production. Une réussite à un niveau ne vaut pas pour le suivant. Note où chaque résultat a été obtenu et sur quelle version : deux preuves obtenues sur deux versions différentes ne s'additionnent pas. Le lecteur doit lire « avant la correction » ou « sur la version du téléphone », l'identifiant technique reste dans tes notes.

Juste avant de figer le visuel, relis une dernière fois, brièvement, l'état de la cible et de ses acteurs : un check dure quelques minutes et la situation bouge pendant ce temps. L'heure de cette lecture ferme la fenêtre.

Dans T3 Code :

- `t3_thread_search` cherche dans le projet courant. Pour un autre projet, passe son `projectId`, que donne `t3_project_list`.
- `t3_thread_read` : commence par la vue `messages` avec des éléments tronqués (une quarantaine, environ 1 500 caractères chacun), puis relis en entier les seuls éléments utiles. Tant que le plus ancien message reçu est postérieur au début de la fenêtre, redemande la page précédente avec `beforePosition`, même si `hasMore` vaut faux. Arrête quand la borne est franchie, que la position ne recule plus ou que la page est vide.
- La vue `activity` contient des sorties très longues, captures d'écran encodées comprises : vise une position précise et lis un à cinq éléments.
- Sous-agents : `t3_thread_list` avec `includeSubagents`, rattachés par `parentThreadId`. Les délégations et leurs retours figurent aussi dans les messages et l'activité du parent, souvent suffisants.
- Une demande en attente se lit avec `t3_pending_request` (`list`, `read`). Tu n'y réponds pas.
- T3 marque comme remis le résultat final d'un enfant délégué quand on le lit. Si tu n'es pas son parent, ne le lis pas : constate son état par ses métadonnées et par le fil parent, et laisse « rapporté » ou « inconnu » ce que tu ne peux pas établir autrement.

## 3. Juger

Choisis un seul verdict, le premier qui s'applique.

| Ce que tu constates | État | Pastille |
|---|---|---|
| Une décision, un accord ou un geste de l'humain est attendu maintenant par la cible, même si le reste avance | `warn` | Attend ta décision |
| Un échec, une interruption ou un quota épuisé empêche encore l'étape suivante | `bad` | Bloqué |
| Rien ne tourne, il reste du travail annoncé et aucun réveil n'est prévu (enfant en cours, tâche planifiée, commande de fond) | `warn` | À l'arrêt, travail restant |
| Un tour est actif ou un réveil est prévu, et la fenêtre montre du progrès | `run` | Avance |
| L'objectif est atteint et prouvé au niveau demandé | `ok` | Terminé |
| Rien ne tourne et rien n'est dû | `idle` | Au repos |

Précisions :

- Une décision ancienne inscrite au registre ne suffit pas pour « Attend ta décision » : il faut une demande que la cible attend aujourd'hui. Un fil qui attend un enfant n'attend pas l'humain.
- Un échec dont la reprise est déjà engagée n'est pas un blocage : il figure dans la chronologie avec sa conséquence.
- Un fil « en cours » dont le dernier élément est plus ancien que la durée annoncée de son étape, ou que trente minutes sans durée annoncée, est « silencieux depuis telle heure » : à surveiller. « Bloqué » demande un obstacle constaté, pas seulement un silence.

Relève aussi, seulement si tu les constates : un travail sorti du mandat, deux acteurs sur le même fichier ou la même ressource, un travail devenu inutile parce qu'une décision ou un autre fil l'a remplacé, un budget ou un quota bientôt atteint.

Forme ensuite ton avis : le fait le plus important de la fenêtre, ce qui t'inquiète et ce que tu ferais à la place de l'humain.

## 4. Composer le visuel

Le visuel porte les faits, la réponse porte ton jugement. Suis la [grammaire visuelle](references/grammaire-visuelle.md) et pars du gabarit `assets/check-template.html`, qui contient la feuille de style éprouvée et un exemple de chaque bloc. L'essentiel :

- La pastille et la phrase de verdict répondent seules à « dois-je intervenir ? ». La phrase énonce un résultat, pas une activité.
- Bandeau, verdict, puis deux à quatre blocs choisis selon ce qui a changé. Chaque bloc répond à une question, aucun fait n'apparaît deux fois.
- Chaque nombre dit ce qu'il compte et où il a été obtenu.
- Les mots sont ceux de l'humain. Pas d'empreinte de commit, d'identifiant de vague ou de tâche, de numéro de révision ni de chemin de fichier.
- Prévisualise en largeur bureau puis téléphone, corrige, puis affiche.

## 5. Répondre

Sous le visuel, écris une réponse courte, d'une centaine de mots pour un check courant. Elle rappelle le verdict puis n'ajoute que ce que le visuel ne dit pas :

1. Une première ligne en gras : le verdict, le lien vers le ou les fils observés, et si l'humain doit agir.
2. Ce qu'il doit décider ou faire, ta recommandation en premier. Omets ce point si rien ne l'attend.
3. Ton appréciation en deux ou trois phrases : ce qui compte, ce qui t'inquiète, ce que tu recommandes.
4. Ce que tu as lu pour l'affirmer, en séparant vérifié, rapporté et inconnu, puis la confirmation que tu n'as rien lancé, interrompu ni envoyé.

Passe une fois le texte du visuel et la réponse par le filtre de rédaction que les consignes en vigueur prévoient pour un lecteur humain, `unslop` dans cette stack, s'il est disponible.

## Cas particuliers

- **Rien de neuf.** Dis-le dans la phrase de verdict et réduis le visuel au bandeau, au verdict, à « qui fait quoi » et à la suite. Ne remplis pas.
- **Premier check, ou précédent vieux de plus d'un jour.** Ajoute sous le verdict une ligne qui rappelle à quoi sert ce travail.
- **Plusieurs fils ou un programme entier.** Une ligne par fil dans « qui fait quoi », le verdict du plus urgent, et du détail seulement pour les fils qui demandent l'attention.
- **Travail terminé.** Fais le bilan : ce qui est livré, à quel niveau c'est prouvé, ce qui reste à décider. Les gestes de clôture se recommandent.
- **Source illisible.** Nomme le fil, le registre ou le journal manquant, continue avec le reste et laisse « inconnu » ce qui en dépendait.
- **Outils de rendu absents.** Suis la section de repli de la grammaire et dis que le visuel n'a pas pu être affiché.

## Terminé quand

- la pastille et la phrase de verdict suffisent à savoir s'il faut agir ;
- chaque nombre affiché dit ce qu'il compte, et aucun fait n'est présenté comme vérifié sans preuve lue ;
- la prévisualisation est nette aux deux largeurs et la hauteur respecte la grammaire ;
- la réponse sépare vérifié, rapporté et inconnu ;
- les fils observés, leurs acteurs et leurs espaces de travail sont restés tels quels : rien n'a été lancé, envoyé ni interrompu, et le visuel est ta seule production.
