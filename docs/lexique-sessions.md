# Lexique des sessions

Comment nommer une session Claude et choisir son domaine. Décision de
l'éditeur du 01/12/2026 : on garde les neuf domaines ci-dessous (voir
`docs/journal/2026-12.md` et `docs/propositions/2026-12-01-organisation-sessions.md`).

## Le principe

Une session traite **une seule tâche**, si possible un point de
`docs/feuille-de-route.md`. Elle travaille sur sa propre branche
`projet/<sujet>`, partie du dernier `main`. Quand la branche est fusionnée, la
session est terminée : l'éditeur l'archive, sans la supprimer.

Une question qui sort du sujet n'est pas traitée dans la session. Elle est
ajoutée à la feuille de route (statut À DÉCIDER), ou gardée pour une autre
session.

## Le titre d'une session

```
[domaine] <numéro de la feuille de route, s'il y en a un> <tâche en quelques mots>
```

Exemples : `[évol] 4.5 Refonte des fiches`, `[récurrent] Intitulés du
07/12/2026`.

La branche reprend le sujet en minuscules, avec des tirets :
`projet/refonte-fiches`, `projet/libelles-2026-12-07`.

## Les neuf domaines

| Domaine | Ce qu'il couvre | Exemple de titre | Branche | Fichiers le plus souvent concernés |
|---|---|---|---|---|
| `[principale]` | La seule session qui pousse sur `main` : relire, tester, fusionner les branches, donner les commandes serveur, petites corrections. Elle ne mène pas de tâche de fond. | `[principale] Intégration` | — (`main`) | Tous |
| `[BdD]` | Base de données : tables, colonnes, chargement des données de l'Assemblée, base des abonnés, conservation et effacement des données. | `[BdD] Audit RGPD : réattribution d'identifiant` | `projet/rgpd-identifiant` | `collecte/base.py`, `collecte/chargeurs.py`, `lettre/stockage.py`, `lettre/abonnes.py`, `docs/mcd.md` |
| `[archi]` | Architecture : comment le code est découpé, où ranger une nouvelle fonction, choix techniques, avant d'écrire le code. | `[archi] 4.4 Recherche par mot-clé : structure` | `projet/recherche-mot-cle` | `docs/etat-du-projet.md` (« Organisation du code »), `collecte/__main__.py`, `lettre/application.py` |
| `[contrôles]` | Contrôles et sécurité : vérifications quotidiennes, alertes, tests, protection du formulaire et du service `/api`, serveur. | `[contrôles] 2.2 Limitation des requêtes dans Caddy` | `projet/limitation-caddy` | `collecte/controles.py`, `deploiement/`, `tests/` |
| `[récurrent]` | Traitements qui reviennent à date fixe : intitulés du point du lundi, vérification d'un envoi de lettre, tâches planifiées. | `[récurrent] Intitulés du 07/12/2026` | `projet/libelles-2026-12-07` | `collecte/libelles_textes.csv`, `collecte/libelles.py`, `lettre/envoi.py` |
| `[évol]` | Maintenance évolutive (et corrective) : nouvelle fonctionnalité ou modification du site, de la lettre ou de la collecte, correction d'un défaut. | `[évol] 4.5 Refonte des fiches` | `projet/refonte-fiches` | `collecte/fiche.py`, `collecte/site.py`, `lettre/contenu.py`, `lettre/visuel.py` |
| `[contenu]` | Textes éditoriaux : pages du site, phrases de la lettre, e-mails aux députés, page Méthodologie. | `[contenu] 6.1 E-mail pilote aux députés` | `projet/pilote-deputes` | `collecte/site.py`, `lettre/contenu.py`, `docs/propositions/` |
| `[revue]` | Avis d'une autre IA (ChatGPT ou autre) examiné point par point (circuit « Avis d'autres IA » dans `docs/etat-du-projet.md`). | `[revue] Avis ChatGPT sur la lettre` | `projet/lettre-avis-chatgpt` | `docs/propositions/AAAA-MM-JJ-<sujet>-chatgpt.md` |
| `[orga]` | Façon de travailler : règles, circuit entre les sessions, `CLAUDE.md`, ce lexique. | `[orga] Organisation des sessions` | `projet/organisation-sessions` | `CLAUDE.md`, `docs/etat-du-projet.md`, `docs/lexique-sessions.md` |

Les fichiers cités sont indicatifs. Ils ont été relevés sur `main` le
01/12/2026 et peuvent changer avec le code.

## Cas limites

- **Une tâche touche plusieurs domaines** : on prend le domaine de ce qui
  motive la tâche. Exemple : une nouvelle table créée pour afficher un nouveau
  bloc sur les fiches relève de `[évol]`. Une modification de la base décidée
  pour elle-même (conservation, effacement, index) relève de `[BdD]`.
- **On hésite entre `[archi]` et `[évol]`** : `[archi]` décide comment faire,
  `[évol]` le fait. Une grosse évolution peut commencer par une session
  `[archi]`, dont la proposition est ensuite réalisée dans une session
  `[évol]`.
- **Correction urgente en production** : la session `[principale]` la fait
  directement, sans ouvrir de session dédiée.
- **Claude Projet** : ses conversations suivent les mêmes titres et les mêmes
  branches `projet/<sujet>`.

## Qui propose le domaine ? — À DÉCIDER

Recommandation, à confirmer par l'éditeur :

- **La session propose, l'éditeur valide.** Dès le premier message, la
  session propose un titre, un domaine et une branche d'après ce lexique.
  L'éditeur accepte ou corrige.
- Dans les sessions cloud (claude.ai/code), la session peut renommer son propre
  titre une fois l'accord donné. Pour les autres interfaces, l'éditeur renomme
  lui-même (À VÉRIFIER).
- **Un nouveau domaine** : une session peut le proposer, l'éditeur décide. Le
  domaine est alors inscrit au journal des décisions et ajouté à ce lexique.
