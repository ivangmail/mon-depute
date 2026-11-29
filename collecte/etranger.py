"""Circonscriptions des Français établis hors de France, par pays de résidence.

Source : Code électoral, annexe « tableau n° 1 ter » (en vigueur depuis le
01/08/2009), transcrite dans pays_etranger.csv avec, pour chaque pays, l'origine
du rattachement : texte officiel, nom modernisé, ou rattachement déduit pour un
territoire absent du texte (signalé au visiteur).
"""

import csv
import os
import unicodedata

FICHIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pays_etranger.csv")
DEPARTEMENT = "099"       # code des Français établis hors de France dans les données
CIRCONSCRIPTIONS = 11


def _cle(texte):
    texte = unicodedata.normalize("NFD", texte)
    return "".join(c for c in texte if unicodedata.category(c) != "Mn").lower()


def lire(chemin=FICHIER):
    """[{pays, circo (int ou None), source}] dans l'ordre alphabétique. Une ligne
    mal formée est refusée."""
    resultat = []
    with open(chemin, encoding="utf-8", newline="") as f:
        lignes = (l for l in f if l.strip() and not l.lstrip().startswith("#"))
        for ligne in csv.DictReader(lignes, delimiter=";"):
            pays = (ligne.get("pays") or "").strip()
            circo = (ligne.get("circonscription") or "").strip()
            source = (ligne.get("source") or "").strip()
            if not pays or not source:
                raise ValueError(f"{chemin} : ligne incomplète « {pays} »")
            if circo and not (circo.isdigit() and 1 <= int(circo) <= CIRCONSCRIPTIONS):
                raise ValueError(f"{chemin} : circonscription invalide pour {pays}")
            if not circo and source.startswith(("tableau", "déduit")):
                raise ValueError(f"{chemin} : circonscription manquante pour {pays}")
            resultat.append({"pays": pays, "circo": int(circo) if circo else None,
                             "source": source})
    if len({p["pays"] for p in resultat}) != len(resultat):
        raise ValueError(f"{chemin} : pays en double")
    return sorted(resultat, key=lambda p: _cle(p["pays"]))


def pays_de(circo, chemin=FICHIER):
    """Pays d'une circonscription, dans l'ordre alphabétique."""
    return [p["pays"] for p in lire(chemin) if p["circo"] == int(circo)]
