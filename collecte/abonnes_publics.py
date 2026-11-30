"""Nombre d'abonnés par circonscription et nombre de clics « Écrire » ou
« L'interroger », publiés sur les fiches et sur la page Statistiques.

Lecture seule de la base des abonnés (MD_ABONNES) : seuls des nombres par
circonscription en sortent, jamais une adresse. En dessous de SEUIL, le site écrit
« moins de 5 », pour qu'un petit nombre ne permette pas de deviner qui est abonné.
Décision de l'éditeur du 30/11/2026.
"""

import os
import sqlite3

SEUIL = 5


def cle(departement, circo):
    return (str(departement or "").upper(), str(int(circo)) if str(circo or "").isdigit()
            else str(circo or ""))


def par_circonscription(chemin):
    """{(département, circonscription): nombre d'abonnés actifs}, ou None si la base
    n'existe pas ou ne peut pas être lue."""
    if not chemin or not os.path.exists(chemin):
        return None
    try:
        db = sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)
        try:
            lignes = db.execute("SELECT num_departement, num_circo, count(*) FROM abonnes"
                                " WHERE statut = 'actif' GROUP BY 1, 2").fetchall()
        finally:
            db.close()
    except sqlite3.Error:
        return None
    comptes = {}
    for departement, circo, n in lignes:
        comptes[cle(departement, circo)] = comptes.get(cle(departement, circo), 0) + n
    return comptes


def phrase(n, moyenne):
    """Phrase de la fiche ; « moins de 5 » sous le seuil."""
    if n >= SEUIL:
        qui = f"{n} personnes suivent"
    else:
        qui = f"Moins de {SEUIL} personnes suivent"
    if moyenne < 1:  # « en moyenne, 0 » serait trompeur
        return f"{qui} son activité par e-mail (en moyenne, moins d’un par député en exercice)."
    moyenne_txt = f"{moyenne:.1f}".replace(".", ",").removesuffix(",0")
    return (f"{qui} son activité par e-mail (en moyenne, {moyenne_txt} par député"
            " en exercice).")


def clics(chemin):
    """Clics comptés par le service de la lettre (table clics) : dict avec
    par_depute {acteur: n}, par_scrutin {numéro: n}, par_origine {origine: n},
    total et debut (premier jour, AAAA-MM-JJ). None si rien n'est lisible."""
    if not chemin or not os.path.exists(chemin):
        return None
    try:
        db = sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)
        try:
            lignes = db.execute("SELECT jour, depute, scrutin, origine, nombre FROM clics"
                                ).fetchall()
        finally:
            db.close()
    except sqlite3.Error:  # base antérieure au comptage des clics
        return None
    resultat = {"par_depute": {}, "par_scrutin": {}, "par_origine": {}, "total": 0,
                "debut": min((l[0] for l in lignes), default=None)}
    for jour, depute, scrutin, origine, n in lignes:
        resultat["total"] += n
        resultat["par_depute"][depute] = resultat["par_depute"].get(depute, 0) + n
        if scrutin:
            resultat["par_scrutin"][scrutin] = resultat["par_scrutin"].get(scrutin, 0) + n
        resultat["par_origine"][origine] = resultat["par_origine"].get(origine, 0) + n
    return resultat


def nombre(n):
    """« 12 », ou « moins de 5 » sous le seuil."""
    return str(n) if n >= SEUIL else f"moins de {SEUIL}"


def moyenne_texte(moyenne):
    if moyenne < 1:
        return "moins d’un"
    return f"{moyenne:.1f}".replace(".", ",").removesuffix(",0")


def phrase_clics(n, moyenne, debut):
    """Phrase du bloc « Lui écrire » de la fiche."""
    from .portrait import jour
    quantite = nombre(n)
    return (f"{quantite[0].upper() + quantite[1:]} clics pour lui écrire depuis le"
            f" {jour(debut)} (en moyenne, {moyenne_texte(moyenne)} par député en exercice)."
            " Un clic ne prouve pas qu’un message est parti.")
