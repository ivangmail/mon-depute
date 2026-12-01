"""Ligne de commande de la lettre.

    python -m lettre servir             lance le service web (essais locaux)
    python -m lettre envoyer            envoie les lettres dues
    python -m lettre envoyer --a-blanc  montre ce qui partirait, sans rien envoyer
    python -m lettre purger             efface les inscriptions non confirmées
    python -m lettre sauvegarder DOSSIER  copie datée de la base des abonnés, envoyée
                                          chiffrée hors du serveur si MD_S3_ESPACE est défini
    python -m lettre sauvegardes        liste les copies hors du serveur
    python -m lettre restaurer FICHIER  écrit dans FICHIER la base de la copie la plus récente
    python -m lettre libelles           textes à venir sans intitulé en langage courant ;
                                        --notifier : le lundi, point de la semaine à l'éditeur
                                        (bilan des abonnements, intitulés à décider)
    python -m lettre abonne ADRESSE     demande d'accès d'un abonné : tout ce qui est
                                        conservé pour cette adresse ; --effacer : l'efface
    python -m lettre controler --site DOSSIER  contrôles quotidiens (collecte, données,
                                        site, services, code, disque) ; --notifier :
                                        e-mail à l'éditeur s'il y a une alerte

La configuration vient des variables d'environnement MD_* (voir lettre/config.py).
"""

import argparse
import datetime
import os
import sqlite3
import sys

from collecte import base as base_donnees, controles, libelles, rattachements

from . import abonnes, config as configuration, courriel, envoi, sauvegarde
from .stockage import ErreurStockage
from .application import Application


def envoyer(cfg, a_blanc=False, instant=None, journal=print):
    """Envoie les lettres dues. Renvoie (envoyées, sans activité, sièges vacants, échecs)."""
    app = Application(cfg)
    donnees = sqlite3.connect(f"file:{cfg.donnees}?mode=ro", uri=True)
    donnees.row_factory = sqlite3.Row
    db = abonnes.ouvrir(cfg.abonnes)
    envoyees = vides = vacants = echecs = 0
    allegees = {}  # mise en page réduite (lettre trop lourde) : nombre par niveau
    cache = {}
    try:
        for abonne, debut, fin in abonnes.dus(db, instant):
            try:
                resultat, sujet = envoi.envoyer_lettre(
                    cfg, app.liens(abonne["id"]), donnees, db, abonne, debut, fin,
                    a_blanc=a_blanc, cache=cache)
            except Exception as erreur:  # un échec n'empêche pas les autres envois
                echecs += 1
                journal(f"ÉCHEC pour l'abonné n° {abonne['id']} : "
                        f"{type(erreur).__name__} : {erreur}")
                continue
            if resultat == "vacant":
                vacants += 1
            elif resultat == "vide":
                vides += 1
            else:
                envoyees += 1
                if resultat.startswith("envoyee allegee"):
                    allegees[resultat] = allegees.get(resultat, 0) + 1
                if a_blanc:
                    journal(f"[à blanc] {abonne['email']} : {sujet}")
    finally:
        db.close()
        donnees.close()
    journal(f"{envoyees} lettres envoyées, {vides} sans activité, "
            f"{vacants} sièges vacants, {echecs} échecs")
    for niveau, n in sorted(allegees.items()):
        journal(f"dont {n} trop lourdes, envoyées en mise en page "
                f"« {niveau[niveau.find('(') + 1:-1]} » (limite : TAILLE_HTML_MAX)")
    return envoyees, vides, vacants, echecs


def sauvegarder(cfg, dossier, depot=None, journal=print):
    """Copie locale datée, puis copie chiffrée hors du serveur si elle est
    configurée. En cas d'échec de cette dernière, prévient l'éditeur par e-mail
    et renvoie 1 ; la copie locale, elle, est faite dans tous les cas."""
    abonnes.ouvrir(cfg.abonnes).close()  # crée la base si elle n'existe pas encore
    chemin = abonnes.sauvegarder(cfg.abonnes, dossier)
    journal(chemin)
    depot = depot or sauvegarde.depot(cfg)
    if depot is None:
        return 0
    try:
        cle = sauvegarde.envoyer(chemin, depot, cfg.sauvegarde_phrase)
    except (sauvegarde.EchecSauvegarde, ErreurStockage) as erreur:
        message = f"La copie hors serveur de la base des abonnés a échoué : {erreur}"
        journal(message)
        if cfg.contact:
            try:
                courriel.envoyer(cfg, courriel.construire(
                    cfg, cfg.contact, "Mon député : échec de la sauvegarde hors serveur",
                    message + "\n\nLa copie locale du jour a bien été faite : " + chemin
                    + "\nLes envois de lettres continuent normalement."))
            except Exception as autre:  # l'alerte ne doit pas masquer l'échec initial
                journal(f"L'e-mail d'alerte n'a pas pu partir : {type(autre).__name__} : {autre}")
        return 1
    journal(f"Copie chiffrée déposée hors du serveur : {cfg.s3_espace}/{cle}")
    return 0


JOUR_NOTIFICATION = 0  # lundi : deux jours avant l'envoi des lettres hebdomadaires


def _plages(numeros):
    """[10063, 10064, 10065, 10070] -> « 10063 à 10065, 10070 »."""
    morceaux, debut = [], None
    for i, n in enumerate(numeros):
        if debut is None:
            debut = n
        if i + 1 == len(numeros) or numeros[i + 1] != n + 1:
            morceaux.append(str(n) if n == debut else f"{debut} à {n}")
            debut = None
    return ", ".join(morceaux)


DEPOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def abonne(cfg, adresse, effacer=False, journal=print):
    """Demande d'accès ou d'effacement (RGPD, articles 15 et 17) : affiche tout ce
    que la base conserve pour cette adresse et, avec effacer, l'efface comme un
    désabonnement. Renvoie le nombre d'abonnements trouvés."""
    db = abonnes.ouvrir(cfg.abonnes)
    try:
        lignes = db.execute("SELECT * FROM abonnes WHERE lower(email) = lower(?) ORDER BY id",
                            ((adresse or "").strip(),)).fetchall()
        if not lignes:
            journal("Aucun abonnement pour cette adresse.")
            return 0
        for l in lignes:
            journal(f"Abonnement n° {l['id']} : circonscription {l['num_circo']} du "
                    f"département {l['num_departement']}, {l['frequence']}, statut {l['statut']}")
            journal(f"  adresse : {l['email']}")
            journal(f"  thèmes mis en avant : {', '.join(abonnes.themes_de(l) or []) or 'aucun'}")
            journal(f"  inscription : {l['cree_le']} ; confirmation : {l['confirme_le'] or '—'} ;"
                    f" fin de la dernière période envoyée : {l['dernier_envoi'] or '—'} ;"
                    f" dernier e-mail de service : {l['dernier_courriel_le'] or '—'}")
        if effacer:
            for l in lignes:
                abonnes.supprimer(db, l["id"])
            journal(f"{len(lignes)} abonnement(s) effacé(s). L'adresse disparaît des copies de "
                    "sauvegarde au plus tard 14 jours après.")
        return len(lignes)
    finally:
        db.close()


def controler(cfg, site, notifier=False, maintenant=None, lecteur=controles.lire,
              executer=None, journal=print):
    """Contrôles quotidiens (collecte.controles). Lancé par systemd après la tâche
    quotidienne, même en cas d'échec (ExecStopPost) : SERVICE_RESULT dit alors
    comment elle s'est terminée. Avec notifier, prévient l'éditeur par e-mail
    s'il y a au moins une alerte. Renvoie le nombre d'alertes."""
    import subprocess
    maintenant = maintenant or datetime.datetime.now(datetime.timezone.utc)
    aujourdhui = maintenant.date().isoformat()
    alertes = controles.tache(os.environ.get("SERVICE_RESULT"), os.environ.get("EXIT_STATUS"))
    db = base_donnees.ouvrir(cfg.donnees, journal=journal)
    try:
        db.executescript(controles.TABLES)
        with db:
            alertes += controles.sources(db, maintenant) + controles.volumes(db, aujourdhui)
        alertes += controles.site(site, maintenant) + controles.services(cfg.site_url, lecteur)
        alertes_code, infos = controles.code(DEPOT, executer or subprocess.run)
        alertes += alertes_code + controles.espace(os.path.dirname(os.path.abspath(cfg.donnees)))
        with db:
            controles.noter(db, aujourdhui, alertes)
    finally:
        db.close()
    for a in alertes:
        journal(f"ALERTE : {a}")
    for i in infos:
        journal(i)
    journal(f"Contrôles : {len(alertes)} alerte{'s' if len(alertes) > 1 else ''}")
    if notifier and alertes and cfg.contact:
        n = len(alertes)
        lignes = ["Bonjour,", "", f"Les contrôles quotidiens du {controles.jour_fr(aujourdhui)} "
                  f"signalent {n} alerte{'s' if n > 1 else ''} :", ""]
        lignes += [f"- {a}" for a in alertes] + [""] + infos + ([""] if infos else [])
        lignes += ["Pour diagnostiquer, demandez à Claude en lui collant ce message, ou "
                   "consultez sur le serveur : journalctl -u mon-depute-quotidien --since today"]
        sujet = f"Mon député : {n} alerte{'s' if n > 1 else ''} des contrôles quotidiens"
        courriel.envoyer(cfg, courriel.construire(cfg, cfg.contact, sujet, "\n".join(lignes)))
        journal(f"Alertes envoyées à l'éditeur ({cfg.contact})")
    return len(alertes)


def signaler_libelles(cfg, aujourdhui=None, notifier=False, journal=print):
    """Liste dans le journal les textes qui vont apparaître dans les lettres sans
    décision sur leur intitulé. Avec notifier, le lundi, envoie à l'éditeur
    (MD_CONTACT) le point de la semaine : bilan des abonnements, en nombres
    seulement, et intitulés à décider s'il y en a. Renvoie le nombre de textes
    en attente d'une décision."""
    aujourdhui = aujourdhui or datetime.date.today().isoformat()
    donnees = sqlite3.connect(f"file:{cfg.donnees}?mode=ro", uri=True)
    try:
        sans, proposes = libelles.a_faire(donnees, aujourdhui)
        douteux = rattachements.suspects(donnees, aujourdhui)
        semaine = (datetime.date.fromisoformat(aujourdhui)
                   - datetime.timedelta(days=7)).isoformat()
        alertes = controles.depuis(donnees, semaine)
    finally:
        donnees.close()
    for g in douteux:
        journal(f"Rattachement douteux : scrutins {_plages(g['numeros'])} du {g['date']}"
                f" rattachés à {g['dossier_uid']}")
    for uid, titre in sans:
        journal(f"Sans intitulé en langage courant : {uid} · {titre}")
    for uid, titre in proposes:
        journal(f"Intitulé proposé, pas encore validé : {uid} · {titre}")
    journal(f"{len(sans)} textes sans intitulé, {len(proposes)} intitulés à valider")
    lundi = datetime.date.fromisoformat(aujourdhui).weekday() == JOUR_NOTIFICATION
    if notifier and lundi and cfg.contact:
        db = abonnes.ouvrir(cfg.abonnes)
        try:
            instant = datetime.datetime.combine(datetime.date.fromisoformat(aujourdhui),
                                                datetime.time(12),
                                                tzinfo=datetime.timezone.utc)
            b = abonnes.bilan(db, instant)
        finally:
            db.close()
        frequences = ", ".join(f"{n} {f}" for f, n in sorted(b["par_frequence"].items()))
        lignes = ["Bonjour,", "", "Voici le point de la semaine.", "",
                  "ABONNEMENTS (nombres seulement, aucune adresse)",
                  f"- Abonnés actifs : {b['actifs']}" + (f" ({frequences})" if frequences else ""),
                  f"- Dont ayant mis des thèmes en avant : {b['themes_choisis']}",
                  f"- Inscriptions en attente de confirmation : {b['en_attente']}",
                  f"- Ces {b['jours']} derniers jours : {b['inscription']} inscriptions, "
                  f"{b['confirmation']} confirmations, {b['desabonnement']} désabonnements", ""]
        if sans or proposes:
            lignes += ["INTITULÉS À DÉCIDER AVANT MERCREDI",
                       "Ces textes vont apparaître dans les lettres de cette semaine, votés "
                       "depuis deux semaines ou inscrits à l'ordre du jour, sans intitulé "
                       "validé :", ""]
            if sans:
                lignes += ["Sans intitulé en langage courant :"]
                lignes += [f"- {titre} ({uid})" for uid, titre in sans] + [""]
            if proposes:
                lignes += ["Intitulés proposés, en attente de votre validation :"]
                lignes += [f"- {titre} ({uid})" for uid, titre in proposes] + [""]
            lignes += ["Pour en obtenir, demandez à Claude : « propose les libellés des "
                       "nouveaux textes ». Un texte dont le titre est déjà clair peut être "
                       "marqué « titre officiel ». En attendant, les lettres affichent le titre "
                       "officiel : rien n'est publié sans votre validation.", ""]
        else:
            lignes += ["INTITULÉS : rien à décider cette semaine.", ""]
        if douteux:
            lignes += ["RATTACHEMENTS À VÉRIFIER",
                       "Le titre de ces scrutins n'a presque aucun mot en commun avec celui du "
                       "dossier auquel les données de l'Assemblée les rattachent. Si c'est une "
                       "erreur, la lettre affiche l'intitulé et le thème d'un autre texte.", ""]
            for g in douteux:
                jour = datetime.date.fromisoformat(g["date"]).strftime("%d/%m/%Y")
                lignes += [f"- Scrutins {_plages(g['numeros'])} du {jour}, rattachés à "
                           f"« {g['titre_dossier']} » ({g['dossier_uid']})",
                           f"  Exemple : {g['exemple']}",
                           f"  Page officielle : https://www.assemblee-nationale.fr/dyn/17/"
                           f"scrutins/{g['numeros'][-1]}"]
            lignes += ["", "Pour corriger, ou noter qu'un rattachement est juste, demandez à "
                       "Claude : « vérifie les rattachements signalés ».", ""]
        if alertes:
            lignes += ["CONTRÔLES AUTOMATIQUES : alertes des 7 derniers jours"]
            lignes += [f"- {controles.jour_fr(a[0])} : {a[1]}" for a in alertes] + [""]
        else:
            lignes += ["CONTRÔLES AUTOMATIQUES : aucune alerte ces 7 derniers jours.", ""]
        lignes += ["Les lettres hebdomadaires partent mercredi."]
        en_attente = len(sans) + len(proposes)
        pluriel = lambda n, mot: f"{n} {mot}{'s' if n > 1 else ''}"
        details = ([pluriel(en_attente, "intitulé") + " à décider"] if en_attente else []) + (
            [pluriel(len(douteux), "rattachement") + " à vérifier"] if douteux else [])
        sujet = "Mon député : point du lundi" + (", " + ", ".join(details) if details else "")
        courriel.envoyer(cfg, courriel.construire(cfg, cfg.contact, sujet, "\n".join(lignes)))
        journal(f"Point du lundi envoyé à l'éditeur ({cfg.contact})")
    return len(sans) + len(proposes)


def main():
    parseur = argparse.ArgumentParser(prog="lettre", description=__doc__,
                                      formatter_class=argparse.RawDescriptionHelpFormatter)
    commandes = parseur.add_subparsers(dest="commande", required=True)
    p = commandes.add_parser("servir", help="lance le service web pour des essais locaux")
    p.add_argument("--port", type=int, default=8766)
    p = commandes.add_parser("envoyer", help="envoie les lettres dues")
    p.add_argument("--a-blanc", action="store_true")
    commandes.add_parser("purger", help="efface les inscriptions non confirmées")
    p = commandes.add_parser("sauvegarder", help="copie datée de la base des abonnés")
    p.add_argument("dossier")
    commandes.add_parser("sauvegardes", help="liste les copies hors du serveur")
    p = commandes.add_parser("restaurer",
                             help="écrit dans un fichier la base contenue dans une copie distante")
    p.add_argument("fichier", help="fichier à créer (jamais écrasé)")
    p.add_argument("--copie", help="clé de la copie (par défaut la plus récente)")
    p = commandes.add_parser("libelles",
                             help="textes à venir sans intitulé en langage courant")
    p.add_argument("--notifier", action="store_true",
                   help="le lundi, prévient l'éditeur par e-mail s'il y en a")
    p = commandes.add_parser("abonne", help="demande d'accès ou d'effacement d'un abonné")
    p.add_argument("adresse")
    p.add_argument("--effacer", action="store_true", help="efface tout ce qui concerne l'adresse")
    p = commandes.add_parser("controler", help="contrôles quotidiens")
    p.add_argument("--site", required=True, help="dossier du site généré")
    p.add_argument("--notifier", action="store_true",
                   help="prévient l'éditeur par e-mail s'il y a une alerte")
    args = parseur.parse_args()
    try:
        cfg = configuration.depuis_environnement()
    except configuration.ConfigurationInvalide as erreur:
        print(f"Configuration invalide : {erreur}", file=sys.stderr)
        return 2
    if args.commande == "servir":
        from wsgiref.simple_server import make_server
        print(f"Service de la lettre sur http://127.0.0.1:{args.port} (essais uniquement)")
        make_server("127.0.0.1", args.port, Application(cfg)).serve_forever()
    elif args.commande == "envoyer":
        return 1 if envoyer(cfg, args.a_blanc)[3] else 0
    elif args.commande == "sauvegarder":
        return sauvegarder(cfg, args.dossier)
    elif args.commande == "libelles":
        signaler_libelles(cfg, notifier=args.notifier)
    elif args.commande == "abonne":
        abonne(cfg, args.adresse, args.effacer)
    elif args.commande == "controler":
        controler(cfg, args.site, notifier=args.notifier)
    elif args.commande in ("sauvegardes", "restaurer"):
        depot = sauvegarde.depot(cfg)
        if depot is None:
            print("Aucune sauvegarde hors serveur configurée (MD_S3_ESPACE).", file=sys.stderr)
            return 2
        try:
            if args.commande == "sauvegardes":
                for cle, taille, date in depot.lister(sauvegarde.PREFIXE):
                    print(f"{date}  {taille:>9} octets  {cle}")
            else:
                cle, nombre = sauvegarde.restaurer(depot, cfg.sauvegarde_phrase, args.fichier,
                                                   args.copie)
                print(f"{args.fichier} : {nombre} abonnés, restaurés depuis {cle}")
        except (sauvegarde.EchecSauvegarde, ErreurStockage) as erreur:
            print(f"Échec : {erreur}", file=sys.stderr)
            return 1
    elif args.commande == "purger":
        db = abonnes.ouvrir(cfg.abonnes)
        print(f"{abonnes.purger(db)} inscriptions non confirmées effacées")
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
