# Grammaire visuelle du check

Le lecteur parcourt le visuel de haut en bas en quinze à trente secondes : bandeau, pastille, phrase de verdict, « à toi », puis le reste. S'il s'arrête après la phrase de verdict, il sait déjà s'il doit agir.

Le visuel montre des faits : qui, quoi, quand, combien, prouvé où. Le jugement, la recommandation, les liens et la liste de ce qui a été vérifié vont dans la réponse écrite.

## Les blocs

Chaque bloc existe dans `assets/check-template.html` sous le nom donné ici. Bandeau et verdict sont toujours présents. Les autres se méritent : un bloc reste s'il répond à une question que le lecteur se pose à ce check.

| Bloc | Question du lecteur | Le garder quand | Dose |
|---|---|---|---|
| bandeau | De quoi parle-t-on, sur quelle période ? | Toujours | Projet et cible à gauche, fenêtre à droite |
| verdict | Dois-je intervenir ? Où en est-on ? | Toujours | Pastille d'un à quatre mots, phrase de 90 signes au plus, une ligne de portée |
| à toi | Qu'attend-on de moi ? | Une décision, un accord ou un geste attend l'humain | Trois demandes au plus, la plus bloquante d'abord : quoi, ce que cela bloque et depuis quand, réponse conseillée |
| qui fait quoi | Qui travaille sur quoi en ce moment ? | Deux acteurs ou plus, ou la demande porte sur des sous-agents | Sept lignes au plus : rôle, modèle, activité en huit mots, dernier signe de vie. Enfants en retrait sous leur parent. Une ligne pour chaque acteur actif, en attente, ou dont la livraison conditionne la suite ; les contributions terminées vont dans la chronologie |
| chiffres | Combien ? | Deux à quatre mesures résument la période | Un nombre et ce qu'il compte par tuile |
| avancement | Où en est-on du plan ? | Un plan dénombrable existe (lots, vagues, étapes) | Trois à douze segments et une légende chiffrée |
| depuis le dernier check | Qu'est-ce qui a changé ? | Toujours, sauf s'il n'y a rien de neuf | Trois à cinq faits datés, du plus ancien au plus récent |
| focus | Quel est le fait marquant ? | Une mesure a bougé, ou un comportement nouveau mérite d'être compris | Une seule carte |
| preuve | Qu'est-ce qui est vraiment prouvé ? | Plusieurs sujets éprouvés à des niveaux différents, quand le dire dans chaque phrase ne suffit plus | Cinq lignes et quatre colonnes au plus, du moins réel au plus réel |
| suite | Et maintenant ? | Toujours, sauf travail terminé sans suite | Un à trois jalons : quand ou à quelle condition, puis ce qui se passe |

## Compositions

- **Check courant, plusieurs acteurs** : bandeau, verdict, à toi s'il y a lieu, qui fait quoi, depuis le dernier check, suite.
- **Un seul acteur** : bandeau, verdict, à toi s'il y a lieu, depuis le dernier check, chiffres ou focus, suite.
- **Programme ou plusieurs fils** : bandeau, verdict, à toi s'il y a lieu, qui fait quoi avec une ligne par fil, depuis le dernier check, suite. L'avancement remplace la chronologie quand la demande porte sur l'état du plan plutôt que sur ce qui a changé.
- **Bilan de fin** : bandeau, verdict, chiffres, preuve, à toi s'il y a lieu, suite.
- **Rien de neuf** : bandeau, verdict, qui fait quoi, suite.

## Dosage

- Bandeau, verdict, puis deux à quatre blocs. Un cinquième bloc ne se justifie que pour un bilan de fin.
- À 728 pixels de large, vise 400 à 700 pixels de haut. Au-delà, retire le bloc qui apprend le moins. Un bilan de fin peut aller jusqu'à 900. Sur téléphone la hauteur n'a pas de cible : le verdict tient dans le premier écran et rien ne défile de côté.
- Une idée par ligne, deux lignes de texte au plus par entrée à 728 pixels. Si une entrée déborde, coupe la phrase et garde le fait.
- Un fait n'apparaît qu'une fois dans le visuel. Un bloc qui reprend le verdict y ajoute une preuve, une heure ou une conséquence. La réponse écrite rappelle le verdict et l'action attendue, rien d'autre du visuel.
- Si un bloc de liste (qui fait quoi, chronologie, chiffres, suite) n'aurait qu'une entrée, fonds-la dans le verdict ou dans un bloc voisin.

## Écriture

- **Phrase de verdict.** Sujet, verbe, résultat, et la réserve principale s'il y en a une. « La recherche est livrée. Le paiement attend ton choix de prestataire. » dit où l'on en est. « Le pilote a bien avancé sur plusieurs sujets » ne dit rien.
- **Nombres.** Ce qui est compté et où : « 212 tests réussis sur 212, sur le PC ». Un nombre seul ne prouve rien.
- **Vocabulaire.** Les mots de l'humain et du produit, le même mot pour la même chose d'un check à l'autre. Un terme nouveau s'explique à sa première apparition.
- **Heures.** Heure locale de l'humain. « depuis 13 h 10 » pour un état qui dure, « actif à 14 h 37 » pour le dernier signe de vie, « fini à 11 h 52 » pour un acteur terminé. Quand la fenêtre couvre plusieurs jours, la date précède l'heure au premier fait de chaque jour.
- **Niveau de certitude.** Un fait non recoupé porte « selon l'agent ». Ce qu'on ignore s'écrit « inconnu » au lieu de disparaître. Ce qui est prévu porte « prévu » ou une heure, jamais la forme d'un fait accompli.
- **Portée.** Une réussite dit où elle a été obtenue : données fictives, tests automatiques, essai réel, branche principale.

## États

| Classe | Symbole | Sens |
|---|---|---|
| `ok` | ✓ | Fait et prouvé |
| `run` | ● ou → | En cours, ou remis à l'étape suivante |
| `warn` | ! | Attend l'humain, ou réserve à connaître |
| `bad` | ✕ | Bloqué ou en échec |
| `idle` | ○ | Au repos, pas commencé |

La couleur ne porte jamais seule l'état : un symbole ou un mot l'accompagne. Toutes les couleurs viennent des variables de thème, pour que le visuel reste lisible en clair comme en sombre. Pas d'émoji comme marqueur d'état, leur rendu varie d'un appareil à l'autre.

## Choisir la forme du focus

- **Avant et après** : deux barres sur la même échelle, largeur proportionnelle à la valeur, unité écrite. C'est l'exemple du gabarit.
- **Part d'un tout** : une barre du bloc avancement, ou une tuile « 16 / 16 ».
- **Comportement d'une fonction** : un schéma de deux ou trois boîtes reliées par une flèche, avec un exemple concret dans les mots du produit, par exemple deux tickets en entrée et le ticket fusionné en sortie.
- Un nombre isolé va dans une tuile, pas dans un graphique. Pas de camembert, pas d'icône décorative, pas d'illustration qui ne porte aucun fait.

## Rendu dans T3 Code

1. Reprends la feuille de style du gabarit sans la modifier, et seulement le HTML des blocs retenus. Les commentaires du gabarit ne se recopient pas.
2. Laisse `html` et `body` sans fond, sans cadre extérieur, sans titre de page et sans marge latérale : le visuel se pose sur le fond du fil. Seule une carte, comme le focus, a son propre fond.
3. Appelle `html_preview` à 728 pixels, puis à 390. Regarde les deux captures : aucun texte coupé ou superposé, aucun défilement horizontal, hauteur dans la cible à 728. Corrige et prévisualise de nouveau si besoin.
4. Appelle `html_render` avec la hauteur mesurée à 728 pixels et un titre de la forme `Check · cible · fin de fenêtre`, par exemple `Check · Pilote du portail clients · 17 déc. 14 h 40`. Ce titre sert au check suivant pour retrouver la fenêtre.
5. Ces deux outils n'acceptent un chemin de fichier que dans un fil en accès complet. Ailleurs, passe le HTML dans le paramètre `html`.
6. Une fois le visuel affiché, ne le décris pas dans la réponse.

## Repli sans outil de rendu

Garde le même ordre en Markdown : une ligne d'état en gras avec la fenêtre, la phrase de verdict, les demandes à l'humain, un tableau « qui fait quoi » (acteur, activité, dernier signe de vie), une liste datée des changements, la suite. Pas de diagramme pour faire joli : un schéma Mermaid seulement s'il remplace un focus sur un comportement.
