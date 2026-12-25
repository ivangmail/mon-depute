# Feuille de route — Mon député

Document de référence, à relire **à la fin de chaque tâche** pour choisir la
suivante. Il reprend tous les points ouverts du journal (alors dans
`docs/etat-du-projet.md`, depuis le 01/12/2026 dans `docs/journal/`)
au 30/11/2026 et les demandes de l'éditeur du même jour, avec pour chacune une
analyse critique (« challenge »).

Règles :
- une décision n'est prise que lorsque l'éditeur l'a écrite ; elle est alors
  reportée au journal des décisions, qui fait foi ;
- statut de chaque point : **À DÉCIDER** (question posée à l'éditeur),
  **PRÊT** (décidé, à faire), **EN COURS**, **FAIT** (date), **EN ATTENTE**
  (dépend d'un tiers) ;
- « À VÉRIFIER » signale une affirmation non confirmée à la source.

Dernière mise à jour : 17/12/2026 (texte de l'alerte de fraîcheur, 2.1 ; publications
sur les réseaux sociaux, 6.2) ;
12/12/2026 (relevés de veille des 09 et 11/12, section 8.2) ;
09/12/2026 (fusion de la veille concurrentielle, section 8) ;
07/12/2026 (intitulés du point du lundi) ; 02/12/2026 (registre des intitulés ;
benchmark actualisé et veille concurrentielle hebdomadaire) ; 01/12/2026 (tâche
planifiée des intitulés ; organisation des sessions ; lexique des sessions ; recherche
dans les interventions ; aperçu de la lettre mensuelle).

---

## 0. À surveiller cette semaine

| Date | Quoi | Statut |
|---|---|---|
| 30/11/2026 | Point du lundi (e-mail à l'éditeur) : intitulés à proposer s'il en signale | FAIT (20 textes validés) |
| 07/12/2026 | Tâche des intitulés à 20 h 36 : premier passage avec la branche prête à fusionner (consigne du 01/12/2026) | FAIT (16 textes validés ; branche `projet/libelles-2026-12-07` fusionnée le 07/12/2026 ; `git pull` sur le serveur avant le 09/12/2026 17:23 UTC) |
| 02/12/2026 | Lettre hebdomadaire : premier envoi avec « L'interroger sur ce vote », frise, thèmes | ENVOYÉE (journal : 5 lettres, 0 échec, aucune allégée) ; capture d'écran EN ATTENTE |
| 03/12/2026 | Lettres mensuelles (vérifiées le 30/11/2026, voir 4.1 ; aperçu de novembre vu et validé par l'éditeur le 01/12/2026) : capture d'écran de la lettre reçue, ligne « dont N trop lourdes » du journal d'envoi | ENVOYÉE (journal : 1 lettre, 0 échec, aucune allégée) ; capture d'écran EN ATTENTE |
| 04/12/2026 | Veille concurrentielle à 18 h 13 : premier passage (section 8) | ÉCHEC À L'ENVOI : relevé rédigé et tests passés, mais envoi sur GitHub refusé (dépôt non autorisé pour la tâche) ; relevé non récupéré. Corrigé : passage du 11/12/2026 poussé sans erreur |
| 20/12/2026 | Fichiers de l'Assemblée « dossiers » et « amendements » figés depuis le 13/12/2026 (les autres sont à jour) : signalement envoyé par l'éditeur à opendata@assemblee-nationale.fr le 20/12/2026 ; réponse en attente. Suivre l'alerte des contrôles quotidiens | EN COURS |
| 05/01/2027 | Première publication sur les réseaux sociaux (votes unanimes, 6.2) : recalculer les chiffres la veille | À VENIR |
| 07/12/2026 | Premières lettres concurrentes (NosParlementaires le lundi à 8 h ; Scruti dans la semaine ; Datan mensuelle, date À VÉRIFIER) : l'éditeur les transmet pour comparaison (8.1) | EN ATTENTE |

Rendu réel de la lettre dans Gmail, Outlook, mode sombre et téléphone : jamais
vérifié. Une capture d'écran de l'éditeur après l'envoi du 02/12 suffit.

---

## 1. Statistiques

Ce qui existe : le service de la lettre tient déjà des **compteurs journaliers
anonymes** (`lettre/abonnes.py`, table `compteurs` : une ligne par jour et par
événement, aucune adresse). Le point du lundi en donne le bilan. La page
Confidentialité promet : « Sans compte · Sans cookie », et pour le courrier au
député : « ce site ne le voit pas et n'en garde aucune trace ».

### 1.1 Clics « Écrire à son député » / « L'interroger sur ce vote », par texte et par député — FAIT (30/11/2026 : fiche et page Statistiques)

Demande : compter chaque clic, depuis le site ou la lettre, en ne gardant que le
texte concerné et le député, pas l'utilisateur.

Challenge :
- **Un clic n'est pas un message envoyé.** Le message part de la messagerie de
  l'utilisateur : on saura qu'il a ouvert le formulaire, jamais qu'il a envoyé.
  Il faudra l'écrire ainsi partout (« clics », pas « messages »).
- **Faisable sans donnée personnelle** : un compteur (jour, député, texte, origine
  site/lettre), sans adresse IP ni identifiant, sur le modèle des compteurs
  existants. Côté site, un petit appel au service `/api` au moment du clic ; côté
  lettre, les liens passent déjà par le site.
- **La promesse « ne garde aucune trace » doit être réécrite** : le contenu du
  message reste invisible, mais le clic sera compté. La page Confidentialité doit
  le dire avant la mise en service.
- Mesure d'audience exemptée de consentement si elle reste strictement agrégée
  (règle de la CNIL sur les traceurs, conditions précises **À VÉRIFIER**). Pas de
  cookie nécessaire.
- Publier ces chiffres (par député) ou les garder pour l'éditeur ? À décider :
  publiés, ils deviennent un indicateur de « popularité » qui n'est pas neutre.

Proposition : compteur agrégé, visible par l'éditeur seul dans le point du lundi
au début ; publication éventuelle plus tard, avec un seuil (voir 1.3).

### 1.2 Nombre de messages par utilisateur — REPORTÉ (décision du 30/11/2026 : pas de compteur dans le navigateur pour l'instant)

Demande : savoir combien de messages chaque utilisateur envoie, sans connaître les
textes.

Challenge :
- **C'est une donnée personnelle** : compter « par utilisateur » suppose de
  reconnaître l'utilisateur d'une fois sur l'autre (identifiant, cookie ou
  adresse e-mail). Le site n'en a pas, et la promesse « Sans cookie » l'interdit.
- Pour les abonnés, ce serait possible (les liens de la lettre peuvent porter
  leur identifiant), mais on relierait alors une personne à une démarche
  politique : donnée sensible au sens de l'article 9 du RGPD (**À VÉRIFIER**
  avec un juriste), information et probablement consentement nécessaires.
- Et on mesurerait des clics, pas des envois (voir 1.1).

Alternative sans identifier personne : une **distribution agrégée** calculée à
l'envoi de chaque lettre (« cette semaine, X abonnés ont cliqué au moins une
fois ») grâce à un jeton propre à chaque lettre, jamais conservé avec l'abonné.
Plus complexe ; à étudier seulement si 1.1 montre un usage réel.

### 1.3 Nombre d'abonnés par député — FAIT (30/11/2026, publié sur les fiches, seuil de 5)

Faisable immédiatement : la base des abonnés connaît la circonscription de chaque
abonné ; un comptage par circonscription ne garde aucune identité.

Challenge :
- **Petits nombres** : « 1 abonné dans telle circonscription » peut désigner une
  personne (un collaborateur, un proche). Proposition : n'afficher que les
  tranches (« moins de 5 », puis le nombre exact au-delà).
- Usage : point du lundi pour l'éditeur ; publication sur les fiches = indicateur
  de popularité, même réserve qu'en 1.1.

---

## 2. Sécurité et conformité

### 2.1 Contrôle des données de l'Assemblée (fraîcheur, intégrité) — FAIT (30/11/2026, voir deploiement/README.md « Contrôles quotidiens »)

Demande : vérifier que les sources (« les API ») sont bien rafraîchies et non
modifiées.

Ce qui existe : la date de chaque fichier téléchargé est enregistrée (table
`imports`) et affichée dans le bandeau ; la base attend si elle est occupée.

Challenge et proposition :
- **Fraîcheur** : alerte dans le point du lundi (et par e-mail le jour même) si un
  fichier de l'Assemblée n'a pas changé depuis N jours en période de session, ou
  si la collecte quotidienne a échoué.
  Premier déclenchement le 17/12/2026 (dossiers et amendements datés du 13/12/2026
  par l'Assemblée elle-même) : texte de l'alerte précisé le jour même, il dit
  maintenant que le retard vient de l'Assemblée (voir le journal).
- **Rattachements douteux** (point du lundi) : les motions de censure (49.3) en sont
  exclues depuis le 17/12/2026 (fausses alertes : titre sans mot commun avec le
  dossier de l'engagement de responsabilité, rattachement juste).
- **Intégrité** : l'Assemblée ne publie pas, à ma connaissance, d'empreinte
  signée de ses fichiers (**À VÉRIFIER**) ; on ne peut donc pas prouver qu'un
  fichier n'a pas été altéré. On peut en revanche détecter les **anomalies** :
  nombre de députés différent de 577 sièges, chute brutale du nombre de scrutins
  ou d'interventions, champs disparus. Le téléchargement en HTTPS protège le
  transport.
- Mêmes contrôles légers pour les services publics utilisés par la recherche
  d'adresse (géocodage IGN, API des communes) : une vérification quotidienne
  qu'ils répondent.

### 2.2 Contrôle de notre service `/api` et du site — FAIT en partie (30/11/2026 : site, `/api/sante`, code modifié sur le serveur, disque ; reste la limitation des requêtes dans Caddy et la revue des protections du formulaire)

- Vérification quotidienne que `/api/sante` répond et que les pages principales
  ont bien été régénérées (date du bandeau).
- Empreinte des fichiers du code déployé comparée à celle du dépôt (détecter une
  modification sur le serveur).
- Revue des protections existantes du formulaire (piège à robots, liens signés,
  double confirmation) et limitation du nombre de requêtes par adresse IP au niveau
  de Caddy.

### 2.3 Audit RGPD de la base des abonnés — FAIT (01/12/2026, `docs/conformite-rgpd.md`) ; actions 1 à 3 faites, 5 et 6 à l'éditeur

Livrable proposé : une fiche de conformité dans `docs/` (ce n'est pas un avis
juridique) :
- registre du traitement (finalité, base légale = consentement, données, durées) ;
- double confirmation de l'inscription (existe), désinscription en un clic
  (existe), purge des inscriptions non confirmées (existe) : à vérifier une à une ;
- sous-traitants : Scaleway (hébergement, envoi des e-mails, sauvegarde), contrat
  de sous-traitance et localisation dans l'UE **À VÉRIFIER** ;
- sauvegarde chiffrée hors serveur (existe) ;
- **thèmes choisis à l'abonnement** : peuvent révéler des opinions politiques
  (article 9) — **À VÉRIFIER** avec un juriste, point déjà ouvert ;
- droits d'accès, de rectification et d'effacement : procédure à écrire.

### 2.4 Autres points juridiques déjà ouverts — EN ATTENTE

- Photos des députés : droits **À VÉRIFIER** avant toute utilisation.
- Licence du code : décision de l'éditeur attendue.
- Étapes 5b (questions publiques modérées) et 5c (réponse du député) : en attente
  d'un avis juridique.

---

## 3. Canaux pour interpeller son député (X, LinkedIn, autres) — FAIT pour X (30/11/2026, lien à vérifier en ligne), À DÉCIDER pour les autres

Ce qui existe : le message part par e-mail (Gmail, Outlook.com, Yahoo, logiciel
de l'appareil, ou copier-coller). Les données de l'Assemblée contiennent aussi des
comptes publics de députés : Twitter/X (411 entrées dans la base, anciens députés
compris), Facebook (372), Instagram (278), LinkedIn (149).

Challenge :
- **Changement de nature** : un e-mail est privé ; un message sur X est
  **public**. Le site préremplirait une interpellation publique : risque de
  harcèlement en masse, ou de publications agressives attribuées à l'usage du
  site. Le texte proposé devrait rester factuel (le vote, la question), modifiable
  par l'utilisateur, sans ton polémique.
- **Ce qui est techniquement possible sans compte ni API**, par simple lien :
  - X : lien de publication préremplie mentionnant le compte du député
    (`twitter.com/intent/tweet?text=…`, toujours actif **À VÉRIFIER**) ;
  - Bluesky : lien de publication préremplie (**À VÉRIFIER**), mais les comptes
    Bluesky des députés ne sont pas dans les données de l'Assemblée ;
  - LinkedIn, Facebook, Instagram : **pas de message prérempli vers une
    personne** par lien, à ma connaissance (**À VÉRIFIER**) ; au mieux, ouvrir le
    profil du député avec le message copié dans le presse-papiers.
- Les comptes listés par l'Assemblée peuvent être anciens ou inactifs.

Proposition : commencer par X seulement, en option discrète sous « Envoyer avec »,
avec un texte court et factuel ; LinkedIn et Facebook : bouton « Ouvrir son
profil » + « Copier le message ». Décision de principe de l'éditeur d'abord
(publique ou non).

---

## 4. Données et contenus

### 4.1 Lettre mensuelle : la vérifier — FAIT (30/11/2026)

Résultat : voir le journal du 30/11/2026 (repli sans frise ajouté). Reste à voir
le rendu réel dans une messagerie après l'envoi du 03/12 (point 0).
Aperçu de la lettre de novembre 2026 (69-3) vu et validé par l'éditeur le
01/12/2026 (journal du 01/12/2026) ; débordement sur téléphone constaté, voir 4.7.

Analyse initiale :

Constat : la lettre mensuelle **n'est pas l'agrégation de 4 lettres
hebdomadaires**. Elle est composée par les mêmes règles sur le mois civil
précédent (`lettre/abonnes.py`, `periode`). Les plafonds d'affichage (nombre de
votes, de textes, d'interventions montrés) sont-ils adaptés à un mois ?
L'agenda « à venir » a-t-il un sens dans une lettre du 3 ? Jamais vérifié.

Proposition : composer la lettre mensuelle d'octobre 2026 de plusieurs députés,
la relire avec l'éditeur, ajuster les plafonds. À faire avant l'envoi du 03/12.

### 4.2 Thèmes de prédilection d'un député (« nuage de mots ») — À DÉCIDER

Données : 325 373 interventions, environ 18,8 millions de mots (base du
10/11/2026).

Challenge :
- Un nuage de mots brut montre surtout des mots vides et le vocabulaire de
  procédure (« amendement », « article », « collègues »). Il faut une méthode :
  les mots **plus fréquents chez ce député que chez l'ensemble des députés**
  (pondération statistique de type TF-IDF), après retrait des mots de procédure.
  Méthode déterministe, la même pour tous, sans IA (règle du projet).
- Mieux qu'un nuage (peu lisible, tailles trompeuses) : une liste classée des
  thèmes et expressions caractéristiques, rattachés aux **thèmes du site**
  (ceux de la lettre), avec le nombre d'interventions.
- Biais à expliquer dans la Méthodologie : rapporteurs et ministres de la veille
  parlent beaucoup d'un seul texte ; la présidence de séance est exclue.

### 4.3 Catégorie « guignol » (interventions sans rapport, invectives, obstruction) — EN ATTENTE (à définir après l'étude des nuages de mots, 4.2)

Challenge :
- **Contraire à la règle du site** : « Aucune note, aucun classement : des faits ».
  Qualifier une intervention d'inutile est un **jugement**, et ce jugement serait
  attribué au site.
- **Risque juridique** : désigner nommément un député comme auteur
  d'interventions « inutiles » ou « guignolesques » expose à une contestation
  (diffamation, **À VÉRIFIER** avec un juriste) et ruine la neutralité qui fait la
  valeur du site, y compris auprès des députés (voir 6.1).
- **Infaisable sans IA ou lecture humaine** pour juger du « hors sujet », et la
  règle du projet exclut tout contenu généré par IA propre à chaque député.

Ce qui est objectivable, à partir des comptes rendus officiels, sans jugement :
- rappels à l'ordre et sanctions disciplinaires prononcés par la présidence
  (s'ils sont repérables dans les données, **À VÉRIFIER**) ;
- rappels au règlement demandés par le député ;
- part des interventions très courtes (interpellations, exclamations notées au
  compte rendu) ;
- part des interventions portant sur le texte inscrit à l'ordre du jour.

À approfondir ensemble : quel comportement précis veut-on montrer, et peut-on le
mesurer par un fait officiel plutôt que par une appréciation ?

### 4.4 Positions sur un mot-clé ou un thème, à la demande (ex. « loi Duplomb ») — Recherche de textes : FAIT (fusionnée le 01/12/2026) ; interventions : FAIT (fusionnée le 02/12/2026)

Recherche dans les interventions (01/12/2026, session `[évol] 4.4 Recherche dans les
interventions`) : sur chaque fiche, « Chercher dans ses interventions » (mot, expression
entre guillemets, filtre par thème avec décompte), extrait surligné, lien vers le
paragraphe du compte rendu officiel et vers la page du texte quand elle existe ;
section Méthodologie (`#interventions`), tests (`tests/test_interventions.py`), essai
dans Chromium sur les données du 01/12/2026. Décisions de l'éditeur : voir le journal.
Après la fusion, sur le serveur : recharger les débats avec `--forcer` (deux colonnes
ajoutées : ancre du paragraphe et numéros des textes ; sans rechargement, liens sans
ancre et aucun thème).

Suites repérées :
- **Textes sans thème** — À DÉCIDER : 11 884 interventions portent sur un texte
  sans thème et tombent dans « Autres sujets », dont 9 309 sur « Simplification de
  la vie économique » (DLR5L16N49868, commission spéciale, absent de
  `collecte/themes_corrections.csv`) ; les autres sont surtout des propositions de
  résolution, sans commission saisie au fond. Classement à la main à valider par
  l'éditeur.
- Recherche chez **tous les députés** à la fois (« qui a parlé de… ») : demanderait
  l'index plein texte sur le serveur (environ 57 Mo, FTS5 À VÉRIFIER sur le serveur) et
  le service `/api` ; écartée pour l'instant (choix du fichier statique).
- Rendu réel sur le site après déploiement : À VÉRIFIER par l'éditeur.

Suite repérée à la fusion (01/12/2026) — FAIT le 01/12/2026, branche
`projet/recherche-texte-intitules`, fusionnée le 02/12/2026 (règle élargie, 9 rattachements validés le 02/12/2026, voir
`docs/propositions/2026-12-01-votes-texte-entier.md`) ; reste À DÉCIDER : les 51 votes sur
« l'article unique » d'un texte. Constat d'origine : la recherche ne
retient que les scrutins dont le titre commence par « l'ensemble ». 16 votes sur un
texte entier sont intitulés autrement (« la proposition de loi… », « le projet de
loi… », « la proposition de résolution… ») et manquent, dont le vote solennel du
13/10/2026 sur les violences sexuelles et sexistes (scrutin n° 8705). Élargir la règle
`ENSEMBLE` de `collecte/textes.py` (la lettre, elle, retient aussi tous les scrutins
solennels : `MAJEUR` dans `lettre/contenu.py`), et rattacher à leur texte ceux d'avant
mars 2026, comme les 150 autres. En attendant, la Méthodologie (« ceux que l'Assemblée
a votés sur l'ensemble ») est un peu plus large que ce que la page montre.

Période couverte précisée dans la Méthodologie (01/12/2026, branche
`projet/recherche-texte-periode`) : 17ᵉ législature seulement, depuis le 08/10/2024.
Remonter à la 16ᵉ législature : non demandé, À DÉCIDER si besoin.

Décisions de l'éditeur du 01/12/2026 (journal) : recherche de **textes** seulement,
index statique, votes sur l'ensemble du texte, vote de chaque député et ligne de
chaque groupe (règle des 60 %) ; anciens votes rattachés par
`collecte/rattachements_scrutins.csv` (option B) ; surnoms dans
`collecte/surnoms_textes.csv`, validés par l'éditeur.

Fait (01/12/2026, session `[évol] 4.4 Recherche par texte et surnom`) : page
« Chercher un texte » (`textes.html`, 186 textes sur les données du 01/12/2026) et une
page par texte (`textes/<dossier>.html`), lien dans la barre de navigation, section
Méthodologie, tests (`tests/test_textes.py`).

Validés par l'éditeur le 01/12/2026 : les 150 rattachements d'anciens votes
(`docs/propositions/2026-12-01-rattachements-anciens-scrutins.md`) et le surnom
« loi Duplomb ». D'autres surnoms : sur demande de l'éditeur.

Reste ensuite : recherche dans les interventions (faite le 01/12/2026, voir plus haut) ; lien depuis les fiches et la lettre vers la page d'un texte
(À DÉCIDER).

Demande d'utilisateurs : voir les votes et interventions d'un député (ou de tous)
sur un sujet.

Faisabilité : bonne.
- Le texte surnommé « loi Duplomb » est dans la base (« Proposition de loi visant
  à lever les contraintes à l'exercice du métier d'agriculteur »,
  DLR5L17N50819) ; « Duplomb » apparaît dans 331 interventions.
- SQLite (bibliothèque standard) dispose de la recherche plein texte (FTS5,
  vérifié dans l'environnement de travail ; **À VÉRIFIER** sur le serveur).

Challenge :
- **Les surnoms ne sont pas dans les données officielles** : il faut une table
  d'alias validée par l'éditeur (« loi Duplomb » → dossier), comme les intitulés.
- Site statique : la recherche doit passer par le service `/api` (index plein
  texte sur le serveur) ; charge et abus à surveiller (limitation des requêtes).
- Une recherche par mot dans les interventions remonte des mentions, pas des
  positions : il faut distinguer **votes** (position nette) et **interventions**
  (citations, à lire).

Proposition : commencer par une recherche de **textes** (titres, intitulés, alias)
qui mène aux votes de chaque député sur ces textes ; puis la recherche dans les
interventions.

### 4.5 Refonte des fiches (décidée le 26/11/2026) — PRÊT

Fait : barre de résultat, « Où en est ce texte », hémicycle (29/11/2026).
Reste, dans l'ordre de `docs/propositions/2026-11-25-refonte-lettre-et-site.md`
§ 3 :
1. votes par thème (lien avec 4.2 et 4.4) ;
2. page « Comprendre » ;
3. faits marquants ;
4. activité dans le temps ;
5. images de partage propres à chaque fiche ;
6. photo (droits **À VÉRIFIER**, voir 2.4).

### 4.6 Autres contenus — divers statuts

- Intitulés en langage courant des nouveaux textes : chaque semaine, sur demande
  (« propose les libellés des nouveaux textes »). — FAIT pour le point du lundi du
  30/11/2026 (20 textes) et du 07/12/2026 (16 textes, branche
  `projet/libelles-2026-12-07`, fusionnée le 07/12/2026) et du 14/12/2026 (2 textes,
  validés le 17/12/2026 ; e-mail du point non reçu, liste tirée du journal du
  serveur) ; à
  refaire chaque lundi. Tâche planifiée de claude.ai le
  lundi à 20 h 36, heure de Paris ; consigne alignée sur le circuit des branches
  prêtes à fusionner (01/12/2026).
- Skill `libelles-mon-depute` (claude.ai) : remplacer l'ancien circuit (fichier de
  proposition, « lis la branche ») par celui des branches prêtes à fusionner. —
  FAIT le 01/12/2026 par l'éditeur dans les réglages des skills (déclaré par
  l'éditeur, non vérifiable depuis une session Claude Code).
- Connecteurs de la tâche planifiée limités à Gmail. — EN ATTENTE : impossible
  avec l'outil des tâches planifiées ; réglage à chercher par l'éditeur dans
  claude.ai (À VÉRIFIER qu'il existe).
- Revue des anciens intitulés à verbe d'appréciation (décision du 26/11/2026). —
  FAIT le 30/11/2026 (10 lignes revues, branche `projet/libelles-revue-2026-11-30`,
  fusionnée le 30/11/2026) ; À VÉRIFIER : dispositif de DLR5L17N55014.
  DLR5L17N53069 vérifié le 01/12/2026 (prolongation et action en diminution
  confirmées dans le n° 3393) ; À VÉRIFIER : objet du second délai porté à un an.
  À revoir si le texte définitif rend l'encadrement permanent (version de
  l'Assemblée) au lieu de le prolonger (version du Sénat).
- Registre des intitulés (`docs/historique-intitules.md`) : FAIT le 02/12/2026
  (branche `projet/historique-intitules`, fusionnée le 02/12/2026). Ajout d'une section au
  registre à chaque validation : consigne de la tâche planifiée du lundi mise à
  jour le 02/12/2026 (étapes 2, 4 et 5 b) ; skill `libelles-mon-depute` mis à jour
  et envoyé à l'éditeur le 02/12/2026. — EN ATTENTE : enregistrement du skill par
  l'éditeur dans claude.ai (en attendant, la consigne de la tâche prime).
- Lettre d'exemple de l'accueil (`MD_EXEMPLE_LETTRE`) : circonscription fixe ou
  tirage chaque semaine. — À DÉCIDER.
- Page « Composition de l'Assemblée » (données et hémicycle déjà disponibles). —
  À DÉCIDER.
- Cas à vérifier : texte sur les réseaux sociaux et les mineurs, promulgué après
  une décision « non conforme » du Conseil constitutionnel. — PRÊT.
- Adresse e-mail manquante d'Isabelle Delyon. — À VÉRIFIER.
- Étape 6 (débats en commission) : pas commencée.

### 4.7 Lettre trop large sur téléphone — REPORTÉ (décision du 01/12/2026)

Constat du 05/12/2026 sur la lettre hebdomadaire réellement reçue (captures de
l'éditeur, Gmail sur Android, mode sombre) : **pas de débordement**. L'en-tête, les
cartes de vote (barre de résultat, position, lien « L'interroger sur ce vote ») et la
frise « Où en sont ces textes » (quatre étapes par ligne, libellés repliés) tiennent
dans l'écran, sans réduction du texte ; le mode sombre est lisible. Le débordement
mesuré dans un navigateur ne se voit donc pas dans Gmail sur Android. Bas de la
lettre vérifié aussi (présences en commission, « Sa fiche complète », « Signalez-la »,
« Gérer votre abonnement », « Vous désabonner » : complets, non coupés). Priorité
basse ; restent À VÉRIFIER : Gmail sur ordinateur, Outlook, Mail sur iPhone.

Fiche du site sur téléphone (capture de l'éditeur du 05/12/2026) — FAIT le
05/12/2026 : le tableau « Ses votes sur les textes entiers » débordait (622 px pour
380) et cachait la colonne « Résultat ». Sous 640 px, les tableaux de la fiche
deviennent des cartes (une par ligne) ; aucun débordement mesuré sur 60 fiches à 360
et 412 px ; affichage sur ordinateur inchangé.

Constat du 01/12/2026, sur l'aperçu de la lettre mensuelle de novembre 2026
(69-3), ouvert dans un navigateur (Chromium) : la lettre ne descend pas sous
environ **436 px** de large. Sur un écran de 360 à 420 px, elle dépasse d'une
vingtaine de pixels et défile de côté. La lettre hebdomadaire utilise la même
mise en page (`lettre/visuel.py`) : touchée aussi (436 px sur un écran de 375 px,
mesuré à la fusion le 02/12/2026).

Challenge :
- Cause probable, non confirmée : les étiquettes en `white-space:nowrap`
  (thème, « VOTE SOLENNEL », position), dont certaines sont longues
  (« ÉCONOMIE, ÉNERGIE ET CONSOMMATION »), dans des cartes à marges internes.
- Gmail et Outlook peuvent réduire automatiquement une lettre trop large :
  À VÉRIFIER sur la capture d'écran de l'éditeur (point 0) avant de corriger.

Proposition : après les envois du 02/12 et du 03/12, mesurer la largeur minimale
de plusieurs lettres, identifier l'élément en cause et autoriser le retour à la
ligne des étiquettes ; test de non-régression sur la largeur minimale.

---

## 5. Référencement

- FAIT (29-30/11/2026) : sitemap, robots.txt, llms.txt, adresses officielles,
  données structurées, page « Présidentielle 2027 », Bing.
- Faits datés de la page 2027 à revérifier à chaque actualité électorale
  (`collecte/elections.py`, `VERIFIE_LE`). — EN ATTENTE.
- IndexNow (signaler à Bing les pages modifiées) ; versions Markdown des pages
  (llms.txt v2.1). — À DÉCIDER, intérêt incertain.
- Liens externes de la page « Pourquoi ? » à cliquer par l'éditeur. — EN ATTENTE.

---

## 6. Communication et bêta-test

### 6.1 E-mail aux députés pour qu'ils testent le site — PRÊT (pilote d'abord, dont Marie-Charlotte Garin, décision du 30/11/2026)

Challenge :
- **Le moment** : un député découvrira d'abord sa propre fiche. Toute erreur sur
  ses chiffres sera vue par lui et son équipe. Mieux vaut avoir vérifié la lettre
  (0 et 4.1), la page Confidentialité et les points juridiques (2.3) avant.
- **Commencer petit** : un pilote auprès de 15 à 20 députés de tous les groupes
  (même message, même règle, choisis par tirage au sort pour rester neutre),
  puis les 577.
- **Envoi** : 577 messages identiques depuis une adresse nouvelle risquent d'être
  classés comme indésirables par la messagerie de l'Assemblée. Envoi étalé,
  personnalisé (nom du député, lien vers sa fiche), depuis l'adresse de
  l'éditeur, avec désinscription possible.
- **Cadre** : prospection vers des adresses professionnelles, en lien avec leur
  fonction : en principe admise si l'expéditeur est identifié et que le
  destinataire peut s'y opposer (règles CNIL **À VÉRIFIER**).
- **Préparer la réception** : formulaire ou adresse dédiée pour les
  signalements, engagement de délai de correction, réponse type aux demandes de
  retrait (le site publie des données publiques ; on corrige les erreurs, on ne
  retire pas un député à sa demande). Attendre aussi des contestations sur les
  indicateurs : la Méthodologie doit être prête à être lue de près.
- **Collaborateurs** : ce sont souvent eux qui lisent ; prévoir un message qui
  leur parle aussi.

Proposition : brouillon de l'e-mail rédigé par Claude, validé par l'éditeur,
envoyé par l'éditeur.

---

### 6.2 Publications sur les réseaux sociaux (« statistiques insolites ») — EN COURS (17/12/2026)

Décision du 17/12/2026 (journal) : les publications peuvent nommer un député, avec
des faits sourcés ; la règle du site est inchangée. Récapitulatif (records, votes
contre la majorité de son groupe, garde-fous, plan de recherche) : document Claude
Docs « Statistiques insolites des députés — récapitulatif » (hors dépôt).
- Records de la législature sans nom : 7 projets de publication rédigés le
  17/12/2026 ; 6 retenus dans le calendrier du 20/12/2026. Vérifiés sur les pages des scrutins : égalité
  113-113 (n° 117), 574 votants (n° 4696), motion de censure adoptée (n° 519).
  Vérifiés aussi le 18/12/2026 : journée record (195 scrutins le 27/11/2025,
  n° 4244 à 4438) et textes les plus votés (aide à mourir 931, budget 2026 927,
  comptés par titre ; bornes vérifiées sur le site) et unanimité (126 votes et non
  159, motions de censure exclues ; 5 exemples vérifiés, dont 462 voix pour et 0
  contre le 20/07/2026). Piste retenue par l'éditeur le 18/12/2026 : « sur quoi
  les députés sont-ils tous d'accord ? », environ 1 vote unanime sur 5 (26 sur 126)
  porte sur les violences faites aux femmes et aux enfants ; texte VALIDÉ le
  18/12/2026 (chiffres à recalculer le jour de la publication). Le
  scrutin n° 1016 (adopté à 8 voix) est mis de côté : sa page dit « adopté », mais
  indique l'amendement comme « Retiré ».
- Votes contre la majorité de son groupe : **les deux versions** (décision du
  17/12/2026) : A (Annie Vidal, EPR, record sur les textes de fin de vie : 610 votes
  sur 866) et B (hors fin de vie, parmi les députés en exercice : Alix Fruchon, LIOT,
  20,6 %, députée depuis le 13/11/2025). Textes PRÊTS dans le récapitulatif ;
  publication les 28/01 et 02/02/2027. Consignes de vote vérifiées le 24/12/2026 :
  aucune source officielle sur une « liberté de vote » d'EPR ni sur une absence de
  consigne chez LIOT, donc les textes citent seulement la répartition vérifiée des
  voix (aide à mourir, vote final n° 8280 : EPR 64-18-9, LIOT 10-8-4).
- Calendrier VALIDÉ le 20/12/2026 : deux publications par semaine, mardi et jeudi,
  du 05/01 au 02/02/2027 (votes unanimes, égalité 113-113, motions de censure,
  journée record, unanimité, 574 votants, textes les plus votés, puis versions A et
  B), puis la série sur les mots à partir de février. Chiffres à recalculer la veille
  de chaque publication. Réseaux et heure DÉCIDÉS le 24/12/2026 : X et Instagram,
  à 18 h (heure de Paris). Visuels : 3 versions par publication proposées le
  24/12/2026 (chiffre géant, bandeau sombre, datavisualisation ; 1080 × 1350,
  couleurs du site, sans portrait), générées par script hors dépôt, plus un prompt
  pour une autre IA ; choix de l'éditeur À DÉCIDER.
- Thèmes favoris, obsessions et mots étranges des interventions : FAIT le 17/12/2026
  (calcul hors dépôt, méthode du 4.2, sans IA) ; résultats dans le récapitulatif.
  Citations : les 14 vérifiées mot pour mot sur les comptes rendus officiels (3 le
  17/12, 11 le 20/12/2026). Contexte délicat pour « montgolfière » (moquerie visant
  un député) et « brainwasher » (phrase citant deux victimes) ; l'éditeur garde les
  14 (20/12/2026).

## 7. Organisation du travail à plusieurs sessions

Proposition : `docs/propositions/2026-12-01-organisation-sessions.md`.

### 7.1 Journal des décisions, un fichier par mois — FAIT (01/12/2026, `docs/journal/`)

### 7.2 Inventaire des branches au début de chaque session — FAIT (01/12/2026, `CLAUDE.md`)

### 7.3 Avis d'autres IA dans le circuit des propositions — FAIT (01/12/2026, « Travail à plusieurs sessions »)

### 7.4 Une session par tâche, nommée par domaine — FAIT (01/12/2026, `docs/lexique-sessions.md`) ; « qui propose le domaine » À DÉCIDER

Neuf domaines gardés par l'éditeur le 01/12/2026 (`[principale]`, `[BdD]`,
`[archi]`, `[contrôles]`, `[récurrent]`, `[évol]`, `[contenu]`, `[revue]`,
`[orga]`). Reste à décider : la session propose-t-elle elle-même titre, domaine
et branche (recommandation, puis une ligne dans `CLAUDE.md`), ou l'éditeur les
fixe-t-il ?

### 7.5 Branches fusionnées à supprimer — FAIT (01/12/2026, par l'éditeur sur GitHub ; vérifié : seule `main` reste)

Suppression acceptée par l'éditeur le 01/12/2026, refusée par le proxy git de la
session (HTTP 403), faite par l'éditeur : `ccr-b158afea-texobv`, `projet/contacts`,
`projet/libelles-2026-11-24`, `projet/libelles-revue-2026-11-30`,
`projet/references`, `travail/presidentielle-2027`. Après fusion :
`projet/regle-journal-sessions`, `projet/taches-planifiees`,
`projet/libelles-2026-11-30` et `projet/organisation-sessions`.

## 8. Veille concurrentielle

### 8.1 Benchmark des sites comparables, actualisé — FAIT (02/12/2026, `docs/propositions/2026-12-02-benchmark.md`)

Sites visités le 02/12/2026 dans un navigateur. Principaux constats : trois
concurrents envoient aussi un récapitulatif hebdomadaire sur son député (Scruti,
NosParlementaires ; Agora Citoyens hors ligne) ; NosDéputés n'a pas encore de
version pour la 17ᵉ législature ; MonÉlu est hors ligne. Pistes de la section 5
du benchmark : recevoir les lettres concurrentes **EN COURS** (02/12/2026 : l'éditeur
est inscrit à Scruti, NosParlementaires et Datan, députée 69-3 ; comparaison à faire
avec la lettre de Mon député dès les premières lettres reçues) ; page « Mon député
et les autres sites », Méthodologie, historique des évolutions, frise des étapes :
**À DÉCIDER**.

### 8.2 Veille hebdomadaire — EN COURS (tâche créée le 02/12/2026, premier passage le 04/12/2026)

Tâche planifiée claude.ai « Veille concurrentielle Mon député (vendredi) », le
vendredi à 18 h 13, heure de Paris ; méthode et liste des sites dans
`docs/veille/` ; relevés `docs/veille/AAAA-MM-JJ.md` sur une branche
`projet/veille-AAAA-MM-JJ`.

| Relevé | Statut |
|---|---|
| 02/12/2026 (relevé de départ : benchmark) | FAIT (branche fusionnée le 09/12/2026) |
| 04/12/2026 | ÉCHEC À L'ENVOI : la session de la tâche a rédigé le relevé (tests passés) mais GitHub a refusé l'envoi (HTTP 403, dépôt hors des dépôts autorisés de la tâche) ; relevé resté dans le conteneur, non récupéré. Corrigé : les passages du 09/12 (lancé à la main) et du 11/12/2026 ont poussé leur branche sans erreur |
| 09/12/2026 (passage lancé à la main, `docs/veille/2026-12-09.md`) | FAIT (branche `projet/veille-2026-12-09` fusionnée le 12/12/2026) : pas de nouveau site ; application Scruti illisible (api.scruti.fr refusé par le réseau) ; ProPublica Represent arrêté selon le site ; Datan, Mandat et QuiEstMonDéputé ne bougent plus |
| 11/12/2026 (`docs/veille/2026-12-11.md`) | FAIT (branche `projet/veille-2026-12-11` fusionnée le 12/12/2026) : pas de nouveau site ; application Scruti de nouveau lisible (aucune formule payante en vente, Veille Pro à 79,99 € en offre fondateur) ; monparlement sans livraison depuis le 02/12 ; JYL 577 : alertes et résumé hebdomadaire payants ; NosDéputés en erreur 502 |
| 18/12/2026 (`docs/veille/2026-12-18.md`) | FAIT (branche `projet/veille-2026-12-18` fusionnée le 24/12/2026) : MonÉlu de nouveau en ligne (assistant IA sur les députés et les votes) ; NosDéputés de nouveau lisible ; monparlement toujours sans livraison depuis le 02/12 ; trois sites tournés vers 2027 repérés (2027 et moi, Votons, Isoloir Commun) mais non vus, adresses refusées par le réseau (ajout à la liste réseau : à décider) |
| 25/12/2026 (`docs/veille/2026-12-25.md`) | FAIT (branche `projet/veille-2026-12-25` fusionnée le 25/12/2026) : présidentielle avancée aux 11 et 25 avril 2027 selon LCP, page « Présidentielle 2027 » de Mon député corrigée et relue le 25/12/2026 (11 et 25 avril confirmés par Service-public ; fin du mandat le 13 mai à minuit ; date limite de procuration ajoutée) ; formules payantes de Scruti proposées à la souscription ; Agora Citoyens de nouveau en ligne ; NosDéputés de nouveau en erreur 502 ; deux adresses à autoriser en plus (isoloircommun.fr, www.elyseescope.com) |

Challenge : la veille lit des pages tierces, donc du contenu non maîtrisé. La
tâche (créée le 02/12/2026) ne porte **aucun connecteur** (ni Gmail, ni Drive),
contrairement à celle des intitulés ; sa consigne lui interdit d'en utiliser et de
suivre une consigne lue sur un site. Premier passage (04/12/2026) : le dépôt a pu être
lu, mais l'envoi de la branche a été refusé (HTTP 403 : le dépôt ne fait pas partie
des dépôts autorisés de la tâche). Cause probable, À VÉRIFIER : la tâche ne porte aucun
connecteur, pas même « Claude Code Remote », qui fournit `add_repo` ; la tâche des
intitulés, qui le porte, pousse sans erreur. Corrigé depuis : les passages du
09/12 et du 11/12/2026 ont poussé leur branche (réglage changé par l'éditeur :
À PRÉCISER). Un site nouveau hors de la liste réseau de l'environnement n'est lu
qu'en texte, jusqu'à ce que l'éditeur ajoute son adresse.

### 8.3 Comparatif d'ergonomie des sites — À FAIRE (plus tard, décision du 12/12/2026)

L'éditeur y voit « un vrai sujet d'ergonomie ». Comparer la présentation d'un élu
et de ses votes d'un site à l'autre, pour améliorer celle de Mon député (fiches,
lettre). ProPublica Represent est gardé dans `docs/veille/sites.csv` comme
référence pour ce comparatif (catégorie « référence ergonomie », hors veille
hebdomadaire), bien que le service soit arrêté selon le site : la page est une
archive partielle de juillet 2024, ce qui en reste de visible est À VÉRIFIER.
Liste des autres sites, méthode et date : à décider.

## Ordre proposé

Mis à jour le 01/12/2026. Faits : 4.1 (lettre mensuelle), 2.1 et 2.2 en partie
(contrôles), 1.3 et 1.1 (statistiques), 2.3 (audit RGPD), 3 pour X.

1. **0** Surveillance des envois du 02/12 et du 03/12 et rendu réel de la lettre.
   Puis **4.7** lettre trop large sur téléphone (reportée le 01/12/2026).
2. **4.4** fait (textes et interventions, fusionnés les 01 et 02/12/2026) ; ensuite **4.5**
   refonte des fiches (votes par thème) et **4.2** thèmes de prédilection.
3. **6.1** Pilote auprès de quelques députés (dont Marie-Charlotte Garin), puis tous ;
   cadrage RGPD propre à cette prise de contact.
4. **2.2** Reste des contrôles : limitation des requêtes dans Caddy, revue des
   protections du formulaire.
5. **2.3** Suites de l'audit à l'éditeur : région Scaleway, journaux d'envoi,
   relecture juridique.
6. **3** Autres canaux que X, selon décision.

## Questions à l'éditeur

Réponses du 30/11/2026 (inscrites au journal) : statistiques publiées, avec une
moyenne ; messages par utilisateur en version agrégée ; X oui ; « guignol » après
l'étude des nuages de mots ; pilote d'abord, dont Marie-Charlotte Garin.
