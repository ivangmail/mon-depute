"""Surnoms des textes (« loi Duplomb »), relus par l'éditeur du site.

Les surnoms ne figurent pas dans les données officielles : surnoms_textes.csv
associe un surnom en usage au dossier législatif qu'il désigne. Comme les
intitulés (libelles.py), seuls les surnoms marqués « validé » servent : ils sont
affichés sur la page du texte et pris en compte par la recherche de textes. Un
surnom « proposé » n'est jamais publié sans relecture. Un texte peut avoir
plusieurs surnoms (une ligne chacun).
"""

import csv
import os
import re

FICHIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "surnoms_textes.csv")
STATUTS = ("proposé", "validé")
DOSSIER = re.compile(r"^DL[A-Z0-9]+$")
LONGUEUR_MAX = 60


def lire(chemin=FICHIER):
    """Toutes les lignes du fichier : [(dossier, statut, surnom)], dans l'ordre.

    Une ligne qui commence par # est un commentaire. Un statut inconnu, un
    dossier illisible, un surnom vide ou trop long sont refusés, pour qu'une
    faute de saisie ne publie rien par erreur."""
    if not os.path.exists(chemin):
        return []
    resultat = []
    with open(chemin, encoding="utf-8", newline="") as f:
        lignes = (l for l in f if l.strip() and not l.lstrip().startswith("#"))
        for ligne in csv.DictReader(lignes, delimiter=";"):
            dossier = (ligne.get("dossier") or "").strip()
            statut = (ligne.get("statut") or "").strip()
            surnom = " ".join((ligne.get("surnom") or "").split())
            if not DOSSIER.match(dossier):
                raise ValueError(f"{chemin} : dossier illisible « {dossier} »")
            if statut not in STATUTS:
                raise ValueError(f"{chemin} : statut inconnu « {statut} » pour {dossier}")
            if not surnom or len(surnom) > LONGUEUR_MAX:
                raise ValueError(f"{chemin} : surnom vide ou de plus de {LONGUEUR_MAX} "
                                 f"caractères pour {dossier}")
            resultat.append((dossier, statut, surnom))
    return resultat


def valides(chemin=FICHIER):
    """{dossier: [surnoms validés]}, dans l'ordre du fichier."""
    resultat = {}
    for dossier, statut, surnom in lire(chemin):
        if statut == "validé" and surnom not in resultat.get(dossier, []):
            resultat.setdefault(dossier, []).append(surnom)
    return resultat
