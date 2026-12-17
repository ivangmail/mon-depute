"""Contrôles quotidiens : la collecte a-t-elle tourné, les données de l'Assemblée
sont-elles fraîches et vraisemblables, le site et les services utilisés
répondent-ils, le code du serveur est-il celui du dépôt ?

Chaque contrôle renvoie des alertes (phrases en français, destinées à l'éditeur).
Aucune donnée personnelle n'est lue. Les volumes de la base sont notés chaque
jour (table controles) pour repérer une baisse anormale d'un jour à l'autre ;
les alertes sont notées (table alertes) pour le point du lundi.

L'Assemblée ne publie pas, à notre connaissance, d'empreinte signée de ses
fichiers : on ne peut pas prouver qu'un fichier n'a pas été altéré, seulement
repérer ce qui est invraisemblable (volumes en baisse, sièges hors limites).
"""

import datetime
import email.utils
import json
import os
import shutil
import subprocess
import urllib.request

SEUIL_SOURCE_JOURS = 3      # un fichier de l'Assemblée inchangé depuis plus longtemps : alerte
BAISSE_MAX = 0.01           # baisse tolérée d'un volume d'un jour à l'autre (1 %)
SIEGES, DEPUTES_MIN = 577, 550
ESPACE_MIN = 0.10           # part minimale d'espace disque libre
ANCIENNETE_SITE_HEURES = 30  # page d'accueil régénérée depuis moins longtemps
VOLUMES = ("acteurs", "deputes", "scrutins", "votes", "dossiers", "comptes_rendus",
           "interventions", "amendements", "questions", "reunions", "presences")
# Services publics appelés par la recherche d'adresse (collecte/adresse.js).
SERVICES = (
    ("géocodage de l'IGN", "https://data.geopf.fr/geocodage/search?q=8+boulevard+du+Port"
                           "+Amiens&limit=1", "features"),
    ("API des communes", "https://geo.api.gouv.fr/communes?codePostal=80000&fields=nom", None),
)
DELAI_HTTP = 20

TABLES = """
CREATE TABLE IF NOT EXISTS controles (
    jour    TEXT NOT NULL,
    mesure  TEXT NOT NULL,
    valeur  INTEGER NOT NULL,
    PRIMARY KEY (jour, mesure));
CREATE TABLE IF NOT EXISTS alertes (
    jour     TEXT NOT NULL,
    message  TEXT NOT NULL);
"""


def jour_fr(iso):
    return f"{iso[8:10]}/{iso[5:7]}/{iso[0:4]}"


def tache(resultat, code_sortie=None):
    """Résultat de la tâche quotidienne, transmis par systemd (SERVICE_RESULT)."""
    if not resultat or resultat == "success":
        return []
    return [f"La tâche quotidienne a échoué (résultat : {resultat}"
            + (f", code {code_sortie}" if code_sortie else "") + ") : collecte, site ou "
            "envoi des lettres incomplets. Voir : journalctl -u mon-depute-quotidien"]


def sources(db, maintenant):
    """Fraîcheur des fichiers de l'Assemblée et chargement effectif."""
    alertes = []
    for f in db.execute("SELECT fichier, last_modified, telecharge_le, charge_le FROM imports"):
        if f["telecharge_le"] and not f["charge_le"]:
            alertes.append(f"Le fichier {f['fichier']} a été téléchargé mais pas chargé "
                           "dans la base (échec du chargement).")
        try:
            modifie = email.utils.parsedate_to_datetime(f["last_modified"])
        except (TypeError, ValueError):
            alertes.append(f"Date de mise à jour illisible pour {f['fichier']}.")
            continue
        jours = (maintenant - modifie).days
        if jours > SEUIL_SOURCE_JOURS:
            alertes.append(f"Le fichier {f['fichier']} n'a pas changé depuis {jours} jours "
                           "sur le site de l'Assemblée (dernière version publiée le "
                           f"{modifie.strftime('%d/%m/%Y')}) : retard de l'Assemblée, rien à "
                           "corriger sur le serveur, sauf si la tâche quotidienne est aussi "
                           "signalée en échec.")
    return alertes


def volumes(db, aujourdhui):
    """Nombre de sièges vraisemblable, et aucun volume en baisse depuis la veille."""
    alertes = []
    en_exercice = db.execute("SELECT count(*) FROM deputes WHERE en_exercice = 1").fetchone()[0]
    if not DEPUTES_MIN <= en_exercice <= SIEGES:
        alertes.append(f"{en_exercice} députés en exercice dans la base : nombre "
                       f"invraisemblable (attendu entre {DEPUTES_MIN} et {SIEGES}).")
    for table in VOLUMES:
        n = db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        avant = db.execute("SELECT jour, valeur FROM controles WHERE mesure = ? AND jour < ?"
                           " ORDER BY jour DESC LIMIT 1", (table, aujourdhui)).fetchone()
        if avant and avant["valeur"] and n < avant["valeur"] * (1 - BAISSE_MAX):
            alertes.append(f"Table {table} : {n} lignes, contre {avant['valeur']} le "
                           f"{jour_fr(avant['jour'])} (baisse anormale).")
        db.execute("INSERT OR REPLACE INTO controles VALUES (?, ?, ?)", (aujourdhui, table, n))
    return alertes


def site(dossier, maintenant):
    """Le site a été régénéré récemment et son plan existe."""
    accueil = os.path.join(dossier, "index.html")
    if not os.path.exists(accueil):
        return [f"Page d'accueil absente : {accueil}."]
    alertes = []
    age = maintenant.timestamp() - os.path.getmtime(accueil)
    if age > ANCIENNETE_SITE_HEURES * 3600:
        alertes.append(f"Le site n'a pas été régénéré depuis {age / 86400:.1f} jours.")
    if not os.path.exists(os.path.join(dossier, "sitemap.xml")):
        alertes.append("Plan du site (sitemap.xml) absent : MD_SITE_URL manquante ?")
    return alertes


def lire(url, delai=DELAI_HTTP):
    requete = urllib.request.Request(url, headers={"User-Agent": "mon-depute-controles"})
    with urllib.request.urlopen(requete, timeout=delai) as reponse:
        return reponse.status, reponse.read()


def services(site_url, lecteur=lire):
    """Le site, le service de la lettre et les services publics répondent."""
    alertes = []
    verifications = list(SERVICES)
    if site_url:
        verifications = [("site", f"{site_url}/", None),
                         ("service de la lettre", f"{site_url}/api/sante", "etat")] + verifications
    for nom, url, cle in verifications:
        try:
            statut, corps = lecteur(url)
            if statut != 200:
                raise ValueError(f"code HTTP {statut}")
            if cle is not None and cle not in json.loads(corps):
                raise ValueError("réponse inattendue")
        except Exception as erreur:
            alertes.append(f"Le {nom} ne répond pas correctement ({url}) : "
                           f"{type(erreur).__name__} : {erreur}")
    return alertes


def code(depot, executer=subprocess.run):
    """Le code du serveur n'a pas été modifié sur place. Renvoie (alertes, infos) :
    un serveur en retard sur le dépôt n'est qu'une information."""
    def git(*args):
        return executer(["git", "-C", depot, *args], capture_output=True, text=True,
                        timeout=60)
    alertes, infos = [], []
    etat = git("status", "--porcelain", "--untracked-files=no")
    if etat.returncode != 0:
        return [f"Impossible de lire l'état du code ({depot}) : {etat.stderr.strip()}"], []
    if etat.stdout.strip():
        alertes.append("Des fichiers du code ont été modifiés sur le serveur : "
                       + ", ".join(l[3:] for l in etat.stdout.splitlines()))
    if git("fetch", "-q", "origin").returncode == 0:
        retard = git("rev-list", "--count", "HEAD..origin/main")
        if retard.returncode == 0 and retard.stdout.strip() not in ("", "0"):
            infos.append(f"Le serveur a {retard.stdout.strip()} modification(s) de retard sur "
                         "le dépôt : mise à jour à faire quand vous le souhaitez.")
    return alertes, infos


def espace(chemin):
    total, _, libre = shutil.disk_usage(chemin)
    if total and libre / total < ESPACE_MIN:
        return [f"Espace disque presque plein : {libre / 1e9:.1f} Go libres sur "
                f"{total / 1e9:.1f} Go."]
    return []


def noter(db, aujourdhui, alertes):
    db.executemany("INSERT INTO alertes VALUES (?, ?)", [(aujourdhui, a) for a in alertes])


def depuis(db, jour):
    """Alertes notées depuis ce jour (inclus), pour le point du lundi."""
    try:
        return db.execute("SELECT jour, message FROM alertes WHERE jour >= ? ORDER BY jour",
                          (jour,)).fetchall()
    except Exception:  # base antérieure aux contrôles : aucune alerte notée
        return []
