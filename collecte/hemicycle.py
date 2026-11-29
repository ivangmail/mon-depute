"""Hémicycle d'un scrutin : un point par député en mandat le jour du vote.

Ce n'est pas le plan exact des sièges : les points sont disposés en demi-cercle
et rangés dans l'ordre des numéros de siège publiés par l'Assemblée, du plus
grand (côté gauche de l'hémicycle) au plus petit (côté droit). La gauche de
l'hémicycle est donc à gauche de l'image, comme dans les schémas de presse, et
chaque groupe apparaît comme un secteur. Un député sans numéro de siège (ancien
député, par exemple) est rangé avec son groupe.

Le dessin d'un scrutin est le même pour toutes les fiches : il est écrit une
fois (hemicycle/<numéro>.svg) ; chaque fiche entoure seulement son député.
"""

import math
import statistics

LARGEUR, HAUTEUR = 200, 104           # repère du dessin
CENTRE_X, CENTRE_Y, RAYON = 100, 100, 96
RAYON_INTERIEUR = 0.38                # en part du rayon extérieur
CATEGORIES = ("pour", "contre", "abstention", "sans")
LIBELLES = {"pour": "Pour", "contre": "Contre", "abstention": "Abstention",
            "sans": "N’a pas voté"}
STYLE = (".pour{fill:#1a7f4b}.contre{fill:#b3261e}.abstention{fill:#c9971f}.sans{fill:#c9ccd3}"
         "@media(prefers-color-scheme:dark){.pour{fill:#5fca93}.contre{fill:#f08a82}"
         ".abstention{fill:#e0b850}.sans{fill:#3a3f49}}")


def disposition(n):
    """n points en demi-cercle, en rangées concentriques, triés de gauche à droite.
    Renvoie (points [(x, y)] dans le repère du dessin, rayon d'un point)."""
    if n <= 0:
        return [], 0
    rangs = max(3, round(math.sqrt(n / 4)))
    rayons = [RAYON_INTERIEUR + (1 - RAYON_INTERIEUR) * i / (rangs - 1) for i in range(rangs)]
    # Sièges par rangée, proportionnels à sa longueur (plus forts restes).
    parts = [n * r / sum(rayons) for r in rayons]
    sieges = [int(p) for p in parts]
    for i in sorted(range(rangs), key=lambda i: -(parts[i] - sieges[i]))[:n - sum(sieges)]:
        sieges[i] += 1
    points = []
    for r, s in zip(rayons, sieges):
        for j in range(s):
            angle = math.pi / 2 if s == 1 else math.pi * (1 - j / (s - 1))
            points.append((angle, r))
    points.sort(key=lambda p: (-p[0], p[1]))     # de la gauche vers la droite
    ecart_arc = math.pi / max(1, sieges[-1] - 1)
    ecart_rang = (1 - RAYON_INTERIEUR) / (rangs - 1)
    rayon_point = 0.42 * min(ecart_arc, ecart_rang) * RAYON
    return [(CENTRE_X + r * RAYON * math.cos(a), CENTRE_Y - r * RAYON * math.sin(a))
            for a, r in points], rayon_point


def composition(db, scrutin_uid, date):
    """Députés en mandat le jour du scrutin, dans l'ordre des sièges (de la gauche
    vers la droite de l'hémicycle) : [{acteur_uid, nom, groupe, categorie}]."""
    lignes = db.execute("""
        SELECT DISTINCT m.acteur_uid, a.prenom || ' ' || a.nom AS nom, d.groupe_sigle AS groupe,
               d.place_hemicycle AS place, v.position
        FROM mandats m JOIN acteurs a ON a.uid = m.acteur_uid
        LEFT JOIN deputes d ON d.acteur_uid = m.acteur_uid
        LEFT JOIN votes v ON v.scrutin_uid = ? AND v.acteur_uid = m.acteur_uid
        WHERE m.type_organe = 'ASSEMBLEE' AND m.legislature = '17'
          AND m.date_debut <= ? AND coalesce(m.date_fin, '9999') >= ?""",
                        (scrutin_uid, date, date)).fetchall()
    def place(l):
        p = str(l["place"] or "")
        return int(p) if p.isdigit() else None
    par_groupe = {}
    for l in lignes:
        if place(l) is not None:
            par_groupe.setdefault(l["groupe"], []).append(place(l))
    medianes = {g: statistics.median(p) for g, p in par_groupe.items()}
    def rang(l):
        p = place(l)
        return p if p is not None else medianes.get(l["groupe"], 0)
    deputes = []
    vus = set()
    for l in sorted(lignes, key=lambda l: (-rang(l), l["nom"])):
        if l["acteur_uid"] in vus:
            continue
        vus.add(l["acteur_uid"])
        deputes.append({"acteur_uid": l["acteur_uid"], "nom": l["nom"], "groupe": l["groupe"],
                        "categorie": l["position"] if l["position"] in CATEGORIES[:3]
                        else "sans"})
    return deputes


def dessiner(deputes):
    """(svg, {acteur_uid: (x %, y %)}, {catégorie: nombre}, diamètre d'un point en %)."""
    points, r = disposition(len(deputes))
    cercles, positions = [], {}
    compte = dict.fromkeys(CATEGORIES, 0)
    for d, (x, y) in zip(deputes, points):
        cercles.append(f'<circle class="{d["categorie"]}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}"/>')
        positions[d["acteur_uid"]] = (round(100 * x / LARGEUR, 2), round(100 * y / HAUTEUR, 2))
        compte[d["categorie"]] += 1
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LARGEUR} {HAUTEUR}" '
           f'width="{LARGEUR * 3}" height="{HAUTEUR * 3}"><style>{STYLE}</style>'
           + "".join(cercles) + "</svg>")
    return svg, positions, compte, round(100 * 2 * r / LARGEUR, 2)
