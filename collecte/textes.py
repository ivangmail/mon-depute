"""Recherche de textes et page de chaque texte (feuille de route, point 4.4).

Un citoyen cherche un texte par les mots de son titre, de son intitulé en
langage courant ou de son surnom (« loi Duplomb ») et voit, pour chaque vote de
l'Assemblée sur l'ensemble du texte, la position de chaque groupe et le vote de
chaque député.

Décisions de l'éditeur du 01/12/2026 (docs/journal/2026-12.md) :
- index statique : la liste des textes est écrite dans la page de recherche et
  filtrée dans le navigateur, sans appel au service /api ;
- seuls les textes ayant fait l'objet d'un scrutin public sur l'ensemble du
  texte sont proposés, et seuls ces scrutins sont présentés (pas les votes sur
  les articles, les amendements ou une partie d'un budget) ;
- ligne d'un groupe : même règle que le reste du site (indicateurs.SEUIL_LIGNE),
  lue dans la table lignes_groupe ;
- surnoms : surnoms_textes.csv, validés par l'éditeur (voir surnoms.py).

Les scrutins sont rattachés à leur dossier par les données de l'Assemblée et,
quand elles n'en donnent pas (avant mars 2026), par rattachements_scrutins.csv.
"""

import re
from html import escape

from . import etapes, fiche, hemicycle, indicateurs, libelles, surnoms
from .portrait import jour

CHEMIN_RECHERCHE = "textes.html"
DOSSIER_PAGES = "textes"
SCRIPT = "textes.js"

# Scrutin sur l'ensemble d'un texte. Il est le plus souvent intitulé « l'ensemble
# de… », parfois du seul nom du texte (« la proposition de loi… », « le projet de
# loi… », « la proposition de résolution… » : 16 votes au 01/12/2026, dont le vote
# solennel n° 8705). Les votes sur « l'ensemble de la première partie » d'un budget
# ne portent pas sur le texte entier : ils sont écartés. Les votes sur « l'article
# unique » d'un texte ne sont pas retenus (À DÉCIDER, voir la feuille de route).
_TITRE = "replace(lower(s.titre), '’', char(39))"
ENSEMBLE = f"""(({_TITRE} LIKE 'l' || char(39) || 'ensemble%'
    AND {_TITRE} NOT LIKE 'l' || char(39) || 'ensemble de la premi_re partie%'
    AND {_TITRE} NOT LIKE 'l' || char(39) || 'ensemble de la deuxi_me partie%'
    AND {_TITRE} NOT LIKE 'l' || char(39) || 'ensemble de la troisi_me partie%'
    AND {_TITRE} NOT LIKE 'l' || char(39) || 'ensemble de la quatri_me partie%')
    OR {_TITRE} LIKE 'la proposition de loi%' OR {_TITRE} LIKE 'le projet de loi%'
    OR {_TITRE} LIKE 'la proposition de r_solution%')"""

NON_INSCRITS = "NI"
COLONNES = ("pour", "contre", "abstention", "sans")


def chemin(dossier_uid):
    """Adresse de la page d'un texte, relative à la racine du site."""
    return f"{DOSSIER_PAGES}/{dossier_uid.lower()}.html"


def cle_recherche(*morceaux):
    """Texte comparé à la saisie : minuscules, sans accents ni ponctuation."""
    texte = fiche.sans_accents(" ".join(m for m in morceaux if m))
    return re.sub(r"[^a-z0-9]+", " ", texte).strip()


def lecture(titre_scrutin):
    """Étape de la navette, d'après la fin du titre du scrutin :
    « (texte de la commission mixte paritaire). » -> « texte de la commission
    mixte paritaire ». Chaîne vide si le titre n'en dit rien."""
    trouve = re.search(r"\(([^()]*)\)\s*\.?\s*$", titre_scrutin or "")
    return trouve.group(1).strip() if trouve else ""


def lister(db, chemin_surnoms=None, chemin_libelles=None):
    """Textes votés sur l'ensemble, du plus récent au plus ancien vote :
    [{uid, titre, libelle, surnoms, scrutins}]. scrutins : lignes de la table des
    scrutins, du plus ancien au plus récent."""
    lignes = db.execute(f"""
        SELECT s.uid, s.numero, s.date, s.titre, s.sort, s.type_vote, s.nb_pour, s.nb_contre,
               s.nb_abstentions, s.nb_exprimes, s.nb_votants, s.dossier_uid,
               d.titre AS titre_dossier
        FROM scrutins s JOIN dossiers d ON d.uid = s.dossier_uid
        WHERE {ENSEMBLE} ORDER BY s.date, s.numero""").fetchall()
    tous_surnoms = (surnoms.valides(chemin_surnoms) if chemin_surnoms
                    else surnoms.valides())
    uids = {l["dossier_uid"] for l in lignes}
    intitules = libelles.pour_dossiers(uids, chemin_libelles)
    textes = {}
    for l in lignes:
        t = textes.setdefault(l["dossier_uid"], {
            "uid": l["dossier_uid"], "titre": l["titre_dossier"] or "",
            "libelle": intitules.get(l["dossier_uid"]),
            "surnoms": tous_surnoms.get(l["dossier_uid"], []), "scrutins": []})
        t["scrutins"].append(l)
    return sorted(textes.values(),
                  key=lambda t: (t["scrutins"][-1]["date"], t["scrutins"][-1]["numero"]),
                  reverse=True)


def nom(texte):
    """Nom affiché d'un texte : son intitulé validé, sinon son titre officiel."""
    return texte["libelle"] or fiche.majuscule(texte["titre"]) or texte["uid"]


def _surnoms(texte):
    return ", ".join(f"« {s} »" for s in texte["surnoms"])


# ------------------------------------------------------------ page de recherche

def _element(texte):
    dernier = texte["scrutins"][-1]
    details = []
    if texte["libelle"]:
        details.append(f"Titre officiel : {fiche.majuscule(texte['titre'])}")
    if texte["surnoms"]:
        details.append(f"Aussi appelé {_surnoms(texte)}")
    n = len(texte["scrutins"])
    details.append(f"{n} vote{'s' if n > 1 else ''} sur l’ensemble du texte")
    cle = cle_recherche(texte["libelle"], texte["titre"], " ".join(texte["surnoms"]))
    return (f'<li data-q="{escape(cle)}"><a href="{chemin(texte["uid"])}">'
            f'<b>{escape(nom(texte))}</b>'
            f'<span class="g">{jour(dernier["date"])}</span>'
            f'<span>{escape(" · ".join(details))}</span></a></li>')


def page_recherche(textes):
    """Corps de la page « Chercher un texte » : champ de recherche et liste
    complète des textes, filtrée dans le navigateur (affichée sans JavaScript)."""
    return f"""<h1>Chercher un texte</h1>
<p class="sous">Retrouvez un texte voté par l’Assemblée et ce que chaque député a voté sur
 l’ensemble du texte.</p>
<form class="recherche" role="search" onsubmit="return false">
<input id="qt" type="search" autocomplete="off" aria-label="Rechercher un texte"
 placeholder="Mots du titre ou surnom, par exemple : loi Duplomb">
</form>
<p class="doux petit" id="compteur-textes" aria-live="polite">{len(textes)} textes</p>
<ul class="liste" id="textes">{''.join(_element(t) for t in textes)}</ul>
<p class="doux petit">Seuls figurent les textes que l’Assemblée a votés sur l’ensemble par un
 scrutin public depuis le début de la législature, du plus récent au plus ancien vote. Un texte
 rejeté avant le vote sur l’ensemble (par une motion de rejet préalable, par exemple), ou adopté
 à main levée, n’a pas de vote nominatif sur l’ensemble. Voir la
 <a href="methodologie.html#textes">Méthodologie</a>.</p>
<script src="{SCRIPT}"></script>
"""


TEXTES_JS = """
(function () {
  var champ = document.getElementById('qt');
  var lignes = [].slice.call(document.querySelectorAll('#textes li'));
  var compteur = document.getElementById('compteur-textes');
  function norm(t) {
    return t.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase()
      .replace(/[^a-z0-9]+/g, ' ');
  }
  function filtrer() {
    var mots = norm(champ.value).split(' ').filter(Boolean), n = 0;
    lignes.forEach(function (li) {
      var ok = mots.every(function (m) { return li.dataset.q.indexOf(m) !== -1; });
      li.hidden = !ok; if (ok) n++;
    });
    compteur.textContent = n + (n > 1 ? ' textes' : ' texte') +
      (mots.length ? (n > 1 ? ' trouvés' : ' trouvé') : '');
  }
  champ.addEventListener('input', filtrer);
  filtrer();
})();
"""


# --------------------------------------------------------------- page d'un texte

def _lignes_groupe(db, scrutin_uid):
    """{groupe: (position, nette)} pour un scrutin (table lignes_groupe)."""
    return {g: (p, bool(n)) for g, p, n in db.execute(
        "SELECT groupe_uid, position, nette FROM lignes_groupe WHERE scrutin_uid = ?",
        (scrutin_uid,))}


def position_groupe(compte, ligne, sigle):
    """Texte de la colonne « Position du groupe ». compte : {pour, contre,
    abstention, sans} ; ligne : (position, nette) ou None."""
    if sigle == NON_INSCRITS:
        return '<span class="doux">Pas de groupe</span>'
    exprimes = compte["pour"] + compte["contre"] + compte["abstention"]
    if not exprimes:
        return '<span class="doux">Aucun vote</span>'
    if ligne and ligne[1]:
        part = round(100 * compte[ligne[0]] / exprimes)
        return f'{fiche._position(ligne[0])} <small class="doux">({part} %)</small>'
    return "Partagé"


def _noms(deputes, chemins, racine):
    def lien(d):
        adresse = chemins.get(d["acteur_uid"])
        return (f'<a href="{racine}{adresse}">{escape(d["nom"])}</a>' if adresse
                else escape(d["nom"]))
    return ", ".join(lien(d) for d in sorted(deputes, key=lambda d: fiche.sans_accents(
        d["nom"].split(" ", 1)[-1])))


def bloc_scrutin(db, s, chemins, racine="../"):
    """Un vote sur l'ensemble : résultat, tableau par groupe et vote de chaque
    député, groupe par groupe, de la gauche vers la droite de l'hémicycle."""
    deputes = hemicycle.composition(db, s["uid"], s["date"])
    ordre, par_groupe = [], {}
    for d in deputes:
        if d["groupe_uid"] not in par_groupe:
            ordre.append(d["groupe_uid"])
            par_groupe[d["groupe_uid"]] = []
        par_groupe[d["groupe_uid"]].append(d)
    infos = hemicycle.groupes(db, ordre)
    lignes = _lignes_groupe(db, s["uid"])
    tableau, details = [], []
    for g in ordre:
        sigle, libelle, _ = infos.get(g, ("?", "Sans groupe connu", None))
        membres = par_groupe[g]
        compte = {c: sum(1 for d in membres if d["categorie"] == c) for c in COLONNES}
        tableau.append(
            f'<tr><td><abbr title="{escape(libelle)}">{escape(sigle)}</abbr></td>'
            + "".join(f"<td>{compte[c] or ''}</td>" for c in COLONNES)
            + f"<td>{position_groupe(compte, lignes.get(g), sigle)}</td></tr>")
        par_position = "".join(
            f"<p><b>{hemicycle.LIBELLES[c]} ({compte[c]}) :</b> "
            f"{_noms([d for d in membres if d['categorie'] == c], chemins, racine)}</p>"
            for c in COLONNES if compte[c])
        details.append(f"<h4>{escape(libelle)} ({escape(sigle)})</h4>{par_position}")
    etape = lecture(s["titre"])
    titre = f"Vote du {jour(s['date'])}" + (f" : {etape}" if etape else "")
    solennel = " · scrutin public solennel" if s["type_vote"] == indicateurs.SOLENNEL else ""
    return f"""<section class="vote-texte">
<h2>{escape(titre)}</h2>
<p class="petit">{fiche._lien_scrutin(s['numero'], s['titre'])}
 <span class="doux">(scrutin n° {s['numero']}{solennel})</span></p>
<p>{fiche._repartition_vote(s)}</p>
<h3>Par groupe</h3>
<div class="defile"><table><thead><tr><th>Groupe</th><th>Pour</th><th>Contre</th>
<th>Abstention</th><th>N’a pas voté</th><th>Position du groupe</th></tr></thead>
<tbody>{''.join(tableau)}</tbody></table></div>
<details class="votes-deputes"><summary>Voir le vote de chaque député</summary>
{''.join(details)}</details>
</section>"""


def page_texte(db, texte, chemins, aujourdhui=None):
    """(titre, description, corps HTML) de la page d'un texte."""
    nom_texte = nom(texte)
    entete = [f'<p class="doux petit"><a href="../{CHEMIN_RECHERCHE}">← Chercher un texte</a></p>',
              f"<h1>{escape(nom_texte)}</h1>"]
    if texte["libelle"]:
        entete.append(f'<p class="sous">Titre officiel : {escape(fiche.majuscule(texte["titre"]))}</p>')
    if texte["surnoms"]:
        entete.append(f"<p>Aussi appelé {escape(_surnoms(texte))}.</p>")
    phrase = etapes.pour_dossiers(db, [texte["uid"]], aujourdhui).get(texte["uid"], "")
    parcours = etapes.parcours_pour_dossiers(db, [texte["uid"]], aujourdhui).get(texte["uid"], [])
    if phrase or parcours:
        entete.append(f"<h2>Où en est ce texte</h2><p>{escape(phrase)}</p>{fiche.frise(parcours)}")
    votes = "".join(bloc_scrutin(db, s, chemins) for s in reversed(texte["scrutins"]))
    pied = f"""<p class="doux petit">Seuls les votes sur l’ensemble du texte sont présentés,
 du plus récent au plus ancien. « N’a pas voté » : député en mandat ce jour-là qui n’a pas pris
 part au vote (absent, ou présent sans voter, comme le président de séance). {escape(ABSENCE)}
 Position du groupe : celle qui réunit plus de {int(indicateurs.SEUIL_LIGNE * 100)} % des voix
 de ses membres qui ont voté (pour, contre ou abstention) ; en dessous, le groupe est dit
 partagé. Les non-inscrits ne forment pas un groupe. Voir la
 <a href="../methodologie.html#textes">Méthodologie</a>.</p>"""
    description = f"Vote de chaque député et position de chaque groupe sur l’ensemble du texte : {nom_texte}."
    return nom_texte, description, "".join(entete) + votes + pied


ABSENCE = ("Une absence à un vote peut avoir une raison légitime (autre réunion au même "
           "moment, déplacement, maladie) : elle ne suffit pas à juger du travail d’un député.")
