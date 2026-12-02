"""Recherche dans les interventions d'un député (feuille de route, point 4.4).

Sur sa fiche, un citoyen cherche les prises de parole d'un député en séance
publique par mot-clé ou par thème. Décisions de l'éditeur du 01/12/2026
(docs/journal/2026-12.md) :
- fichier statique : toutes les interventions d'un député sont écrites dans un
  fichier JSON (interventions/<identifiant>.json), chargé par sa fiche et filtré
  dans le navigateur, sans appel au service /api ;
- toutes les interventions, même courtes ; la présidence de séance est exclue ;
- thème : celui du texte débattu (collecte.themes), retrouvé par les numéros de
  texte annoncés au compte rendu ; sinon une rubrique (questions au
  Gouvernement, motions de censure, déclarations et débats, autres sujets).

Aucune lecture du contenu : une intervention trouvée cite un mot, elle ne dit
pas à elle seule la position du député.
"""

import json
import os
import re
from html import escape

from . import fiche, libelles, textes, themes
from .portrait import jour

DOSSIER = "interventions"
SCRIPT = "interventions.js"
URL_COMPTE_RENDU = "https://www.assemblee-nationale.fr/dyn/17/comptes-rendus/seance/{}"

QUESTIONS = "Questions au Gouvernement"
CENSURE = "Motions de censure"
DECLARATIONS = "Déclarations et débats"
AUTRES = "Autres sujets"
RUBRIQUES = tuple(themes.THEMES) + (QUESTIONS, CENSURE, DECLARATIONS, AUTRES)

_DOCUMENT = re.compile(r"L17B(\d+)$")


def chemin(acteur_uid):
    """Adresse du fichier d'un député, relative à la racine du site."""
    return f"{DOSSIER}/{acteur_uid.lower()}.json"


def rubrique_sans_texte(sujet):
    """Rubrique d'une intervention qu'aucun texte ne rattache à un thème,
    d'après le titre du point débattu."""
    s = fiche.sans_accents(sujet or "")
    if s.startswith(("questions au gouvernement", "questions orales sans debat")):
        return QUESTIONS
    if s.startswith(("motion de censure", "motions de censure")):
        return CENSURE
    if s.startswith(("declaration", "debat")):
        return DECLARATIONS
    return AUTRES


def _numeros_documents(db):
    """{numéro de dépôt: dossier} pour les documents de la législature."""
    resultat = {}
    for uid, dossier in db.execute(
            "SELECT uid, dossier_uid FROM documents WHERE dossier_uid IS NOT NULL"):
        trouve = _DOCUMENT.search(uid)
        if trouve:
            resultat.setdefault(int(trouve.group(1)), dossier)
    return resultat


def _dossier(numeros, documents):
    for n in (numeros or "").split():
        if int(n) in documents:
            return documents[int(n)]
    return None


def rattacher(db):
    """{(sujet, numéros): dossier} pour chaque point débattu. Un point sans
    numéro de texte reprend le dossier d'un point de même titre, si ce titre ne
    désigne qu'un seul dossier (la suite d'une discussion, par exemple)."""
    documents = _numeros_documents(db)
    points = db.execute("""
        SELECT DISTINCT sujet, numeros_textes FROM interventions
        WHERE acteur_uid IS NOT NULL AND role IS NOT 'president'""").fetchall()
    resultat, par_titre = {}, {}
    for sujet, numeros in points:
        dossier = _dossier(numeros, documents)
        resultat[(sujet, numeros)] = dossier
        if dossier and sujet:
            par_titre.setdefault(sujet, set()).add(dossier)
    for (sujet, numeros), dossier in resultat.items():
        if not dossier and len(par_titre.get(sujet, ())) == 1:
            resultat[(sujet, numeros)] = next(iter(par_titre[sujet]))
    return resultat


class Index:
    """Données communes à tous les députés : dossier, thème et nom de chaque
    texte débattu, pages de texte existantes."""

    def __init__(self, db, pages_textes=(), chemin_libelles=None, corrections=None):
        self.rattachements = rattacher(db)
        dossiers = {d for d in self.rattachements.values() if d}
        self.themes = themes.pour_dossiers(db, dossiers, corrections)
        intitules = libelles.pour_dossiers(dossiers, chemin_libelles)
        self.noms = {}
        for debut in range(0, len(dossiers), 500):
            morceau = sorted(dossiers)[debut:debut + 500]
            for uid, titre in db.execute(
                    f"SELECT uid, titre FROM dossiers WHERE uid IN ({','.join('?' * len(morceau))})",
                    morceau):
                self.noms[uid] = intitules.get(uid) or fiche.majuscule(titre) or uid
        self.pages = set(pages_textes)

    def rubrique(self, sujet, numeros):
        dossier = self.rattachements.get((sujet, numeros))
        if dossier:
            return dossier, self.themes.get(dossier, AUTRES)
        return None, rubrique_sans_texte(sujet)


def donnees(db, acteur_uid, index):
    """Contenu du fichier d'un député, du plus récent au plus ancien :
    {r: rubriques, s: sujets, x: textes [nom, page], i: interventions
    [date, sujet, rubrique, compte rendu, ancre, texte ou -1, qualité, paroles]}.
    Les sujets, rubriques et textes sont donnés une fois et désignés par leur rang."""
    rangs = {"r": {}, "s": {}, "x": {}}
    listes = {"r": [], "s": [], "x": []}

    def rang(cle, valeur, element=None):
        if valeur not in rangs[cle]:
            rangs[cle][valeur] = len(listes[cle])
            listes[cle].append(element if element is not None else valeur)
        return rangs[cle][valeur]

    lignes = []
    for l in db.execute("""
            SELECT c.date, i.compte_rendu_uid, i.syceron, i.sujet, i.numeros_textes,
                   i.qualite, i.texte
            FROM interventions i JOIN comptes_rendus c ON c.uid = i.compte_rendu_uid
            WHERE i.acteur_uid = ? AND i.role IS NOT 'president'
            ORDER BY c.date DESC, i.compte_rendu_uid DESC, i.ordre DESC""", (acteur_uid,)):
        dossier, rubrique = index.rubrique(l["sujet"], l["numeros_textes"])
        texte = -1
        if dossier:
            page = textes.chemin(dossier) if dossier in index.pages else ""
            texte = rang("x", dossier, [index.noms.get(dossier, dossier), page])
        lignes.append([l["date"] or "", rang("s", l["sujet"] or ""), rang("r", rubrique),
                       l["compte_rendu_uid"], l["syceron"] or "", texte,
                       l["qualite"] or "", l["texte"]])
    return {"r": listes["r"], "s": listes["s"], "x": listes["x"], "i": lignes}


def ecrire(db, dossier_site, acteurs, index):
    """Écrit le fichier de chaque député et retire ceux qui ne servent plus.
    Renvoie {député: (nombre d'interventions, {rubrique: nombre})}."""
    dossier = os.path.join(dossier_site, DOSSIER)
    os.makedirs(dossier, exist_ok=True)
    resume, ecrits = {}, set()
    for uid in acteurs:
        contenu = donnees(db, uid, index)
        nom = os.path.basename(chemin(uid))
        with open(os.path.join(dossier, nom), "w", encoding="utf-8") as f:
            json.dump(contenu, f, ensure_ascii=False, separators=(",", ":"))
        ecrits.add(nom)
        compte = {}
        for ligne in contenu["i"]:
            r = contenu["r"][ligne[2]]
            compte[r] = compte.get(r, 0) + 1
        resume[uid] = (len(contenu["i"]), compte)
    for ancien in os.listdir(dossier):
        if ancien.endswith(".json") and ancien not in ecrits:
            os.remove(os.path.join(dossier, ancien))
    return resume


def section(acteur_uid, total, par_rubrique, racine="../", meth="../methodologie.html"):
    """Bloc « Chercher dans ses interventions » de la fiche. Sans JavaScript,
    seul le décompte par thème est affiché."""
    if not total:
        return ""
    options = "".join(
        f'<option value="{escape(r)}">{escape(r)} ({par_rubrique[r]})</option>'
        for r in RUBRIQUES if par_rubrique.get(r))
    pluriel = "s" if total > 1 else ""
    return f"""<h3 id="chercher-interventions">Chercher dans ses interventions</h3>
<form class="recherche" role="search" onsubmit="return false" id="ri"
 data-source="{escape(racine + chemin(acteur_uid))}" data-racine="{escape(racine)}">
<input id="qi" type="search" autocomplete="off" aria-label="Chercher un mot dans ses interventions"
 placeholder="Un mot ou une expression, par exemple : agriculteurs">
<select id="ti" aria-label="Filtrer par thème"><option value="">Tous les thèmes ({total})</option>{options}</select>
</form>
<p class="doux petit" id="compteur-interventions" aria-live="polite">{total} intervention{pluriel}
 en séance publique, de la plus récente à la plus ancienne.</p>
<ol class="interventions" id="resultats-interventions"></ol>
<p><button class="bouton" type="button" id="plus-interventions" hidden>Afficher plus</button></p>
<noscript><p class="doux petit">La recherche dans les interventions demande JavaScript.</p></noscript>
<p class="doux petit">Une intervention qui cite un mot ne dit pas à elle seule ce que pense le
 député : lisez-la dans le compte rendu. Une expression entre guillemets est cherchée telle
 quelle. <a href="{meth}#interventions">Comment fonctionne cette recherche</a>.</p>
<script src="{racine}{SCRIPT}"></script>
"""


INTERVENTIONS_JS = r"""
(function () {
  var form = document.getElementById('ri');
  if (!form) return;
  var champ = document.getElementById('qi'), choix = document.getElementById('ti');
  var liste = document.getElementById('resultats-interventions');
  var compteur = document.getElementById('compteur-interventions');
  var plus = document.getElementById('plus-interventions');
  var URL_CR = 'https://www.assemblee-nationale.fr/dyn/17/comptes-rendus/seance/';
  var PAR_PAGE = 20, donnees = null, normes = null, trouves = [], montres = 0, attente = null;
  var etiquettes = [].map.call(choix.options, function (o) { return o.textContent; });

  // Minuscules, sans accents ni ponctuation, en gardant la longueur du texte
  // (un caractère pour un caractère) pour surligner au bon endroit.
  function norm(t) {
    var s = '';
    for (var k = 0; k < t.length; k++) {
      var c = t.charAt(k).normalize('NFD').charAt(0).toLowerCase();
      s += /[a-z0-9]/.test(c) ? c : ' ';
    }
    return s;
  }
  // Un mot vaut pour les mots qui commencent ainsi (agricult… : agriculteurs) ;
  // une expression entre guillemets est cherchée entière, mots dans l'ordre.
  function termes(q) {
    var res = [], re = /"([^"]*)"|(\S+)/g, m;
    q = q.replace(/[«»“”]/g, '"');
    while ((m = re.exec(q))) {
      var mots = norm(m[1] !== undefined ? m[1] : m[2]).split(' ').filter(Boolean);
      if (!mots.length) continue;
      if (m[1] !== undefined) res.push(new RegExp('(^| )(' + mots.join(' +') + ')(?= |$)'));
      else mots.forEach(function (w) { res.push(new RegExp('(^| )(' + w + ')')); });
    }
    return res;
  }
  function position(texte, terme) {
    var m = terme.exec(texte);
    return m ? { debut: m.index + m[1].length, longueur: m[2].length } : null;
  }
  function charger(suite) {
    if (donnees) return suite();
    if (attente) { attente.push(suite); return; }
    attente = [suite];
    compteur.textContent = 'Chargement des interventions…';
    fetch(form.dataset.source).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).then(function (d) {
      donnees = d;
      normes = d.i.map(function (x) { return norm(x[7]); });
      attente.forEach(function (f) { f(); }); attente = null;
    }).catch(function () {
      compteur.textContent = 'Les interventions n’ont pas pu être chargées. Réessayez plus tard.';
      attente = null;
    });
  }
  function el(nom, classe, texte) {
    var e = document.createElement(nom);
    if (classe) e.className = classe;
    if (texte) e.textContent = texte;
    return e;
  }
  function jour(iso) { return iso.slice(8, 10) + '/' + iso.slice(5, 7) + '/' + iso.slice(0, 4); }
  function extrait(texte, debut, longueur) {
    var p = el('p');
    if (debut < 0) {
      p.textContent = texte.length > 300 ? texte.slice(0, 300) + '…' : texte;
      return p;
    }
    var a = Math.max(0, debut - 140), b = Math.min(texte.length, debut + longueur + 160);
    if (a > 0) a = texte.lastIndexOf(' ', debut - 120) + 1 || a;
    p.appendChild(document.createTextNode((a > 0 ? '…' : '') + texte.slice(a, debut)));
    p.appendChild(el('mark', '', texte.slice(debut, debut + longueur)));
    p.appendChild(document.createTextNode(texte.slice(debut + longueur, b) + (b < texte.length ? '…' : '')));
    return p;
  }
  function element(r) {
    var x = donnees.i[r.n], li = el('li');
    var tete = jour(x[0]) + ' · ' + (donnees.s[x[1]] || 'Séance publique');
    if (x[6]) tete += ' · comme ' + x[6];
    li.appendChild(el('span', 'g', tete));
    li.appendChild(extrait(x[7], r.debut, r.longueur));
    var liens = el('span', 'liens');
    var cr = el('a', '', 'Lire dans le compte rendu');
    cr.href = URL_CR + x[3] + (x[4] ? '#' + x[4] : '');
    cr.target = '_blank'; cr.rel = 'noopener';
    liens.appendChild(cr);
    if (x[5] >= 0 && donnees.x[x[5]][1]) {
      liens.appendChild(document.createTextNode(' · '));
      var t = el('a', '', 'Le texte et ses votes');
      t.href = form.dataset.racine + donnees.x[x[5]][1];
      liens.appendChild(t);
    }
    li.appendChild(liens);
    return li;
  }
  function montrer() {
    var fin = Math.min(trouves.length, montres + PAR_PAGE);
    for (; montres < fin; montres++) liste.appendChild(element(trouves[montres]));
    plus.hidden = montres >= trouves.length;
  }
  function chercher() {
    var ts = termes(champ.value), rubrique = choix.value, comptes = {}, total = 0;
    trouves = [];
    donnees.i.forEach(function (x, n) {
      var debut = -1, longueur = 0;
      for (var k = 0; k < ts.length; k++) {
        var p = position(normes[n], ts[k]);
        if (!p) return;
        if (k === 0) { debut = p.debut; longueur = p.longueur; }
      }
      var r = donnees.r[x[2]];
      comptes[r] = (comptes[r] || 0) + 1; total++;
      if (!rubrique || r === rubrique) trouves.push({ n: n, debut: debut, longueur: longueur });
    });
    [].forEach.call(choix.options, function (o, k) {
      var n = o.value ? (comptes[o.value] || 0) : total;
      o.textContent = etiquettes[k].replace(/\(\d+\)$/, '(' + n + ')');
    });
    var n = trouves.length;
    compteur.textContent = n + (n > 1 ? ' interventions' : ' intervention') +
      (ts.length || rubrique ? (n > 1 ? ' trouvées' : ' trouvée') : '') +
      ', de la plus récente à la plus ancienne.';
    liste.textContent = ''; montres = 0;
    montrer();
  }
  var minuterie = null;
  champ.addEventListener('input', function () {
    clearTimeout(minuterie);
    minuterie = setTimeout(function () { charger(chercher); }, 200);
  });
  choix.addEventListener('change', function () { charger(chercher); });
  champ.addEventListener('focus', function () { charger(function () {}); });
  plus.addEventListener('click', montrer);
})();
"""

STYLE = """
ol.interventions{list-style:none;padding:0;margin:12px 0 0}
ol.interventions li{border-bottom:1px solid var(--trait);padding:10px 0}
ol.interventions .g{display:block;color:var(--doux);font-size:.9rem}
ol.interventions p{margin:4px 0}
ol.interventions .liens{font-size:.9rem}
ol.interventions mark{background:var(--jauge);color:inherit;padding:0 2px;border-radius:3px}
"""
