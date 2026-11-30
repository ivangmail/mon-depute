"""Nombre d'abonnés par circonscription, publié sur les fiches.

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
