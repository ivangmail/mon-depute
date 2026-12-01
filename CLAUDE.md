# Mon député — consignes pour Claude

Lire d'abord `docs/etat-du-projet.md` (façon de travailler avec l'éditeur,
règles, travail à plusieurs sessions), puis le journal des décisions du mois en
cours et du mois précédent (`docs/journal/AAAA-MM.md`).

- Au début de chaque session : `git fetch`, puis lister les branches non
  fusionnées (`git branch -r --no-merged origin/main`) avec leur dernier commit
  et sa date, et les signaler à l'éditeur. La session principale signale aussi
  les branches déjà fusionnées, que l'éditeur peut supprimer.
- À la fin de chaque tâche, relire `docs/feuille-de-route.md`, y mettre à jour le
  statut du point traité et proposer la suite à l'éditeur.
- Répondre en français. Vérité d'abord : « À VÉRIFIER » plutôt que deviner.
- Seule la session Claude Code **principale** pousse sur `main`. Les autres
  sessions (Claude Projet, autres sessions Claude Code) poussent sur des branches
  `projet/<sujet>`, jamais sur `main`, et n'ouvrent de PR qu'avec l'accord de
  l'éditeur. Une décision prise, elles préparent leur branche prête à fusionner
  (modifications, journal des décisions, feuille de route, tests) : voir
  « Travail à plusieurs sessions » dans `docs/etat-du-projet.md`.
- Une session qui ne sait pas si elle est la principale le demande à l'éditeur
  avant de pousser. Avant toute modification, récupérer le dernier `main` et
  partir de là.
- Une décision inscrite au journal des décisions (`docs/journal/`) fait foi ;
  toute contradiction est soumise à l'éditeur avant d'agir.
- Ne jamais demander ni recevoir de secret (clés, phrases secrètes, contenu de
  `/etc/mon-depute.env`).
