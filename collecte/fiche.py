"""Fiche d'un député : le corps de page HTML et les requêtes qui l'alimentent."""

import re
import unicodedata
from urllib.parse import quote
from email.utils import parsedate_to_datetime
from html import escape

from . import etapes, etranger, indicateurs, portrait, referencement
from .portrait import jour
from .sources import LEGISLATURE
from .hemicycle import CATEGORIES, LIBELLES, SYMBOLES as SYMBOLES_VOTE
from .themes import THEMES

URL_SCRUTIN = "https://www.assemblee-nationale.fr/dyn/" + LEGISLATURE + "/scrutins/{}"
URL_DEPUTE = "https://www.assemblee-nationale.fr/dyn/deputes/{}"

LIBELLES_POSITION = {"pour": "Pour", "contre": "Contre", "abstention": "Abstention",
                     "non_votant": "Non-votant",
                     "non_votant_volontaire": "Non-votant volontaire",
                     None: "N'a pas pris part au vote"}
CONTACTS_AFFICHES = ["Mèl", "Adresse publiée de circonscription",
                     "Adresse publiée pour Paris ou sa région", "Téléphone",
                     "Adresse officielle", "Site internet", "Twitter", "Facebook",
                     "Instagram", "Linkedin"]
LIBELLES_CONTACT = {"Mèl": "Courriel", "Adresse publiée de circonscription": "Permanence",
                    "Adresse publiée pour Paris ou sa région": "Adresse à Paris",
                    "Adresse officielle": "Adresse à l'Assemblée", "Twitter": "X (Twitter)",
                    "Linkedin": "LinkedIn"}


def sans_accents(texte):
    decompose = unicodedata.normalize("NFD", texte or "")
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn").lower()


def slug(prenom, nom):
    return re.sub(r"[^a-z0-9]+", "-", sans_accents(f"{prenom} {nom}")).strip("-")


def chercher(db, nom):
    cible = sans_accents(nom).strip()
    lignes = db.execute("""
        SELECT d.*, a.prenom, a.nom FROM deputes d JOIN acteurs a ON a.uid = d.acteur_uid
    """).fetchall()
    exacts = [l for l in lignes
              if sans_accents(f"{l['prenom']} {l['nom']}") == cible
              or l["acteur_uid"].lower() == cible]
    return exacts or [l for l in lignes
                      if cible in sans_accents(f"{l['prenom']} {l['nom']}")]


def date_source(entetes):
    """Date la plus récente parmi des en-têtes HTTP Last-Modified, en JJ/MM/AAAA."""
    dates = []
    for entete in entetes:
        try:
            dates.append(parsedate_to_datetime(entete))
        except (TypeError, ValueError):
            continue
    return max(dates).strftime("%d/%m/%Y") if dates else None


def pourcent(valeur):
    return "—" if valeur is None else f"{round(100 * valeur)} %"


def majuscule(texte):
    return texte[:1].upper() + texte[1:] if texte else ""


# ------------------------------------------------------------------- requêtes

def votes_solennels(db, uid, limite=10):
    """Derniers scrutins solennels tenus pendant le mandat, avec la position
    du député, y compris quand il n'a pas pris part au vote."""
    return db.execute("""
        SELECT s.numero, s.date, s.titre, s.sort, v.position, s.dossier_uid,
               s.nb_pour, s.nb_contre, s.nb_abstentions, s.nb_exprimes FROM scrutins s
        LEFT JOIN votes v ON v.scrutin_uid = s.uid AND v.acteur_uid = :uid
        WHERE s.type_vote = :type AND EXISTS (
            SELECT 1 FROM mandats m WHERE m.acteur_uid = :uid
              AND m.type_organe = 'ASSEMBLEE' AND m.legislature = :leg
              AND s.date >= m.date_debut AND s.date <= coalesce(m.date_fin, '9999'))
        ORDER BY s.date DESC, s.numero DESC LIMIT :limite""",
                      {"uid": uid, "type": indicateurs.SOLENNEL, "leg": LEGISLATURE,
                       "limite": limite}).fetchall()


def votes_dissidents(db, uid, limite=5):
    return db.execute(f"""
        SELECT s.numero, s.date, s.titre, v.position, l.position AS ligne,
               o.libelle_abrege AS groupe
        FROM votes v JOIN lignes_groupe l
          ON l.scrutin_uid = v.scrutin_uid AND l.groupe_uid = v.groupe_uid AND l.nette = 1
        JOIN scrutins s ON s.uid = v.scrutin_uid
        JOIN organes o ON o.uid = v.groupe_uid
        WHERE v.acteur_uid = ? AND v.position IN {indicateurs.EXPRIMES}
          AND v.position <> l.position AND coalesce(o.libelle_abrege, '') <> 'NI'
        ORDER BY (s.type_vote = ?) DESC, s.date DESC, s.numero DESC LIMIT ?""",
                      (uid, indicateurs.SOLENNEL, limite)).fetchall()


# ----------------------------------------------------------------------- HTML

def _jauge(titre, valeur, detail, moyenne, moyenne_groupe, sigle, aide):
    if valeur is None:
        return (f'<div class="mesure"><h3>{escape(titre)}</h3>'
                f'<p class="doux">Pas assez de données pour calculer ce taux'
                f' ({escape(detail)}).</p></div>')
    repere = (f'<span class="repere" style="left:{100 * moyenne:.1f}%"></span>'
              if moyenne is not None else "")
    comparaison = []
    if moyenne is not None:
        comparaison.append(f"médiane des députés : {pourcent(moyenne)}")
    if moyenne_groupe is not None and sigle and sigle != "NI":
        comparaison.append(f"médiane du groupe {escape(sigle)} : {pourcent(moyenne_groupe)}")
    return f"""<div class="mesure">
<h3>{escape(titre)}</h3>
<p class="chiffre"><b>{pourcent(valeur)}</b> <span class="doux">{escape(detail)}</span></p>
<div class="jauge" role="img" aria-label="{escape(titre)} : {pourcent(valeur)}">
<span class="rempli" style="width:{100 * valeur:.1f}%"></span>{repere}</div>
<p class="doux petit">{'Trait vertical : ' + ' · '.join(comparaison) + '.' if comparaison else ''}
 {aide}</p></div>"""


def _position(position):
    classe = position if position in ("pour", "contre", "abstention") else "absent"
    return f'<span class="pos {classe}">{escape(LIBELLES_POSITION.get(position, position))}</span>'


def adresse_officielle(contacts):
    """Adresse e-mail à laquelle écrire au député : celle de l'Assemblée si elle
    est publiée, sinon la première adresse connue."""
    adresses = [c["valeur"] for c in contacts if c["type"] == "Mèl" and "@" in c["valeur"]]
    officielles = [a for a in adresses if a.lower().endswith("@assemblee-nationale.fr")]
    return (officielles or adresses or [None])[0]


def lien_courriel(adresse, objet, corps_message):
    """Lien qui ouvre la messagerie du visiteur avec un message pré-rempli.
    Le message part de sa propre messagerie : le site n'en voit rien."""
    return (f"mailto:{quote(adresse, safe='@')}?subject={quote(objet, safe='')}"
            f"&body={quote(corps_message, safe='')}")


def liens_envoi(adresse, objet, corps_message):
    """Liens pour envoyer le message : messageries web courantes et messagerie
    par défaut de l'appareil. Les adresses des messageries web ne sont pas
    documentées par leurs éditeurs et peuvent changer : voir aussi ecrire.js."""
    a, o, c = quote(adresse, safe=""), quote(objet, safe=""), quote(corps_message, safe="")
    return {
        "gmail": f"https://mail.google.com/mail/?view=cm&fs=1&tf=cm&to={a}&su={o}&body={c}",
        "outlook": f"https://outlook.live.com/mail/0/deeplink/compose?to={a}&subject={o}&body={c}",
        "yahoo": f"https://compose.mail.yahoo.com/?to={a}&subject={o}&body={c}",
        "defaut": lien_courriel(adresse, objet, corps_message),
    }


URL_X = "https://twitter.com/intent/tweet?text={}"  # lien de publication préremplie (À VÉRIFIER)


def compte_x(contacts):
    """Compte X (Twitter) publié par l'Assemblée, sans « @ », ou None. Quelques
    valeurs sont mal saisies (« @X@nom », « @x.com/nom ») : on en extrait le nom
    quand il est sans ambiguïté, sinon on l'ignore (« @Prénom Nom »)."""
    import re
    for c in contacts:
        if c["type"] != "Twitter":
            continue
        valeur = (c["valeur"] or "").strip()
        m = (re.fullmatch(r"@?([A-Za-z0-9_]{1,15})", valeur)
             or re.search(r"(?:x|twitter)\.com/([A-Za-z0-9_]{1,15})$", valeur)
             or re.fullmatch(r".*@([A-Za-z0-9_]{1,15})", valeur))
        if m:
            return m.group(1)
    return None


def texte_x(compte, objet, scrutin=None):
    """Message public court pour X : la mention du député, l'objet du message et,
    pour un vote, le lien du scrutin officiel. À compléter par le visiteur sur X."""
    if scrutin:
        return (f"@{compte} {objet} : pourriez-vous expliquer ce vote ? "
                f"{URL_SCRUTIN.format(scrutin)}")
    return f"@{compte} "


def message_au_depute(acteur, depute, scrutin=None):
    """Objet et texte du message pré-rempli, à compléter par le visiteur.

    scrutin : s'il est fourni (numero, date, titre, position, et censure pour une
    motion de censure), le message rappelle le vote sur lequel porte la question.
    """
    femme = acteur["civilite"] == "Mme"
    salutation = "Madame la députée," if femme else "Monsieur le député,"
    lieu = ""
    if depute["num_circo"]:
        lieu = (f" ({portrait.ordinal(depute['num_circo'], feminin=True)} circonscription, "
                f"{depute['departement']})")
    lignes = [salutation, "", f"J'habite votre circonscription{lieu}.", ""]
    objet = "Message d'un habitant de votre circonscription"
    if scrutin:
        e = "e" if femme else ""
        constat = {
            "pour": "vous avez voté pour",
            "contre": "vous avez voté contre",
            "abstention": f"vous vous êtes abstenu{e}",
            None: "vous n'avez pas pris part au vote",
        }.get(scrutin["position"], f"vous étiez noté{e} non-votant{e}")
        if dict(scrutin).get("censure"):
            # Seuls les votes pour une motion de censure sont recensés.
            constat = ("vous avez voté la motion de censure" if scrutin["position"] == "pour"
                       else "vous n'avez pas voté la motion de censure")
        objet = f"Votre vote du {jour(scrutin['date'])} (scrutin n° {scrutin['numero']})"
        lignes += [f"Lors du scrutin public n° {scrutin['numero']} du {jour(scrutin['date'])}, "
                   f"portant sur {(scrutin['titre'] or 'un texte').rstrip('. ')}, {constat}.",
                   URL_SCRUTIN.format(scrutin["numero"]), "",
                   "[Votre question sur ce vote]", ""]
    else:
        lignes += ["[Votre message]", ""]
    lignes += ["Je vous remercie de votre réponse.", "", "[Vos prénom, nom et commune]"]
    return objet, "\n".join(lignes)


def _interroger(adresse, acteur, depute, scrutin):
    if not adresse:
        return ""
    objet, texte = message_au_depute(acteur, depute, scrutin)
    # Sans JavaScript, le lien ouvre la messagerie par défaut ; avec, le message
    # est préparé dans le bloc « Lui écrire », où l'on choisit sa messagerie.
    return (f' <a class="interroger" href="{escape(lien_courriel(adresse, objet, texte))}"'
            f' data-objet="{escape(objet)}" data-texte="{escape(texte)}"'
            f' data-scrutin="{escape(str(scrutin["numero"]))}">'
            "L’interroger sur ce vote</a>")


def _lien_scrutin(numero, titre):
    return (f'<a href="{URL_SCRUTIN.format(numero)}" rel="noopener">'
            f'{escape(majuscule(titre or "Scrutin n° " + str(numero)))}</a>')


def _tableau(entetes, lignes, vide, cartes=(), etiquettes=()):
    """Tableau de la fiche. cartes : vrai pour qu'il devienne, sur téléphone, une
    carte par ligne (feuille de style : table.cartes) au lieu de défiler de côté ;
    etiquettes : numéros des colonnes dont l'en-tête est alors rappelé devant la
    valeur (« Résultat : adopté »)."""
    if not lignes:
        return f'<p class="doux">{escape(vide)}</p>'
    tete = "".join(f"<th>{escape(e)}</th>" for e in entetes)

    def cellule(i, c):
        classe = " class=d" if i == 0 else ""
        etiquette = f' data-label="{escape(entetes[i])}"' if i in etiquettes else ""
        return f"<td{classe}{etiquette}>{c}</td>"
    corps = "".join("<tr>" + "".join(cellule(i, c) for i, c in enumerate(l)) + "</tr>"
                    for l in lignes)
    classe = ' class="cartes"' if cartes else ""
    return (f'<div class="defile"><table{classe}><thead><tr>{tete}</tr></thead>'
            f'<tbody>{corps}</tbody></table></div>')


def _repartition_vote(v):
    """Résultat d'un vote : son sens, une barre fine (pour, abstention, contre) et les
    nombres, avec la majorité requise (moitié des suffrages exprimés plus un)."""
    pour, contre, abst = v["nb_pour"] or 0, v["nb_contre"] or 0, v["nb_abstentions"] or 0
    sort = escape(majuscule(v["sort"] or ""))
    total = pour + contre + abst
    if not total:
        return sort
    parts = "".join(f'<span class="{c}" style="width:{100 * n / total:.1f}%"></span>'
                    for n, c in ((pour, "p"), (abst, "a"), (contre, "c")) if n)
    detail = f"{pour} pour · {abst} abst. · {contre} contre"
    if v["nb_exprimes"]:
        detail += f" · majorité {v['nb_exprimes'] // 2 + 1}"
    return (f'{sort}<span class="vbarre" role="img" aria-label="{escape(detail)}">{parts}</span>'
            f'<small class="doux">{escape(detail)}</small>')


SYMBOLES = {"adopté": "✓", "rejeté": "✕", "neutre": "•"}


def frise(etapes):
    """Étapes franchies et datées d'un texte (collecte.etapes.parcours) ; aucune
    étape à venir. Le symbole et le libellé portent l'information, pas la couleur."""
    if not etapes:
        return ""
    return '<ol class="frise">' + "".join(
        f'<li class="{"ok" if e["sens"] == "adopté" else "ko" if e["sens"] == "rejeté" else ""}">'
        f'<span aria-hidden="true">{SYMBOLES[e["sens"]]}</span>'
        f'<b>{escape(e["libelle"])}</b><small>{jour(e["date"])}</small></li>'
        for e in etapes) + "</ol>"


def _parcours_texte(phrase, etapes):
    """Bloc repliable « Où en est ce texte » sous un vote."""
    if not phrase and not etapes:
        return ""
    return (f'<details class="parcours"><summary>Où en est ce texte</summary>'
            f'<p class="petit">{escape(phrase)}</p>{frise(etapes)}</details>')


PERMANENCE = "Adresse publiée de circonscription"


def _notes_contact(acteur, depute, contacts, adresse, db):
    """Phrases autour de la liste des contacts : repli quand aucun courriel n'est
    publié, rendez-vous à la permanence, source et date des contacts. Seules les
    données de l'Assemblée sont utilisées, pour appliquer la même règle à tous."""
    avant = apres = ""
    if depute["en_exercice"] and not adresse:
        qui = "cette députée" if acteur["civilite"] == "Mme" else "ce député"
        avant = (f'<p>Aucune adresse électronique n’est publiée par l’Assemblée nationale pour '
                 f'{qui}. Vous pouvez lui écrire par courrier, à son adresse à l’Assemblée.</p>')
    if depute["en_exercice"] and any(c["type"] == PERMANENCE for c in contacts):
        apres = ("<p>Vous pouvez aussi demander un rendez-vous à sa permanence, dont l’adresse "
                 "figure ci-dessus.</p>")
    date = date_source(r[0] for r in db.execute(
        "SELECT last_modified FROM imports WHERE jeu = 'acteurs'"))
    apres += ('<p class="doux petit">Contacts publiés par l’Assemblée nationale'
              + (f" (données du {date})" if date else "") + ".</p>")
    return {"avant": avant, "apres": apres}


def _hemicycle(v, acteur, nom, h, racine):
    """Bloc repliable « Voir le vote de chaque député » : le dessin partagé du
    scrutin (hemicycle/<numéro>.svg), le député de la fiche entouré, et une
    légende chiffrée qui ne repose pas sur la couleur seule."""
    if not h:
        return ""
    compte = h["compte"]
    legende = " · ".join(f'<span aria-hidden="true">{SYMBOLES_VOTE[c]}</span> {LIBELLES[c]} '
                         f'{compte[c]}' for c in CATEGORIES if compte[c])
    lignes = "".join(
        f'<tr><td><span class="hemi-pastille" style="background:{escape(g["couleur"])}"'
        f' aria-hidden="true"></span><abbr title="{escape(g["libelle"])}">'
        f'{escape(g["sigle"])}</abbr></td>'
        + "".join(f"<td>{g['compte'][c]}</td>" for c in CATEGORIES) + "</tr>"
        for g in h.get("groupes") or [])
    tableau = (f'<table class="hemi-groupes"><thead><tr><th>Groupe</th>'
               + "".join(f"<th>{LIBELLES[c]}</th>" for c in CATEGORIES)
               + f"</tr></thead><tbody>{lignes}</tbody></table>") if lignes else ""
    ici = h["positions"].get(acteur)
    position = {"pour": "pour", "contre": "contre", "abstention": "abstention"}.get(
        v["position"], "n’a pas voté")
    rond = (f'<span class="hemi-depute" aria-hidden="true" style="left:{ici[0]}%;top:{ici[1]}%;'
            f'width:{h["diametre"] * 2.2}%"></span>' if ici else "")
    return (f'<details class="parcours hemi"><summary>Voir le vote de chaque député</summary>'
            f'<figure><div class="hemi-cadre"><img src="{racine}hemicycle/{v["numero"]}.svg" '
            f'width="600" height="312" loading="lazy" alt="Hémicycle du scrutin n° {v["numero"]} : '
            f'{escape(", ".join(f"{compte[c]} {LIBELLES[c].lower()}" for c in CATEGORIES))}">'
            f'{rond}</div><figcaption><p>{legende}</p>'
            + (f'<p><b>{escape(nom)} : {position}</b> (point entouré).</p>' if ici else "")
            + tableau
            + '<p class="doux">Chaque point est un député en mandat le jour du vote, à la couleur '
              'de son groupe ce jour-là ; sa forme dit son vote. Les points sont rangés dans '
              'l’ordre des sièges publiés par l’Assemblée, la gauche de l’hémicycle à gauche ; '
              'ils ne sont pas exactement à leur place.</p></figcaption></figure></details>')


def _pays_de_la_circonscription(d, racine):
    """Pour un député des Français établis hors de France : les pays de sa
    circonscription (tableau n° 1 ter du Code électoral)."""
    if d["num_departement"] != etranger.DEPARTEMENT or not d["num_circo"]:
        return ""
    pays = etranger.pays_de(d["num_circo"])
    if not pays:
        return ""
    liste = escape(", ".join(pays))
    note = (f' <a href="{racine}methodologie.html#etranger">D’où vient cette liste</a>.')
    if len(pays) <= 12:
        return (f'<p class="petit">Sa circonscription regroupe les Français inscrits sur la liste '
                f'électorale consulaire dans ces pays : {liste}.{note}</p>')
    return (f'<details class="parcours"><summary>Les {len(pays)} pays de sa circonscription'
            f'</summary><p class="petit">Français inscrits sur la liste électorale consulaire '
            f'dans ces pays : {liste}.{note}</p></details>')


def _carte(valeur, libelle, detail=""):
    return (f'<div class="carte"><b>{valeur}</b><span>{escape(libelle)}</span>'
            + (f'<small>{escape(detail)}</small>' if detail else "") + "</div>")


def formulaire_abonnement(nom, d, racine, api_url, suivi=None):
    """Formulaire d'abonnement à la lettre, pour un député en exercice. Les thèmes
    à mettre en avant sont facultatifs, dans un bloc replié. suivi : phrase sur le
    nombre d'abonnés (collecte.abonnes_publics), ou None."""
    cases = "".join(f'<label class="case"><input type="checkbox" name="themes" '
                    f'value="{escape(t)}"> {escape(t)}</label>' for t in THEMES)
    return f"""
<section class="bloc">
<h2>Suivre son activité par e-mail</h2>
{f'<p class="doux petit">{escape(suivi)}</p>' if suivi else ''}
<form id="abonnement" method="post" action="{escape(api_url)}/api/abonnement">
<input type="hidden" name="departement" value="{escape(d['num_departement'] or '')}">
<input type="hidden" name="circo" value="{escape(str(d['num_circo'] or ''))}">
<p class="piege" aria-hidden="true"><label>Ne pas remplir <input name="site" tabindex="-1" autocomplete="off"></label></p>
<label for="abonnement-email">Votre adresse e-mail</label>
<input id="abonnement-email" name="email" type="email" required autocomplete="email">
<fieldset><legend>Fréquence</legend>
<label><input type="radio" name="frequence" value="hebdomadaire" checked> Chaque semaine (le mercredi)</label>
<label><input type="radio" name="frequence" value="mensuelle"> Chaque mois (le 3)</label></fieldset>
<details class="themes"><summary>Mettre des thèmes en avant (facultatif)</summary>
<p class="doux petit">Les textes de ces thèmes seront présentés en premier dans chaque rubrique.
 Rien n’est retiré : la lettre reste complète. Modifiable à tout moment.</p>
<div class="cases">{cases}</div></details>
<p><label class="case"><input type="checkbox" name="consentement" value="1" required>
 J’accepte que mon adresse e-mail soit conservée pour recevoir cette lettre.</label></p>
<p><button type="submit">Recevoir l’activité de {escape(nom)}</button></p>
<p id="abonnement-retour" aria-live="polite"></p>
</form>
<p class="doux petit">Un e-mail vous demandera de confirmer. Seules votre adresse, cette circonscription,
 la fréquence et, si vous en choisissez, les thèmes sont conservés, jusqu’à votre désabonnement, possible en un clic depuis chaque
 lettre. Aucune lettre n’est envoyée quand il n’y a pas d’activité.
 <a href="{racine}confidentialite.html">Confidentialité</a>.</p>
</section>
<script src="{racine}abonnement.js"></script>
"""


def corps(db, uid, racine="", api_url=None, hemicycles=None, suivi=None, sollicitations=None,
          recherche=""):
    """Renvoie (titre, description, html du contenu principal). suivi et
    sollicitations : phrases sur le nombre d'abonnés et de clics « Écrire » ou
    « L'interroger » (collecte.abonnes_publics), ou None. recherche : bloc
    « Chercher dans ses interventions » (collecte.interventions.section)."""
    a = db.execute("SELECT * FROM acteurs WHERE uid = ?", (uid,)).fetchone()
    d = db.execute("SELECT * FROM deputes WHERE acteur_uid = ?", (uid,)).fetchone()
    i = indicateurs.pour_depute(db, uid)
    nom = f"{a['prenom']} {a['nom']}"
    sigle = d["groupe_sigle"]
    couleur = db.execute("SELECT couleur FROM organes WHERE uid = ?",
                         (d["groupe_uid"],)).fetchone()
    commissions = db.execute("""
        SELECT o.libelle, m.qualite FROM mandats m JOIN organes o ON o.uid = m.organe_uid
        WHERE m.acteur_uid = ? AND m.type_organe = 'COMPER' AND m.date_fin IS NULL
        ORDER BY m.qualite = 'Membre'""", (uid,)).fetchall()
    legislatures = [l[0] for l in db.execute(
        "SELECT DISTINCT legislature FROM mandats WHERE acteur_uid = ?"
        " AND type_organe = 'ASSEMBLEE'", (uid,))]
    phrases = portrait.rediger(a, d, [tuple(c) for c in commissions], legislatures)

    pastille = (f'<span class="pastille" style="background:{escape(couleur["couleur"])}"></span>'
                if couleur and couleur["couleur"] else "")
    statut = ('<span class="statut actif">En exercice</span>' if d["en_exercice"] else
              f'<span class="statut">Mandat clos le {jour(d["date_fin"])}</span>')

    solennels = votes_solennels(db, uid)
    dossiers = [v["dossier_uid"] for v in solennels if v["dossier_uid"]]
    etats, parcours = etapes.pour_dossiers(db, dossiers), etapes.parcours_pour_dossiers(db, dossiers)
    dissidents = votes_dissidents(db, uid)
    nb_dissidents = i["votes_comparables"] - i["votes_conformes"]
    questions = db.execute("""
        SELECT date_question, type, analyse, ministere, statut FROM questions
        WHERE acteur_uid = ? ORDER BY date_question DESC LIMIT 5""", (uid,)).fetchall()
    interventions = db.execute("""
        SELECT c.date, i.sujet, i.texte FROM interventions i
        JOIN comptes_rendus c ON c.uid = i.compte_rendu_uid
        WHERE i.acteur_uid = ? AND i.role IS NOT 'president' AND i.nb_mots >= 20
        ORDER BY c.date DESC, i.ordre DESC LIMIT 5""", (uid,)).fetchall()
    contacts = db.execute("SELECT type, valeur FROM contacts WHERE acteur_uid = ?",
                          (uid,)).fetchall()

    # On n'écrit qu'à un député en exercice.
    adresse = adresse_officielle(contacts) if d["en_exercice"] else None
    ecrire = ""
    if adresse:
        objet, texte = message_au_depute(a, d)
        envois = liens_envoi(adresse, objet, texte)
        compte = compte_x(contacts)
        # X : message public, prérempli comme l'e-mail (décision de l'éditeur du 30/11/2026).
        x = (f' <a class="bouton" id="envoi-x" target="_blank" rel="noopener"'
             f' data-compte="{escape(compte)}" data-url-scrutin="{escape(URL_SCRUTIN)}"'
             f' href="{escape(URL_X.format(quote(texte_x(compte, objet), safe="")))}">'
             f'X (message public)</a>' if compte else "")
        # data-api et data-depute : comptage des clics sur les boutons d'envoi
        # (député, scrutin, origine), sans donnée personnelle.
        compteur = (f' data-api="{escape(api_url)}" data-depute="{escape(uid)}"'
                    if api_url else "")
        ecrire = f"""<div class="bloc" id="courrier" data-adresse="{escape(adresse)}"{compteur}>
{f'<p class="doux petit">{escape(sollicitations)}</p>' if sollicitations else ''}
<p class="doux petit">Complétez le message, puis choisissez comment l’envoyer. Il part de votre propre
 messagerie, vers {escape(adresse)} : ce site ne voit pas votre message.{
 ' Il compte seulement le clic (député, vote, jour), sans rien savoir de vous.' if api_url else ''}</p>
<label for="courrier-objet">Objet</label>
<input id="courrier-objet" type="text" value="{escape(objet)}">
<label for="courrier-texte">Message</label>
<textarea id="courrier-texte" rows="15">{escape(texte)}</textarea>
<p class="envois"><span>Envoyer avec</span>
<a class="bouton" id="envoi-gmail" target="_blank" rel="noopener" href="{escape(envois['gmail'])}">Gmail</a>
<a class="bouton" id="envoi-outlook" target="_blank" rel="noopener" href="{escape(envois['outlook'])}">Outlook.com</a>
<a class="bouton" id="envoi-yahoo" target="_blank" rel="noopener" href="{escape(envois['yahoo'])}">Yahoo Mail</a>
<a class="bouton" id="envoi-defaut" href="{escape(envois['defaut'])}">Le logiciel de mon appareil</a>
<button class="bouton" type="button" id="copier">Copier le message</button>{x}</p>
<p id="courrier-retour" class="doux petit" aria-live="polite"></p>
<p class="doux petit">Une autre messagerie (Orange, Free, La Poste…) ? Utilisez « Copier le message »,
 puis collez-le dans un nouveau message.{
 ' Sur X, votre message est <b>public</b> et mentionne son compte ; vous le relisez sur X avant de le publier.' if compte else ''}</p>
</div>
<script src="{racine}ecrire.js"></script>"""
    lignes_contact = []
    for genre in CONTACTS_AFFICHES:
        for c in contacts:
            if c["type"] != genre:
                continue
            valeur = escape(c["valeur"])
            if genre == "Mèl":
                valeur = f'<a href="mailto:{valeur}">{valeur}</a>'
            lignes_contact.append(
                f"<dt>{escape(LIBELLES_CONTACT.get(genre, genre))}</dt><dd>{valeur}</dd>")

    exprimes = i["votes_pour"] + i["votes_contre"] + i["votes_abstention"]
    repartition = ""
    if exprimes:
        repartition = (
            f'<p class="doux petit">Sur ses {exprimes} votes exprimés : '
            f'{i["votes_pour"]} pour ({pourcent(i["votes_pour"] / exprimes)}), '
            f'{i["votes_contre"]} contre ({pourcent(i["votes_contre"] / exprimes)}), '
            f'{i["votes_abstention"]} abstentions '
            f'({pourcent(i["votes_abstention"] / exprimes)}).</p>')

    # En haut de la fiche, les deux actions, qui sont tout en bas : sur téléphone, le
    # formulaire d'abonnement arrivait vers le 10e écran (constat du 05/12/2026).
    boutons = []
    if api_url and d["en_exercice"]:
        boutons.append('<a class="bouton plein" href="#abonnement">Recevoir sa lettre</a>')
    if adresse:
        boutons.append('<a class="bouton" href="#courrier">Lui écrire</a>')
    suivre = ""
    if boutons:
        quoi = ("Suivre son activité par e-mail, chaque semaine ou chaque mois, ou lui écrire."
                if len(boutons) == 2 else
                "Suivre son activité par e-mail, chaque semaine ou chaque mois."
                if api_url else "Lui écrire.")
        suivre = (f'<div class="suivre"><p>{quoi}</p>{"".join(boutons)}</div>')
    meth = f'{racine}methodologie.html'
    notes_contact = _notes_contact(a, d, contacts, adresse, db)
    html = f"""
<header class="entete">
<h1>{escape(nom)}</h1>
<p class="sous">{pastille}{escape(d['groupe_libelle'] or 'Groupe inconnu')}
 · {escape(d['departement'] or '')} ({escape(d['num_departement'] or '')}),
 {escape(portrait.ordinal(d['num_circo'], feminin=True)) if d['num_circo'] else ''} circonscription
 {statut}</p>
</header>

{suivre}
<section class="portrait"><p>{escape(' '.join(phrases[:2]))}</p>
<p>{escape(' '.join(phrases[2:]))}</p>{_pays_de_la_circonscription(d, racine)}</section>

<section>
<h2>Ses votes</h2>
{_jauge("Participation aux scrutins solennels", i['taux_solennels'],
        f"{i['solennels_exprimes']} sur {i['solennels_eligibles']} pendant son mandat",
        i['moyenne_solennels'], i['moyenne_groupe_solennels'], sigle,
        f'Les scrutins solennels portent sur un texte entier et sont annoncés à l’avance. <a href="{meth}#solennels">Comment c’est calculé</a>.')}
{_jauge("Votes conformes à la ligne de son groupe", i['taux_loyaute'],
        f"{i['votes_conformes']} sur {i['votes_comparables']} votes comparables",
        i['moyenne_loyaute'], i['moyenne_groupe_loyaute'], sigle,
        f'<a href="{meth}#loyaute">Comment c’est calculé</a>.')}
{repartition}
<p class="doux petit">Tous scrutins publics confondus, {i['scrutins_exprimes']} votes exprimés
 sur {i['scrutins_eligibles']} scrutins ({pourcent(i['taux_scrutins'])}). Ce taux est bas pour
 presque tous les députés : la plupart des scrutins portent sur des amendements et se tiennent
 en même temps que d’autres réunions. <a href="{meth}#tous-scrutins">En savoir plus</a>.</p>

<h3>Ses votes sur les textes entiers</h3>
{_tableau(["Date", "Son vote", "Scrutin solennel", "Résultat"],
          [(jour(v['date']), _position(v['position']),
            _lien_scrutin(v['numero'], v['titre']) + _interroger(adresse, a, d, v)
            + _parcours_texte(etats.get(v['dossier_uid'], ""), parcours.get(v['dossier_uid'], []))
            + _hemicycle(v, uid, nom, (hemicycles or {}).get(v['numero']), racine),
            _repartition_vote(v)) for v in solennels],
          "Aucun scrutin solennel pendant son mandat.", cartes=True)}

<h3>Ses votes contre la ligne de son groupe</h3>
<p class="doux petit">{nb_dissidents} vote{'s' if nb_dissidents > 1 else ''} différent{'s' if nb_dissidents > 1 else ''}
 de la position de son groupe, quand celui-ci votait nettement dans un sens, sur
 {i['votes_comparables']} comparables.
 Les scrutins solennels sont listés en premier.</p>
{_tableau(["Date", "Son vote", "Son groupe", "Scrutin"],
          [(jour(v['date']), _position(v['position']),
            f"{escape(v['groupe'] or '')} : {escape(LIBELLES_POSITION[v['ligne']].lower())}",
            _lien_scrutin(v['numero'], v['titre']) + _interroger(adresse, a, d, v))
           for v in dissidents],
          "Aucun vote contraire à la ligne de son groupe.", cartes=True, etiquettes={2})}
</section>

<section>
<h2>En commission</h2>
{_jauge("Présence aux réunions de commission", i['taux_commission'],
        f"{i['commission_present']} présences sur {i['commission_reunions']} réunions avec feuille de présence"
        + (f", dont {i['commission_excuse']} absences excusées" if i['commission_excuse'] else ""),
        i['moyenne_commission'], i['moyenne_groupe_commission'], sigle,
        f'Une feuille de présence n’est publiée que pour une partie des réunions. <a href="{meth}#commission">Comment c’est calculé</a>.')}
</section>

<section>
<h2>Son travail parlementaire</h2>
<div class="grille">
{_carte(i['interventions_longues'], "interventions en hémicycle", f"de 20 mots ou plus ; {i['interventions_courtes']} plus courtes")}
{_carte(i['amendements_deposes'], "amendements déposés", f"comme premier signataire ; {i['amendements_adoptes']} adoptés, {i['amendements_cosignes']} cosignés")}
{_carte(i['questions_ecrites'], "questions écrites", f"{i['questions_gouvernement']} au Gouvernement, {i['questions_orales']} orales sans débat")}
{_carte(i['propositions_auteur'], "propositions de loi", f"comme auteur ; {i['propositions_cosignees']} cosignées")}
</div>
<p class="doux petit">Ces décomptes mesurent un volume, pas une qualité ni une influence.
 <a href="{meth}#volumes">Ce qu’ils recouvrent</a>.</p>

<h3>Ses dernières questions</h3>
{_tableau(["Date", "Type", "Sujet", "Adressée au"],
          [(jour(q['date_question']), escape(q['type'] or ''), escape(q['analyse'] or ''),
            escape(q['ministere'] or '')) for q in questions],
          "Aucune question.", cartes=True, etiquettes={3})}

<h3>Ses dernières interventions en hémicycle</h3>
{_tableau(["Date", "Débat", "Extrait"],
          [(jour(x['date']), escape(x['sujet'] or ''),
            escape(x['texte'][:280] + ('…' if len(x['texte']) > 280 else ''))) for x in interventions],
          "Aucune intervention de 20 mots ou plus.", cartes=True)}
{recherche}
</section>

{formulaire_abonnement(nom, d, racine, api_url, suivi) if api_url and d['en_exercice'] else ''}
<section>
<h2>Lui écrire</h2>
{ecrire}
{notes_contact['avant']}
<dl class="contact">{''.join(lignes_contact) or '<dt>Contact</dt><dd>Aucun contact publié.</dd>'}</dl>
{notes_contact['apres']}
<p><a href="{URL_DEPUTE.format(escape(uid))}" rel="noopener">Sa fiche officielle sur le site de l’Assemblée nationale</a></p>
</section>
"""
    description = (phrases[0] + " Ses votes, ses interventions, ses amendements et ses"
                   " questions, d’après les données de l’Assemblée nationale.")
    return referencement.titre_fiche(a, d), description, html
