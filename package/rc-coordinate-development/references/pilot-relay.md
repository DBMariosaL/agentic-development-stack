# Relais de pilote

À lire pour remettre ou reprendre le pilotage, ou rattraper hors vague une revue globale due.

## Remettre

Entre vagues, inscris dans `last_milestone` la date (`at`), le chemin du brief figé (`ref`) et l'un des libellés exacts suivants (`summary`). Remplace ID par une corrélation unique (lettres ASCII, chiffres ou `._:/-`). Seul `delegate_task` avec cet ID en `clientRequestId` passe le garde. Vérifie mandat et destinataire, appelle une seule fois. Le garde ne contrôle ni cible ni réemploi. En cas de doute, rapproche fils, tâches et reçus avant tout lancement.

- `revue globale en cours, corrélation ID` uniquement pour rattraper une revue due après clôture. Fige dans le brief la base, le candidat exact, ses preuves, le scénario et le réviseur indépendant. Dès le reçu, remplace le libellé par la référence de tâche et l'ID. Consigne le verdict et sa source dans l'index avant promotion ou relais. Sans moyen de déléguer, demande une revue indépendante au commanditaire. La promotion attend.
- `relais en cours, corrélation ID` pour transférer l'index à un seul successeur nommé dans le brief. Privilégie le fil de premier niveau autorisé, hors garde. Le successeur vérifie le transfert et reprend par `claim --takeover --evidence` à la révision remise. La prise désarme le jalon dans la même écriture en conservant sa trace. Le nouveau titulaire rapproche et consigne le reçu, même si le lanceur n'a pas pu l'inscrire. Un relais ne vaut jamais verdict de revue.

Transmets mandat vérifié, droits sourcés et révoqués, profil, index, commande de reprise, obligations, constats, tours, pièges, durées, acteurs, compteurs de revue globale et de jardinage. Le brief ne recopie ni l'ordre des écritures ni la syntaxe de `rc_state.py` : il renvoie au [déroulé](wave-course.md) installé, car une copie survit aux versions et ramène d'anciens gestes. Si autorisé, ouvre un fil neuf du projet produit (modèle pilote, [T3](host-t3.md#acteurs)). Sinon, faute de délégation permise, remets le brief au commanditaire.

## Reprendre

`rc_state.py resume` sur l'index, rapproche d'abord toute opération incertaine (`reconcile`), vérifie le transfert, prends l'index par `claim --takeover --evidence`, puis traite les autres `actions`. Lis ensuite le [déroulé](wave-course.md) à la première vague. Si le brief ou une note ancienne prescrit une séquence d'écritures différente, le déroulé installé prime. Le [moteur](engine.md#reprise-à-froid) ne se lit que si `resume` signale une opération incertaine, un acteur inconnu ou une action que son texte n'explique pas.
