# Glossaire et fiches de décision

Lu par `rc-start-project` quand un terme ou une décision du projet se fixe pendant l'entretien. Vérifie l'autorisation d'écrire dans le dépôt produit pour chaque type de document. Dès qu'un point est réglé, complète le fichier autorisé sans écraser l'existant. Sinon, conserve le contenu pour le mandat. Ne crée aucun fichier vide.

## Glossaire

`GLOSSARY.md` à la racine du dépôt produit. Si un `GLOSSARY-MAP.md` existe, le dépôt a plusieurs contextes : la carte dit où vit le glossaire de chacun ; dans le doute sur le contexte, demande.

```md
# {Nom du contexte}

{Une ou deux phrases : ce qu'est ce contexte et pourquoi il existe.}

## Langage

**Commande** :
{Une ou deux phrases : ce que le terme est.}
_À éviter_ : achat, transaction

**Facture** :
Demande de paiement d'une **Commande**, envoyée à son **Client** après livraison.
_À éviter_ : note, demande de paiement
```

- Tranche : quand plusieurs mots désignent la même chose, retiens-en un et range les autres sous `_À éviter_`.
- Une ou deux phrases par terme, qui disent ce qu'il est et non ce qu'il fait.
- Mets en gras les autres termes du glossaire cités dans une définition, et laisse la phrase dire leur relation.
- Seulement les termes propres au projet : une notion générale de programmation n'y entre pas, même très utilisée.
- Aucun détail d'implémentation : ce n'est ni une spécification, ni un brouillon, ni un registre de décisions.
- Regroupe sous des intertitres quand des familles apparaissent.

Quand le commanditaire emploie un terme contre le glossaire existant, ou un mot flou qui couvre deux notions, dis-le aussitôt et pose la question dans le tour en cours ; seules les décisions qui en dépendent attendent sa réponse.

## Fiches de décision

`docs/adr/` dans le dépôt produit, une fiche par fichier, numérotées à la suite du plus grand numéro présent : `0001-titre-court.md`, `0002-titre-court.md`.

```md
# {Titre court de la décision}

{Une à trois phrases : le contexte, ce qui est décidé, pourquoi.}
```

Une fiche peut tenir en un paragraphe. Ajoute « Options écartées » ou « Conséquences » seulement quand elles apprennent quelque chose.

Ne propose une fiche que si les trois conditions sont réunies :

1. **difficile à défaire** : changer d'avis plus tard coûte cher ;
2. **surprenante sans contexte** : un lecteur se demandera pourquoi ;
3. **issue d'un vrai arbitrage** : une autre voie existait et a été écartée pour une raison précise.

Y entrent typiquement la forme de l'architecture, un choix technique qui enferme, une frontière de périmètre, un écart voulu par rapport à la voie évidente, une contrainte invisible dans le code. Quand une décision change, écris une nouvelle fiche qui cite l'ancienne voie parmi les options écartées et le numéro de la fiche qu'elle remplace. Ne supprime aucune fiche pendant l'entretien : signale au commanditaire celle qui est remplacée, il décide de son sort.

Une décision sur la conduite du programme (modèles, autonomie, limites) n'est pas une fiche : elle va dans le mandat.
