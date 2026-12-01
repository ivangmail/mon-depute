# Base des abonnés : fiche de conformité (RGPD)

Audit de la session Claude Code principale, 01/12/2026, point 2.3 de
`docs/feuille-de-route.md`. **Ce n'est pas un avis juridique** : les points
marqués « À VÉRIFIER » demandent la lecture d'un juriste ou d'un document
officiel. Les constats « code » ont été vérifiés dans le dépôt (commit 20e4cb6) ;
la configuration réelle du serveur n'a pas été vue depuis la session.

---

## 1. Registre du traitement (proposition)

Le RGPD (article 30) impose de tenir un registre des traitements ; l'exemption des
structures de moins de 250 personnes ne vaut pas pour un traitement régulier,
comme l'envoi d'une lettre périodique (**À VÉRIFIER**, mais la tenue du registre
ne coûte rien). Proposition :

| Rubrique | Contenu |
|---|---|
| Traitement | Lettre d'information sur l'activité d'un député |
| Responsable | L'éditeur du site (`MD_EDITEUR`), contact `MD_CONTACT` |
| Finalité | Envoyer à l'abonné, chaque semaine ou chaque mois, l'activité du député de la circonscription choisie ; rien d'autre |
| Base légale | Consentement (case obligatoire, puis confirmation par e-mail) |
| Personnes concernées | Les abonnés à la lettre |
| Données | Adresse e-mail ; circonscription suivie ; fréquence ; thèmes mis en avant (facultatifs) ; statut ; dates d'inscription, de confirmation, du dernier envoi et du dernier e-mail de service |
| Données non collectées | Nom, adresse postale, adresse IP (voir 2.2) |
| Destinataires | L'éditeur ; le prestataire d'envoi des e-mails, pour l'envoi seulement |
| Sous-traitants | Scaleway : hébergement du serveur, envoi des e-mails (Transactional Email), stockage des copies chiffrées (Object Storage) |
| Transferts hors UE | Aucun prévu ; localisation des services Scaleway utilisés **À VÉRIFIER** dans la console (région du serveur, de l'envoi, du stockage) |
| Durées | Jusqu'au désabonnement ; inscription non confirmée effacée sous 7 jours ; copies de sauvegarde : 14 jours |
| Sécurité | Serveur dédié ; base lisible par le seul compte du service ; liens signés (HMAC) ; copies hors serveur chiffrées (AES-256, clé dérivée d'une phrase secrète) ; aucun cookie |

Statistiques associées, **sans donnée personnelle** : compteurs journaliers
(inscriptions, confirmations, désabonnements) et clics « Écrire » ou
« L'interroger » (jour, député, vote, origine).

---

## 2. Les promesses de la page Confidentialité, confrontées au code

### 2.1 Tenues

| Promesse | Constat dans le code |
|---|---|
| Seules l'adresse, la circonscription, la fréquence et les thèmes sont conservés | Table `abonnes` : ces colonnes, plus le statut et des dates (inscription, confirmation, dernier envoi, dernier e-mail de service) ; les dates ne sont pas citées par la page (voir 3.3) |
| Consentement : case cochée puis confirmation par e-mail | Case obligatoire côté serveur ; statut « attente » jusqu'au clic sur le lien de confirmation ; date de confirmation conservée (preuve du consentement) |
| Inscription non confirmée effacée sous 7 jours | `DELAI_CONFIRMATION = 7`, purge lancée chaque jour par la tâche quotidienne |
| Désabonnement en un clic, adresse effacée | Lien dans chaque lettre et en-tête `List-Unsubscribe-Post` (désabonnement depuis la messagerie) ; la ligne est supprimée, seul un compteur augmente |
| Disparition des copies de sauvegarde sous 14 jours | 14 copies locales et 14 copies distantes conservées, une par jour, les plus anciennes supprimées |
| Copies distantes illisibles par l'hébergeur | Chiffrement avant envoi (openssl, AES-256-CBC, PBKDF2, 600 000 itérations) ; phrase secrète hors du dépôt |
| Statistiques non reliées à une adresse | Tables `compteurs` et `clics` : aucune adresse, aucun identifiant |
| Adresse jamais utilisée pour un autre envoi | Seuls envois : confirmation, lettre, page de gestion ; le point du lundi à l'éditeur ne contient que des nombres |
| Aucun cookie | Aucun cookie ni stockage dans le navigateur (`localStorage`, `sessionStorage`) dans les scripts du site |

### 2.2 Adresse IP

- Le service de la lettre utilise l'adresse IP **en mémoire seulement**, pour
  limiter les abus (10 demandes d'abonnement, 60 clics par heure) ; elle n'est
  jamais écrite dans la base.
- Le service tourne sous gunicorn **sans journal des accès** (pas d'option
  `--access-logfile`) ; Caddy n'a pas de directive `log` dans `deploiement/Caddyfile`,
  et n'écrit donc pas, à notre connaissance, de journal des accès (**À VÉRIFIER**
  sur le serveur : `/etc/caddy/Caddyfile` réellement utilisé).
- Les journaux de la tâche quotidienne citent un numéro d'abonné en cas d'échec,
  jamais une adresse ; seule la commande manuelle `envoyer --a-blanc` affiche des
  adresses, à l'écran.

### 2.3 Défaut trouvé : un identifiant d'abonné peut être réattribué — **À CORRIGER**

La table `abonnes` numérote les abonnés sans mot-clé `AUTOINCREMENT` : SQLite
réutilise alors le numéro de la dernière ligne si elle est supprimée. Scénario
reproduit dans la session :

1. le dernier inscrit (n° 2) se désabonne, ou son inscription non confirmée est purgée ;
2. la personne suivante s'inscrit et reçoit le n° 2 ;
3. les liens « Gérer » et « Se désabonner » des anciennes lettres de la première
   personne sont **valables pour la nouvelle** : la première personne peut voir
   l'adresse et les réglages de la nouvelle, et la désabonner.

Les liens sont signés à partir du seul numéro : c'est la réutilisation du numéro
qui pose problème.

Correction proposée, sans casser les liens déjà envoyés : recréer la table avec
`AUTOINCREMENT` au prochain démarrage (migration automatique, données copiées à
l'identique), pour que SQLite ne réutilise plus jamais un numéro. Limite : on ne
peut pas savoir si une réattribution a déjà eu lieu sur le serveur.

### 2.4 Autres constats

- **Liens de gestion sans date d'expiration.** Une lettre transférée à un tiers
  lui donne accès à la page de gestion (adresse affichée, désabonnement). C'est
  l'usage courant des lettres d'information ; risque faible, à mentionner si
  l'on veut être complet.
- **Chiffrement des copies** : AES-256-CBC protège la confidentialité, pas
  l'intégrité (une copie altérée ne serait pas détectée avant son déchiffrement).
  Suffisant pour l'usage ; à noter.

---

## 3. Écarts entre la page Confidentialité et la réalité

1. **Le prestataire d'envoi n'est pas nommé.** La page dit « un prestataire
   d'envoi d'e-mails » : nommer Scaleway (et l'hébergeur) est plus transparent.
2. **Les dates conservées ne sont pas citées** (inscription, confirmation,
   dernier envoi). Elles sont nécessaires (preuve du consentement, envois) ;
   ajouter une phrase.
3. **Durée de conservation chez le prestataire d'envoi** : Scaleway conserve
   probablement des journaux d'envoi (destinataire, date) pendant un certain
   temps — durée **À VÉRIFIER** dans sa documentation.

---

## 4. Points juridiques À VÉRIFIER

1. **Thèmes mis en avant (article 9).** Les thèmes (« Environnement et
   transports », « Défense »…) disent un centre d'intérêt plutôt qu'une opinion
   politique ; suivre un député ne dit pas non plus qu'on le soutient. Mais un
   juriste pourrait y voir des données « révélant des opinions politiques ». Si
   c'est le cas : consentement explicite (case dédiée, mention claire), déjà
   presque en place puisque les thèmes sont facultatifs et choisis activement.
2. **Analyse d'impact (AIPD).** Probablement pas obligatoire (pas de traitement
   à grande échelle de données sensibles, pas de profilage) — à confirmer, surtout
   si le point 1 conclut à des données sensibles.
3. **Contrat de sous-traitance avec Scaleway** (article 28) : en principe intégré
   à ses conditions générales ; vérifier qu'il couvre les trois services utilisés.
4. **Pilote auprès des députés (6.1)** : traitement distinct (adresses
   professionnelles publiées par l'Assemblée, prospection) ; à cadrer à part.

---

## 5. Actions proposées

| # | Action | Type | Statut |
|---|---|---|---|
| 1 | Empêcher la réattribution des numéros d'abonnés (2.3) | Code | FAIT (01/12/2026 : table recréée avec AUTOINCREMENT au premier démarrage) |
| 2 | Nommer Scaleway et citer les dates conservées dans la page Confidentialité (3.1, 3.2) | Texte | FAIT (01/12/2026) |
| 3 | Commande pour traiter une demande d'accès ou d'effacement à partir d'une adresse (`python3 -m lettre abonne ADRESSE`, affichage ou effacement), au lieu d'une requête SQL à la main | Code | FAIT (01/12/2026, voir `deploiement/README.md`) |
| 4 | Conserver ce registre (section 1) et le relire une fois par an | Document | FAIT (ce fichier) |
| 5 | Vérifier la configuration réelle de Caddy, la région des services Scaleway et la durée des journaux d'envoi | Éditeur | À FAIRE |
| 6 | Faire relire les points de la section 4 par un juriste | Éditeur | À FAIRE |
