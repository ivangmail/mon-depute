"""Hémicycle d'un scrutin : un point par député en mandat le jour du vote.

Ce n'est pas le plan exact des sièges : les points sont disposés en demi-cercle
et rangés dans l'ordre des numéros de siège publiés par l'Assemblée, du plus
grand (côté gauche de l'hémicycle) au plus petit (côté droit). La gauche de
l'hémicycle est donc à gauche de l'image, comme dans les schémas de presse, et
chaque groupe apparaît comme un secteur. Un député sans numéro de siège (ancien
député, par exemple) est rangé avec son groupe.

Chaque point prend la couleur officielle du groupe du député le jour du vote ;
la forme dit son vote : plein (pour), anneau (contre), à moitié plein
(abstention), petit point gris (n'a pas voté). La forme, et non une nuance de
couleur, porte le vote : plusieurs couleurs officielles sont déjà pâles.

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
SYMBOLES = {"pour": "●", "contre": "○", "abstention": "◐", "sans": "·"}
FOND, GRIS, SANS_GROUPE = "#fbfaf7", "#b9bdc5", "#8d949a"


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
    vers la droite de l'hémicycle) : [{acteur_uid, nom, groupe_uid, categorie}].
    Le groupe est celui du vote (ventilation publiée), sinon celui dont le député
    était membre ce jour-là, sinon son groupe actuel."""
    lignes = db.execute("""
        SELECT DISTINCT m.acteur_uid, a.prenom || ' ' || a.nom AS nom,
               d.place_hemicycle AS place, v.position,
               coalesce(v.groupe_uid, (
                   SELECT g.organe_uid FROM mandats g
                   WHERE g.acteur_uid = m.acteur_uid AND g.type_organe = 'GP'
                     AND g.date_debut <= :date AND coalesce(g.date_fin, '9999') >= :date
                   ORDER BY g.date_debut DESC LIMIT 1), d.groupe_uid) AS groupe_uid
        FROM mandats m JOIN acteurs a ON a.uid = m.acteur_uid
        LEFT JOIN deputes d ON d.acteur_uid = m.acteur_uid
        LEFT JOIN votes v ON v.scrutin_uid = :scrutin AND v.acteur_uid = m.acteur_uid
        WHERE m.type_organe = 'ASSEMBLEE' AND m.legislature = '17'
          AND m.date_debut <= :date AND coalesce(m.date_fin, '9999') >= :date""",
                        {"scrutin": scrutin_uid, "date": date}).fetchall()
    def place(l):
        p = str(l["place"] or "")
        return int(p) if p.isdigit() else None
    par_groupe = {}
    for l in lignes:
        if place(l) is not None:
            par_groupe.setdefault(l["groupe_uid"], []).append(place(l))
    medianes = {g: statistics.median(p) for g, p in par_groupe.items()}
    def rang(l):
        p = place(l)
        return p if p is not None else medianes.get(l["groupe_uid"], 0)
    deputes, vus = [], set()
    for l in sorted(lignes, key=lambda l: (-rang(l), l["nom"])):
        if l["acteur_uid"] in vus:
            continue
        vus.add(l["acteur_uid"])
        deputes.append({"acteur_uid": l["acteur_uid"], "nom": l["nom"],
                        "groupe_uid": l["groupe_uid"],
                        "categorie": l["position"] if l["position"] in CATEGORIES[:3]
                        else "sans"})
    return deputes


def groupes(db, uids):
    """{organe: (sigle, libellé, couleur)} pour les groupes demandés."""
    uids = [u for u in set(uids) if u]
    if not uids:
        return {}
    return {u: (s or l or "?", l or s or "?", c or SANS_GROUPE) for u, s, l, c in db.execute(
        f"SELECT uid, libelle_abrege, libelle, couleur FROM organes WHERE uid IN "
        f"({','.join('?' * len(uids))})", uids)}


def _point(x, y, r, couleur, categorie):
    if categorie == "pour":
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{couleur}"/>'
    trait = r * 0.36
    contour = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - trait / 2:.2f}" fill="none" '
               f'stroke="{couleur}" stroke-width="{trait:.2f}"/>')
    if categorie == "contre":
        return contour
    if categorie == "abstention":   # moitié gauche pleine
        return (contour + f'<path d="M{x:.1f},{y - r:.2f}A{r:.2f},{r:.2f} 0 0,0 {x:.1f},'
                f'{y + r:.2f}Z" fill="{couleur}"/>')
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.42:.2f}" fill="{GRIS}"/>'


def dessiner(deputes, couleurs=None):
    """(svg, {acteur_uid: (x %, y %)}, {catégorie: nombre}, diamètre d'un point en %,
    [groupes de gauche à droite : {uid, compte}]). couleurs : {groupe: couleur}."""
    couleurs = couleurs or {}
    points, r = disposition(len(deputes))
    dessin, positions = [], {}
    compte = dict.fromkeys(CATEGORIES, 0)
    par_groupe = {}
    for d, (x, y) in zip(deputes, points):
        dessin.append(_point(x, y, r, couleurs.get(d["groupe_uid"], SANS_GROUPE), d["categorie"]))
        positions[d["acteur_uid"]] = (round(100 * x / LARGEUR, 2), round(100 * y / HAUTEUR, 2))
        compte[d["categorie"]] += 1
        par_groupe.setdefault(d["groupe_uid"], dict.fromkeys(CATEGORIES, 0))[d["categorie"]] += 1
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LARGEUR} {HAUTEUR}" '
           f'width="{LARGEUR * 3}" height="{HAUTEUR * 3}">'
           f'<rect width="{LARGEUR}" height="{HAUTEUR}" rx="4" fill="{FOND}"/>'
           + "".join(dessin) + "</svg>")
    return (svg, positions, compte, round(100 * 2 * r / LARGEUR, 2),
            [{"uid": g, "compte": c} for g, c in par_groupe.items()])
