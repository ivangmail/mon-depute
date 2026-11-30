"""Référencement : plan du site (sitemap.xml), robots.txt, titres des fiches,
adresse officielle de chaque page et données structurées (schema.org).

Choix de l'éditeur (29/11/2026, voir le journal des décisions) :
- la date de modification d'une page dans le plan du site est celle du dernier
  changement réel de son contenu, et non celle de la régénération quotidienne ;
- tous les robots sont autorisés, y compris ceux des outils d'IA ;
- les fiches des anciens députés figurent dans le plan du site.
"""

import hashlib
import json
import os
from html import escape
from xml.sax.saxutils import escape as echapper_xml

from . import portrait

# Empreinte du contenu de chaque page et date de son dernier changement, pour
# dater honnêtement les pages du plan du site d'une régénération à l'autre.
EMPREINTES = "empreintes.json"

# Article devant chaque nom de département, tel que la base l'écrit.
_DE_L = ("Ain", "Aisne", "Allier", "Ardèche", "Ariège", "Aube", "Aude", "Aveyron",
         "Essonne", "Eure", "Eure-et-Loir", "Hérault", "Ille-et-Vilaine", "Indre",
         "Indre-et-Loire", "Isère", "Oise", "Orne", "Yonne")
_DES = ("Alpes-Maritimes", "Alpes-de-Haute-Provence", "Ardennes", "Bouches-du-Rhône",
        "Côtes-d'Armor", "Deux-Sèvres", "Hautes-Alpes", "Hautes-Pyrénées", "Hauts-de-Seine",
        "Landes", "Pyrénées-Atlantiques", "Pyrénées-Orientales", "Vosges", "Yvelines",
        "Français établis hors de France")
_DE_LA = ("Charente", "Charente-Maritime", "Corrèze", "Corse-du-Sud", "Côte-d'Or", "Creuse",
          "Dordogne", "Drôme", "Gironde", "Guadeloupe", "Guyane", "Haute-Corse",
          "Haute-Garonne", "Haute-Loire", "Haute-Marne", "Haute-Savoie", "Haute-Saône",
          "Haute-Vienne", "Loire", "Loire-Atlantique", "Lozère", "Manche", "Marne",
          "Martinique", "Mayenne", "Meurthe-et-Moselle", "Meuse", "Moselle", "Nièvre",
          "Nouvelle-Calédonie", "Polynésie Française", "Sarthe", "Savoie", "Saône-et-Loire",
          "Seine-Maritime", "Seine-Saint-Denis", "Seine-et-Marne", "Somme", "Vendée", "Vienne")
_DU = ("Bas-Rhin", "Calvados", "Cantal", "Cher", "Doubs", "Finistère", "Gard", "Gers",
       "Haut-Rhin", "Jura", "Loir-et-Cher", "Loiret", "Lot", "Lot-et-Garonne",
       "Maine-et-Loire", "Morbihan", "Nord", "Pas-de-Calais", "Puy-de-Dôme", "Rhône", "Tarn",
       "Tarn-et-Garonne", "Territoire de Belfort", "Val-d'Oise", "Val-de-Marne", "Var",
       "Vaucluse")
_DE = ("Paris", "Mayotte", "Saint-Barthélemy et Saint-Martin", "Saint-Pierre-et-Miquelon",
       "Wallis-et-Futuna")
ARTICLES = {**{n: "de l’" for n in _DE_L}, **{n: "des " for n in _DES},
            **{n: "de la " for n in _DE_LA}, **{n: "du " for n in _DU},
            **{n: "de " for n in _DE}, "Réunion": "de La "}


def de_departement(departement):
    """« du Rhône », « de la Gironde »… ; None pour un nom inconnu de la table."""
    article = ARTICLES.get(departement or "")
    if article is None:
        return None
    return f"{article}{departement}".replace("’ ", "’")


def qualite(acteur, depute):
    """« députée du Rhône (3e circ.) », « ancien député de l’Ain (1re circ.) »."""
    femme = acteur["civilite"] == "Mme"
    fonction = "députée" if femme else "député"
    if not depute["en_exercice"]:
        fonction = ("ancienne " if femme else "ancien ") + fonction
    lieu = de_departement(depute["departement"])
    circo = (f"{portrait.ordinal(depute['num_circo'], feminin=True)} circ."
             if depute["num_circo"] else "")
    if lieu:
        return f"{fonction} {lieu}" + (f" ({circo})" if circo else "")
    # Département absent de la table : forme sans article.
    detail = ", ".join(x for x in (depute["departement"], circo) if x)
    return fonction + (f" ({detail})" if detail else "")


def nom_affiche(acteur, depute):
    """Homonymes : l'Assemblée ajoute le département au nom (« Alexandra Martin
    (Gironde) ») ; la qualité le donne déjà."""
    return f"{acteur['prenom']} {acteur['nom']}".removesuffix(f" ({depute['departement']})")


TITRE_MAX = 70   # au-delà, Bing signale un titre trop long (Google le tronque)
MARQUE = " · Mon député"


def titre_fiche(acteur, depute, limite=TITRE_MAX):
    """Titre de la page d'un député, complété tant qu'il tient dans la limite :
    « Prénom Nom, députée du Rhône (3e circ.) : votes et activité · Mon député »,
    sinon sans la marque, sinon sans « : votes et activité ». Le nom et la
    circonscription ne sont jamais retirés ; « Français établis hors de France »
    devient « Français de l’étranger » si le titre déborde."""
    base = f"{nom_affiche(acteur, depute)}, {qualite(acteur, depute)}"
    if len(base) > limite:
        base = base.replace("Français établis hors de France", "Français de l’étranger")
    for suite in (" : votes et activité" + MARQUE, " : votes et activité", MARQUE, ""):
        if len(base + suite) <= limite:
            return base + suite
    return base


def adresse(site_url, chemin):
    """Adresse absolue d'une page ; l'accueil est servi à la racine."""
    if chemin == "index.html":
        chemin = ""
    return f"{site_url}/{chemin}"


def balises(site_url, chemin, titre, description, type_og="website"):
    """Adresse officielle et aperçu de partage (Open Graph) d'une page."""
    url = escape(adresse(site_url, chemin))
    image = escape(f"{site_url}/partage.png")
    return (f'<link rel="canonical" href="{url}">\n'
            f'<meta property="og:type" content="{type_og}">\n'
            f'<meta property="og:site_name" content="Mon député">\n'
            f'<meta property="og:locale" content="fr_FR">\n'
            f'<meta property="og:url" content="{url}">\n'
            f'<meta property="og:title" content="{escape(titre)}">\n'
            f'<meta property="og:description" content="{escape(description)}">\n'
            f'<meta property="og:image" content="{image}">\n'
            f'<meta property="og:image:width" content="1200">\n'
            f'<meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n')


def json_ld(objet):
    """Bloc de données structurées ; « </ » est neutralisé pour rester dans le script."""
    texte = json.dumps(objet, ensure_ascii=False, separators=(",", ":"))
    return ('<script type="application/ld+json">' + texte.replace("</", "<\\/")
            + "</script>\n")


def site_web(site_url):
    return {"@context": "https://schema.org", "@type": "WebSite", "name": "Mon député",
            "alternateName": "legislatives-2027.fr", "url": f"{site_url}/",
            "inLanguage": "fr",
            "description": "L’activité de chaque député à l’Assemblée nationale, d’après les"
                           " données ouvertes de l’Assemblée."}


def profil(site_url, chemin, acteur, depute, url_officielle):
    """Page de profil d'un député : la personne, son mandat, son groupe."""
    femme = acteur["civilite"] == "Mme"
    personne = {"@type": "Person", "name": f"{acteur['prenom']} {acteur['nom']}",
                "givenName": acteur["prenom"], "familyName": acteur["nom"],
                "sameAs": [url_officielle]}
    if acteur["date_naissance"]:
        personne["birthDate"] = acteur["date_naissance"][:10]
    if depute["en_exercice"]:
        personne["jobTitle"] = "Députée" if femme else "Député"
        personne["worksFor"] = {"@type": "GovernmentOrganization",
                                "name": "Assemblée nationale",
                                "url": "https://www.assemblee-nationale.fr/"}
        if depute["groupe_libelle"]:
            personne["memberOf"] = {"@type": "Organization", "name": depute["groupe_libelle"]}
    return {"@context": "https://schema.org", "@type": "ProfilePage",
            "url": adresse(site_url, chemin), "inLanguage": "fr", "mainEntity": personne}


def empreinte(*morceaux):
    h = hashlib.sha256()
    for m in morceaux:
        h.update(m.encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()


def lire_empreintes(dossier):
    try:
        with open(os.path.join(dossier, EMPREINTES), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def dater(pages, precedentes, aujourdhui):
    """pages : {chemin: empreinte}. Garde la date d'une page inchangée, met la
    date du jour à une page nouvelle ou modifiée. Renvoie {chemin: [empreinte, date]}."""
    dates = {}
    for chemin, e in pages.items():
        avant = precedentes.get(chemin)
        if isinstance(avant, list) and len(avant) == 2 and avant[0] == e:
            dates[chemin] = avant
        else:
            dates[chemin] = [e, aujourdhui]
    return dates


def plan_du_site(site_url, dates):
    """sitemap.xml : l'accueil d'abord, puis les pages par ordre alphabétique."""
    ordre = sorted(dates, key=lambda c: (c != "index.html", c))
    lignes = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for chemin in ordre:
        lignes.append(f"<url><loc>{echapper_xml(adresse(site_url, chemin))}</loc>"
                      f"<lastmod>{dates[chemin][1]}</lastmod></url>")
    lignes.append("</urlset>")
    return "\n".join(lignes) + "\n"


def _lien_md(texte):
    """Texte d'un lien Markdown : crochets neutralisés."""
    return texte.replace("[", "(").replace("]", ")")


def llms(site_url, fraicheur, pages, en_exercice, anciens):
    """llms.txt (proposition v2.1, llmstxt.org) : présentation du site pour les
    outils d'IA, puis la liste des pages. pages : [(chemin, nom, note)] ;
    en_exercice, anciens : [(chemin, nom, note)] des fiches."""
    def liste(elements):
        return "".join(f"- [{_lien_md(nom)}]({chemin}): {note}\n"
                       for chemin, nom, note in elements)
    return (
        "# Mon député\n\n"
        "> Site indépendant qui présente l’activité de chaque député de la 17e législature"
        " de l’Assemblée nationale (votes, présence en commission, interventions,"
        " amendements, questions écrites et orales), à partir des données ouvertes de"
        " l’Assemblée nationale. Ce n’est pas un site officiel : seuls les documents"
        " officiels font foi.\n\n"
        f"Base URL: {site_url}/\n\n"
        f"Données de l’Assemblée nationale à jour au {fraicheur or 'date inconnue'} ; le site"
        " est régénéré chaque jour.\n\n"
        "### Lire les fiches\n\n"
        "- Une fiche par député, en exercice ou ayant quitté l’Assemblée depuis le début de"
        " la législature, à l’adresse `deputes/prenom-nom.html`.\n"
        "- Les indicateurs (participation aux scrutins, présence en commission, votes"
        " conformes à la position de son groupe…) sont comparés à la médiane des députés ;"
        " la page Méthodologie décrit leur calcul et ce qu’ils ne mesurent pas.\n"
        "- Chaque vote cité renvoie au scrutin officiel sur le site de l’Assemblée"
        " nationale.\n"
        "- Pour trouver le député d’une adresse : la recherche de l’accueil (géocodage du"
        " service public de l’IGN). Français établis hors de France : choix du pays de"
        " résidence sur l’accueil.\n\n"
        "## Pages du site\n\n" + liste(pages) + "\n"
        "## Députés en exercice\n\n" + liste(en_exercice) + "\n"
        "## Députés ayant quitté l’Assemblée\n\n"
        "Fiches conservées pour la 17e législature.\n\n" + liste(anciens) + "\n"
        "## Sources\n\n"
        "- [Données ouvertes de l’Assemblée nationale](https://data.assemblee-nationale.fr/):"
        " source de toutes les données du site, sous Licence Ouverte\n"
        "- [Site de l’Assemblée nationale](https://www.assemblee-nationale.fr/): fiches,"
        " scrutins et dossiers officiels\n")


def robots(site_url):
    texte = ("# Tous les robots sont autorisés, y compris ceux des outils d'IA\n"
             "# (choix de l'éditeur). Le service de la lettre n'est pas à explorer.\n"
             "User-agent: *\n"
             "Disallow: /api/\n")
    if site_url:
        texte += f"\nSitemap: {site_url}/sitemap.xml\n"
    return texte


# Icône du site : un hémicycle stylisé, blanc sur le bleu du site.
FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
<rect width="48" height="48" rx="10" fill="#1d4e89"/>
<g fill="none" stroke="#fff" stroke-linecap="round" stroke-width="4">
<path d="M9 34a15 15 0 0 1 30 0"/><path d="M17 34a7 7 0 0 1 14 0"/></g>
<rect x="8" y="37" width="32" height="3" rx="1.5" fill="#fff"/>
</svg>
"""
