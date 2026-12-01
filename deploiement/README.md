# Déploiement sur un serveur

Ces fichiers décrivent l'installation sur un serveur Debian ou Ubuntu : le
site statique, le service de la lettre et la mise à jour quotidienne sur une
même machine, derrière Caddy.

Ce guide a été déroulé une fois, le 12/11/2026, sur une Instance Scaleway
STARDUST1-S (Debian 13, 1 Go de mémoire), avec le domaine et l'envoi d'e-mails
chez Scaleway : site en HTTPS, abonnement et e-mail de confirmation vérifiés.
Sur un autre hébergeur ou un autre système, des ajustements restent possibles.

## Ce qu'il faut avoir

- un serveur, même le plus petit : la mise à jour quotidienne complète a été
  mesurée à 145 Mo de mémoire au maximum, un peu plus de 2 minutes sur 4 cœurs
  et environ 2 Go de disque (1 Go de mémoire et 10 Go de disque suffisent) ;
- un nom de domaine dont l'enregistrement A pointe vers le serveur ;
- un compte chez un prestataire d'envoi d'e-mails, avec le domaine vérifié
  (enregistrements SPF, DKIM et DMARC fournis par le prestataire) et des
  identifiants SMTP.

## Étapes

Les commandes sont à lancer en tant que `root`.

```bash
apt install -y python3 gunicorn caddy git
useradd --system --home /srv/mon-depute --create-home --shell /usr/sbin/nologin mondepute
runuser -u mondepute -- git clone https://github.com/ivangmail/mon-depute /srv/mon-depute/code
runuser -u mondepute -- mkdir /srv/mon-depute/donnees /srv/mon-depute/site
```

Le serveur web doit pouvoir lire le site, mais pas la base des abonnés :

```bash
chmod 755 /srv/mon-depute
chmod 700 /srv/mon-depute/donnees
```

Configuration, à remplir (secret, domaine, identifiants SMTP) :

```bash
install -m 600 -o mondepute /srv/mon-depute/code/deploiement/mon-depute.env.exemple /etc/mon-depute.env
nano /etc/mon-depute.env
```

Services, depuis `/srv/mon-depute/code`, après avoir mis le nom de domaine
dans `deploiement/Caddyfile` :

```bash
cp deploiement/mon-depute-*.service deploiement/mon-depute-quotidien.timer /etc/systemd/system/
cp deploiement/Caddyfile /etc/caddy/Caddyfile
systemctl daemon-reload
systemctl start mon-depute-quotidien.service
systemctl enable --now mon-depute-lettre.service mon-depute-quotidien.timer
systemctl reload caddy
```

La première collecte prend une dizaine de minutes sur un serveur à un cœur.

La mise à jour quotidienne ne régénère le site que si les données ont changé.
Après une modification de `/etc/mon-depute.env` (adresse du site, par exemple),
le régénérer à la main :

```bash
runuser -u mondepute -- bash -c 'set -a; . /etc/mon-depute.env; cd /srv/mon-depute/code; python3 -m collecte --donnees /srv/mon-depute/donnees --site /srv/mon-depute/site site'
```

## Envoi d'e-mails avec Scaleway Transactional Email

Dans `/etc/mon-depute.env` : hôte `smtp.tem.scaleway.com`, port `2465` (les
ports 25, 465 et 587 sont bloqués par défaut sur les Instances Scaleway),
utilisateur = identifiant du projet, mot de passe = clé secrète d'une clé d'API
autorisée pour Transactional Email. Une erreur `535 Invalid credentials` dans
`journalctl -u mon-depute-lettre.service` signale un identifiant ou une clé
erronés ; la connexion elle-même fonctionne alors.

Tant que le domaine n'est pas prêt, on peut tout essayer sans rien envoyer :
remplacer les variables `MD_SMTP_*` par `MD_DOSSIER_COURRIELS=/srv/mon-depute/donnees/courriels`,
les e-mails y sont écrits sous forme de fichiers.

## Vérifier

- `https://<domaine>/` affiche le site, et une fiche de député montre le
  formulaire « Suivre son activité par e-mail » ;
- `https://<domaine>/api/sante` répond `{"etat": "ok"}` ;
- s'abonner avec sa propre adresse, confirmer, relancer
  `systemctl start mon-depute-quotidien.service` et vérifier la réception.

Pour voir ce qui partirait sans rien envoyer :

```bash
runuser -u mondepute -- bash -c 'set -a; . /etc/mon-depute.env; cd /srv/mon-depute/code; python3 -m lettre envoyer --a-blanc'
```

## Demande d'un abonné (accès, effacement)

Pour répondre à une personne qui demande ce que le site conserve sur elle, ou son
effacement (RGPD, articles 15 et 17), sans requête SQL à la main :

```bash
runuser -u mondepute -- bash -c 'set -a; . /etc/mon-depute.env; cd /srv/mon-depute/code; python3 -m lettre abonne adresse@exemple.fr'
```

Ajouter `--effacer` à la fin de la commande Python pour tout effacer ; l'adresse
disparaît des copies de sauvegarde au plus tard 14 jours après.

## Contrôles quotidiens

Après la tâche quotidienne, même si une de ses étapes a échoué, systemd lance
`python3 -m lettre controler` (`ExecStopPost` du service). Il vérifie :

- que la tâche s'est bien terminée ;
- que chaque fichier de l'Assemblée a changé depuis moins de 3 jours et a bien
  été chargé ;
- que le nombre de députés en exercice est vraisemblable et qu'aucune table n'a
  perdu de lignes depuis la veille ;
- que le site a été régénéré depuis moins de 30 heures et que son plan existe ;
- que le site, `/api/sante`, le géocodage de l'IGN et l'API des communes
  répondent ;
- que le code n'a pas été modifié sur le serveur (il signale aussi un retard sur
  le dépôt, à titre d'information) ;
- qu'il reste au moins 10 % d'espace disque.

En cas d'alerte, l'éditeur (`MD_CONTACT`) reçoit un e-mail le jour même ; le
point du lundi reprend les alertes de la semaine. Pour lancer les contrôles à la
main, sans e-mail :

```bash
runuser -u mondepute -- bash -c 'set -a; . /etc/mon-depute.env; cd /srv/mon-depute/code; python3 -m lettre controler --site /srv/mon-depute/site'
```

## Intitulés en langage courant

Les textes qui vont apparaître dans les lettres (votés depuis deux semaines ou
inscrits à l'ordre du jour) sans décision dans `collecte/libelles_textes.csv`
sont listés chaque jour dans le journal de la tâche quotidienne. Le lundi,
l'adresse `MD_CONTACT` reçoit la liste par e-mail s'il y en a. Pour la voir à
tout moment :

```bash
runuser -u mondepute -- bash -c 'set -a; . /etc/mon-depute.env; cd /srv/mon-depute/code; python3 -m lettre libelles'
```

## Sauvegarde

Le seul fichier à sauvegarder est `/srv/mon-depute/donnees/abonnes.sqlite`,
qui contient des adresses e-mail. Tout le reste se reconstruit à partir des
données de l'Assemblée.

La tâche quotidienne en écrit une copie datée et compressée dans
`/srv/mon-depute/donnees/sauvegardes`, et garde les 14 dernières. Cette copie
protège d'une erreur de manipulation ou d'une base abîmée, pas de la perte du
serveur.

### Copie hors du serveur

Si `MD_S3_ESPACE` est renseigné, la même copie est aussi chiffrée (openssl,
AES-256, clé dérivée de `MD_SAUVEGARDE_PHRASE`) et déposée dans un espace
Scaleway Object Storage, sous `abonnes/`. Elle est relue et déchiffrée pour
vérification, puis seules les 14 dernières sont gardées. En cas d'échec,
l'adresse `MD_CONTACT` reçoit un e-mail ; la collecte et les envois continuent.

Mise en place :

1. Console Scaleway, Object Storage : créer un espace (bucket) **privé**, dans
   une autre région que le serveur (par exemple Paris, `fr-par`).
2. IAM : créer une application dédiée, avec une politique limitée au projet
   et aux ensembles de permissions `ObjectStorageObjectsRead`,
   `ObjectStorageObjectsWrite` et `ObjectStorageObjectsDelete`. Lui générer une
   clé d'API, avec ce projet comme projet par défaut pour Object Storage.
3. Générer la phrase secrète, la ranger dans un gestionnaire de mots de passe,
   puis renseigner les variables `MD_S3_*` et `MD_SAUVEGARDE_PHRASE` dans
   `/etc/mon-depute.env`.
4. Essayer, puis vérifier qu'une copie se restaure :

```bash
runuser -u mondepute -- bash -c 'set -a; . /etc/mon-depute.env; cd /srv/mon-depute/code; python3 -m lettre sauvegarder /srv/mon-depute/donnees/sauvegardes && python3 -m lettre sauvegardes && python3 -m lettre restaurer /tmp/essai-restauration.sqlite'
rm /tmp/essai-restauration.sqlite
```

Pour restaurer depuis l'espace de stockage (serveur perdu, ou copie locale
abîmée), sur un serveur réinstallé avec le même `/etc/mon-depute.env`, service
arrêté. La commande refuse d'écraser un fichier : mettre d'abord de côté une
éventuelle base existante.

```bash
systemctl stop mon-depute-lettre.service
mv /srv/mon-depute/donnees/abonnes.sqlite /srv/mon-depute/donnees/abonnes.sqlite.ancienne
runuser -u mondepute -- bash -c 'set -a; . /etc/mon-depute.env; cd /srv/mon-depute/code; python3 -m lettre restaurer /srv/mon-depute/donnees/abonnes.sqlite'
systemctl start mon-depute-lettre.service
```

Sans ce code, une copie téléchargée depuis la console se déchiffre avec
openssl seul (la phrase secrète est demandée) :

```bash
openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -in abonnes-AAAAMMJJ-HHMMSS.sqlite.gz.enc -out abonnes.sqlite.gz
```

### Restaurer une copie locale

Service arrêté :

```bash
systemctl stop mon-depute-lettre.service
gunzip -c /srv/mon-depute/donnees/sauvegardes/abonnes-AAAAMMJJ-HHMMSS.sqlite.gz > /srv/mon-depute/donnees/abonnes.sqlite
chown mondepute /srv/mon-depute/donnees/abonnes.sqlite
systemctl start mon-depute-lettre.service
```

Une fois le serveur en service, la publication sur GitHub Pages devient
inutile : désactiver la tâche planifiée du dépôt, ou la garder comme miroir
sans formulaire d'abonnement.
