"""Page « Présidentielle 2027 : dates, dissolution et législatives ».

Page d'explication du calendrier électoral, faite pour donner envie de suivre son
député. Les faits juridiques et les dates sont sourcés et datés (VERIFIE_LE) ; les
chiffres de l'Assemblée (composition, vote le plus serré) sont recalculés à chaque
génération du site à partir de la base. Aucun pronostic : les deux scénarios (2027
ou 2029) sont présentés à égalité.
"""

from html import escape

from . import fiche, hemicycle, indicateurs

CHEMIN = "presidentielle-legislatives-2027.html"
TITRE = "Présidentielle 2027 : dates, dissolution et législatives"
DESCRIPTION = ("Présidentielle les 11 et 25 avril 2027, législatives en 2029 sauf"
               " dissolution : le calendrier expliqué, l’Assemblée d’aujourd’hui, et ce"
               " qu’a fait votre député.")
VERIFIE_LE = "25/12/2026"   # date de la dernière vérification des faits datés
PUBLIE_LE = "2026-11-29"
SIEGES, MAJORITE = 577, 289
DESSIN = "hemicycle/assemblee.svg"

SOURCES = {
    "dates": ("Service-public, « Quelles sont les dates des prochaines élections ? »"
              " (vérifié le 23/12/2026)",
              "https://www.service-public.gouv.fr/particuliers/vosdroits/F1939"),
    "inscription": ("Service-public, « Listes électorales : en cas de première"
                    " inscription » (vérifié le 03/03/2026)",
                    "https://www.service-public.gouv.fr/particuliers/vosdroits/F1367"),
    "procuration": ("Service-public, « Vote par procuration » (vérifié le 10/12/2026)",
                    "https://www.service-public.gouv.fr/particuliers/vosdroits/F1604"),
    "lcp_dates": ("LCP, « Présidentielle 2027 : les dates de l'élection avancées aux 11 et 25"
                  " avril, annonce l'Élysée » (23/12/2026)",
                  "https://lcp.fr/actualites/presidentielle-2027-les-dates-de-l-election-"
                  "avancees-aux-11-et-25-avril-annonce-l-elysee"),
    "cdj_mandat": ("Le Club des juristes, « Présidentielle de 2027 : un calendrier électoral"
                   " sous contraintes constitutionnelles »",
                   "https://www.leclubdesjuristes.com/politique/presidentielle-de-2027-un-"
                   "calendrier-electoral-sous-contraintes-constitutionnelles-18363/"),
    "monde_carte": ("Le Monde, « Elections législatives : le chantier sans cesse repoussé du"
                    " redécoupage électoral » (15/11/2026)",
                    "https://www.lemonde.fr/politique/article/2026/11/15/elections-legislatives-"
                    "le-chantier-sans-cesse-repousse-du-redecoupage-electoral_6811034_823448.html"),
    "lcp_dissolutions": ("LCP, « Dissolution de l’Assemblée nationale : Emmanuel Macron"
                         " procède à la sixième dissolution depuis 1958 » (10/06/2024)",
                         "https://lcp.fr/actualites/dissolution-de-l-assemblee-nationale-"
                         "emmanuel-macron-procede-a-la-sixieme-dissolution"),
    "ps_dissolutions": ("Public Sénat, « Dissolution de l’Assemblée : quels sont les cinq"
                        " précédents sous la Ve République ? » (10/06/2024)",
                        "https://www.publicsenat.fr/actualites/institutions/dissolution-de-"
                        "lassemblee-quels-sont-les-cinq-precedents-sous-la-ve-republique"),
}

# Illustrations dessinées pour le site (aucune image de tiers) : elles prennent les
# couleurs du thème, clair ou sombre, par currentColor et les variables CSS.
FACADE = """<svg class="facade" viewBox="0 0 320 210" role="img"
 aria-label="La façade du Palais Bourbon, siège de l’Assemblée nationale (dessin)">
<g style="fill:var(--accent)">
<path d="M160 14 L300 62 H20 Z" opacity=".9"/>
<path d="M160 28 L268 58 H52 Z" style="fill:var(--une-a)"/>
<rect x="14" y="62" width="292" height="12" rx="2"/>
<rect x="20" y="76" width="280" height="6" opacity=".55"/>
""" + "".join(f'<rect x="{30 + i * 24.4:.1f}" y="84" width="12" height="92" rx="3" opacity=".85"/>'
              for i in range(12)) + """
<rect x="16" y="176" width="288" height="8" rx="2"/>
<rect x="8" y="186" width="304" height="8" rx="2" opacity=".7"/>
<rect x="0" y="196" width="320" height="8" rx="2" opacity=".5"/>
<rect x="158" y="0" width="3" height="16"/>
</g>
<rect x="161" y="1" width="8" height="10" fill="#1d4e89"/><rect x="169" y="1" width="8"
 height="10" fill="#fff" stroke="#ccc" stroke-width=".5"/><rect x="177" y="1" width="8"
 height="10" fill="#c8102e"/>
</svg>"""

def _picto(chemin):
    return ('<svg class="picto" viewBox="0 0 24 24" aria-hidden="true" fill="none"'
            ' stroke="currentColor" stroke-width="1.8" stroke-linecap="round"'
            f' stroke-linejoin="round">{chemin}</svg>')

PICTO_URNE = _picto('<path d="M4 11h16v9H4z"/><path d="M9 11V4h6v7"/><path d="M8 15h8"/>')
PICTO_CALENDRIER = _picto('<rect x="3" y="5" width="18" height="16" rx="2"/>'
                          '<path d="M3 10h18M8 3v4M16 3v4"/><path d="M8 14h3v3H8z"/>')
PICTO_CARTE = _picto('<rect x="3" y="5" width="18" height="14" rx="2"/>'
                     '<circle cx="9" cy="11" r="2"/><path d="M6 16c.8-1.6 5.2-1.6 6 0"/>'
                     '<path d="M14 10h4M14 13h4"/>')
PICTO_PROCURATION = _picto('<circle cx="8" cy="7" r="3"/><path d="M2 20c0-3.3 2.7-6 6-6"/>'
                           '<path d="M14 17h7M18 14l3 3-3 3"/>')
PICTO_MONDE = _picto('<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/>'
                     '<path d="M12 3c2.5 2.6 2.5 15.4 0 18M12 3c-2.5 2.6-2.5 15.4 0 18"/>')

STYLE = """
.dossier .une h1{font-size:2.1rem}
.dossier .une{display:flex;gap:24px;align-items:center;flex-wrap:wrap}
.dossier .une > div{flex:1 1 420px;min-width:0}
.facade{flex:0 1 260px;width:100%;max-width:300px;height:auto;margin:0 auto 18px}
.picto{width:1.5em;height:1.5em;flex:none;color:var(--accent)}
ul.pictos{list-style:none;padding:0}
ul.pictos li{display:flex;gap:12px;align-items:flex-start;margin:0 0 12px}
.scenarios h3{display:flex;gap:8px;align-items:center}
.scenarios .si{border-top-style:dashed}
.citation{margin:10px 0 0;padding-left:10px;border-left:3px solid var(--trait);
color:var(--doux);font-style:italic}
ol.calendrier{list-style:none;padding:0;margin:20px 0 8px;display:grid;
grid-template-columns:repeat(5,1fr);position:relative}
ol.calendrier::before{content:"";position:absolute;left:10%;right:10%;top:11px;height:3px;
background:var(--accent);opacity:.35}
ol.calendrier li{position:relative;text-align:center;padding:0 6px}
ol.calendrier li::before{content:"";display:block;width:22px;height:22px;margin:0 auto 8px;
border-radius:50%;background:var(--accent);border:3px solid var(--fond);position:relative}
ol.calendrier li.si::before{background:var(--fond);border:3px dashed var(--accent)}
ol.calendrier b{display:block;font-size:1.05rem;color:var(--accent)}
ol.calendrier span{display:block;font-size:.85rem;color:var(--doux);line-height:1.35}
@media(max-width:640px){.facade{max-width:170px}
ol.calendrier{grid-template-columns:1fr;gap:14px}
ol.calendrier::before{left:10px;right:auto;top:6px;bottom:6px;width:3px;height:auto}
ol.calendrier li{text-align:left;padding-left:36px}
ol.calendrier li::before{position:absolute;left:0;top:0;margin:0}}
.chiffres{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;
margin:18px 0 6px}
.chiffres div{background:var(--surface);border:1px solid var(--trait);border-radius:12px;
padding:12px 14px}
.chiffres b{display:block;font-size:1.5rem;line-height:1.2;color:var(--accent)}
.chiffres span{font-size:.85rem;color:var(--doux)}
.scenarios{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;
margin:14px 0}
.scenarios div{background:var(--surface);border:1px solid var(--trait);border-radius:12px;
padding:14px 16px;border-top:4px solid var(--accent)}
.scenarios h3{margin:0 0 6px}
.scenarios p{margin:0}
table.effectifs{width:100%}
table.effectifs td.n{text-align:right;font-variant-numeric:tabular-nums;width:3.5em}
table.effectifs td.b{width:42%}
.seuil{position:relative;height:10px;border-radius:5px;background:var(--jauge)}
.seuil span{position:absolute;left:0;top:0;bottom:0;border-radius:5px}
.hemi-majorite{max-width:600px}
.hemi-majorite img{width:100%;height:auto;display:block}
.serre{border-left:4px solid var(--abstention);padding:10px 14px;background:var(--surface);
border-radius:0 10px 10px 0}
.faq h3{margin-top:22px}
.faq p{margin-top:4px}
"""


def donnees(site_url):
    """Données structurées (schema.org) : un article daté, publié par le site."""
    j, m, a = VERIFIE_LE.split("/")
    return {"@context": "https://schema.org", "@type": "Article",
            "headline": "Présidentielle 2027 : faudra-t-il aussi réélire nos députés ?",
            "description": DESCRIPTION, "inLanguage": "fr",
            "datePublished": PUBLIE_LE, "dateModified": f"{a}-{m}-{j}",
            "mainEntityOfPage": f"{site_url}/{CHEMIN}",
            "image": f"{site_url}/partage.png",
            "publisher": {"@type": "Organization", "name": "Mon député",
                          "url": f"{site_url}/"}}


def _lien(cle, sources=SOURCES):
    titre, url = sources[cle]
    return f'<a href="{escape(url)}" rel="noopener">{escape(titre)}</a>'


def composition(db, date):
    """Députés en mandat à la date donnée, dans l'ordre des sièges, et leurs
    groupes : (deputes, {groupe: (sigle, libellé, couleur)})."""
    deputes = hemicycle.composition(db, None, date)
    for d in deputes:
        d["categorie"] = "pour"   # point plein : ici, seule compte la couleur du groupe
    return deputes, hemicycle.groupes(db, [d["groupe_uid"] for d in deputes])


def dessin(deputes, infos):
    """SVG de l'hémicycle actuel, avec l'axe qui sépare les deux moitiés."""
    svg, _, _, _, par_groupe = hemicycle.dessiner(
        deputes, {g: i[2] for g, i in infos.items()})
    x, y = hemicycle.CENTRE_X, hemicycle.CENTRE_Y
    axe = (f'<line x1="{x}" y1="{y + 2}" x2="{x}" y2="1" stroke="#1c1f26" stroke-width=".6"'
           ' stroke-dasharray="2 1.5"/>')
    return svg.replace("</svg>", axe + "</svg>"), par_groupe


def vote_le_plus_serre(db):
    """Scrutin solennel au plus faible écart entre pour et contre (le plus récent
    en cas d'égalité), ou None."""
    return db.execute("""
        SELECT numero, date, titre, sort, nb_pour, nb_contre FROM scrutins
        WHERE type_vote = ? AND nb_pour IS NOT NULL AND nb_contre IS NOT NULL
        ORDER BY abs(nb_pour - nb_contre), date DESC, numero DESC LIMIT 1""",
                      (indicateurs.SOLENNEL,)).fetchone()


def _tableau(par_groupe, infos):
    lignes = []
    for g in sorted(par_groupe, key=lambda g: -g["compte"]["pour"]):
        sigle, libelle, couleur = infos.get(g["uid"], ("?", "Sans groupe connu",
                                                       hemicycle.SANS_GROUPE))
        n = g["compte"]["pour"]
        largeur = min(100, round(100 * n / MAJORITE, 1))
        lignes.append(
            f'<tr><td><span class="hemi-pastille" style="background:{escape(couleur)}"'
            f' aria-hidden="true"></span>{escape(libelle)}'
            + (f' <span class="doux">({escape(sigle)})</span>' if sigle != libelle else "")
            + f'</td><td class="n">{n}</td><td class="b"><div class="seuil"'
              f' title="{n} sur les {MAJORITE} sièges de la majorité absolue">'
              f'<span style="width:{largeur}%;background:{escape(couleur)}"></span></div>'
              f'</td></tr>')
    return ('<table class="effectifs"><thead><tr><th>Groupe</th><th>Députés</th>'
            f'<th>Distance à la majorité absolue ({MAJORITE})</th></tr></thead>'
            f'<tbody>{"".join(lignes)}</tbody></table>')


def contenu(db, fraicheur, date, sources_site, exemple_lettre=False):
    """HTML de la page. date : AAAA-MM-JJ, pour la composition de l'Assemblée.
    sources_site : sources déjà citées par le site (Constitution, durée du mandat)."""
    deputes, infos = composition(db, date)
    _, par_groupe = dessin(deputes, infos)
    en_mandat = len(deputes)
    vacants = max(0, SIEGES - en_mandat)
    premier = max(par_groupe, key=lambda g: g["compte"]["pour"]) if par_groupe else None
    nom_premier = infos.get(premier["uid"], ("?", "?", ""))[1] if premier else ""
    n_premier = premier["compte"]["pour"] if premier else 0
    groupes_constitues = sum(1 for g in par_groupe
                             if infos.get(g["uid"], ("NI",))[0] not in ("NI", "?"))

    def source(cle):
        titre, url = sources_site[cle]
        return f'<a href="{escape(url)}" rel="noopener">{escape(titre)}</a>'

    serre = vote_le_plus_serre(db)
    paragraphe_serre = ""
    if serre:
        ecart = abs(serre["nb_pour"] - serre["nb_contre"])
        sujet = fiche.majuscule(serre["titre"] or "").rstrip(". ").replace("'", "’")
        sujet = sujet[:1].lower() + sujet[1:]
        paragraphe_serre = (
            f'<p class="serre">Certains textes se jouent à quelques voix. Le '
            f'{fiche.jour(serre["date"])}, le vote sur {escape(sujet)} s’est conclu par '
            f'{serre["nb_pour"]} voix pour et {serre["nb_contre"]} contre : {ecart} voix '
            f'd’écart ({escape(serre["sort"] or "")}, <a href="{fiche.URL_SCRUTIN.format(serre["numero"])}"'
            f' rel="noopener">scrutin n° {serre["numero"]}</a>). C’est le vote solennel le plus'
            ' serré de la législature.</p>')

    lien_exemple = ('<a class="bouton" href="exemple-lettre.html">Voir un exemple de lettre</a>'
                    if exemple_lettre else "")
    return f"""<div class="dossier">
<div class="une">
<div>
<p class="surtitre">Élections 2027 · faits vérifiés le {VERIFIE_LE}</p>
<h1>Présidentielle 2027 : faudra-t-il aussi réélire nos députés ?</h1>
<p class="accroche">Au printemps 2027, les Français choisiront leur président. Mais une autre
 question se pose déjà : faudra-t-il, quelques semaines plus tard, élire aussi de nouveaux
 députés&nbsp;? Personne ne peut le dire aujourd’hui. Tout dépendra d’une décision, celle du
 prochain président.</p>
<p class="accroche">Une chose est certaine : les 577 députés écrivent et votent, avec les
 sénateurs, les lois qui touchent votre quotidien : impôts, santé, travail, école… Et ceux qui siègent aujourd’hui sont peut-être ceux
 qui vous demanderont à nouveau votre voix, en 2027 ou en 2029. <b>Savez-vous ce qu’a fait le
 vôtre depuis 2024&nbsp;?</b></p>
<div class="actions" style="margin-bottom:20px"><a class="bouton plein" href="./">Trouver mon
 député</a></div>
</div>
{FACADE}
</div>

<ol class="calendrier" aria-label="Le calendrier électoral">
<li><b>11 avril 2027</b><span>1er tour de la présidentielle</span></li>
<li><b>25 avril 2027</b><span>2d tour de la présidentielle</span></li>
<li><b>13 mai 2027</b><span>fin du mandat d’Emmanuel Macron, à minuit</span></li>
<li class="si"><b>Juin 2027&nbsp;?</b><span>législatives, seulement en cas de dissolution</span></li>
<li><b>2029</b><span>législatives, sans dissolution</span></li>
</ol>
<p class="doux petit">Cercle plein : date prévue. Cercle en pointillés : seulement si le nouveau
 président dissout l’Assemblée.</p>

<h2>Présidentielle 2027 : quelles sont les dates&nbsp;?</h2>
<p>Le premier tour aura lieu le <b>dimanche 11 avril 2027</b>, le second le <b>dimanche 25 avril
 2027</b>. Dans certains territoires, on votera la veille, le samedi, pour tenir compte du
 décalage horaire : les samedis 10 et 24 avril ({_lien("dates")}). Fixées d’abord aux 18 avril
 et 2 mai, ces dates ont été avancées d’une semaine, a annoncé l’Élysée le 23/12/2026
 ({_lien("lcp_dates")}). Le mandat d’Emmanuel Macron, commencé le 14 mai 2022, s’achève le
 13 mai 2027 à minuit : la passation de pouvoirs avec son successeur a lieu en pratique le
 14 mai ({_lien("cdj_mandat")}).</p>
<p>Emmanuel Macron ne pourra pas se représenter : la Constitution interdit d’exercer plus de
 deux mandats consécutifs (article 6, {source("constitution")}).</p>
<p><b>Mais la présidentielle n’élit aucun député.</b> Le 25 avril 2027 au soir, l’Assemblée
 nationale élue en juillet 2024 sera toujours là, avec ses 577 sièges et ses équilibres. Sauf si
 le nouveau président en décide autrement.</p>

<h2>Faudra-t-il élire de nouveaux députés en 2027&nbsp;?</h2>
<p>La réponse honnête : on ne le sait pas encore. Deux scénarios sont possibles, et aucun n’est
 écrit d’avance.</p>
<div class="scenarios">
<div><h3>{PICTO_CALENDRIER} Sans dissolution</h3><p>Les prochaines élections législatives ont lieu en
 <b>2029</b>, au terme normal du mandat des députés ({_lien("dates")} ;
 {source("duree_mandat")}).</p></div>
<div class="si"><h3>{PICTO_URNE} Avec une dissolution</h3><p>Les Français élisent de nouveaux députés <b>20 à 40 jours
 plus tard</b>. Si le nouveau président dissolvait l’Assemblée dès son entrée en fonctions, le
 14 mai, des législatives pourraient avoir lieu début juin 2027, environ six semaines après le
 second tour de la présidentielle (article 12, {source("constitution")}).</p>
<p class="citation">« Quel que soit le résultat de l’élection présidentielle du printemps, tous
 les députés s’attendent à une dissolution de l’Assemblée nationale dans la foulée », écrivait
 Le Monde le 15/11/2026 ({_lien("monde_carte")}).</p></div>
</div>

<h3>Qu’est-ce qu’une dissolution&nbsp;?</h3>
<p>C’est un pouvoir que la Constitution donne au seul président de la République (article 12,
 {source("constitution")}) : mettre fin avant son terme au mandat de tous les députés, et rendre
 la parole aux électeurs.</p>
<ul>
<li>Le président décide seul, après avoir consulté le Premier ministre et les présidents de
 l’Assemblée nationale et du Sénat.</li>
<li>Les élections ont lieu 20 jours au moins et 40 jours au plus après la dissolution.</li>
<li>Il ne peut pas y avoir de nouvelle dissolution dans l’année qui suit ces élections. Pour
 l’Assemblée élue en juillet 2024, ce délai est écoulé depuis juillet 2025.</li>
<li>Le Sénat n’est pas concerné.</li>
</ul>

<h3>Ce que nous apprend l’histoire</h3>
<p>Une dissolution juste après une présidentielle n’aurait rien d’inédit. François Mitterrand
 l’a fait deux fois, dès son élection en 1981 puis dès sa réélection en 1988, pour chercher une
 majorité à l’Assemblée, élue auparavant à droite. En 1981, les électeurs lui ont donné une
 majorité absolue. En 1988, pas tout à fait : la gauche n’a obtenu que 275 sièges sur 575, une
 majorité relative.</p>
<p>Mais une dissolution n’est jamais une garantie. En 1997, celle décidée par Jacques Chirac a
 donné la majorité à l’opposition, et ouvert cinq ans de cohabitation. Et en 2024, les élections
 qui ont suivi la dissolution n’ont donné de majorité absolue à personne.</p>
<p>Depuis le passage au quinquennat, adopté par référendum en 2000, les législatives avaient
 lieu quelques semaines après la présidentielle : c’était le cas en 2002, 2007, 2012, 2017 et
 2022. La dissolution de 2024 a rompu ce calendrier ; c’est pourquoi la question se pose en 2027
 ({_lien("lcp_dissolutions")} ; {_lien("ps_dissolutions")}).</p>

<h3>Et les circonscriptions&nbsp;?</h3>
<p>Elles ne changeraient pas pour des législatives en 2027. La carte actuelle, redessinée en
 2009, repose sur la population de 2006 ; si des législatives avaient lieu en juin 2027, c’est
 elle qui servirait. Un redécoupage, qui doit être voté par le Parlement, pourrait être un sujet
 pour la législature suivante ({_lien("monde_carte")}). Votre adresse vous mène donc aujourd’hui
 à la même circonscription qu’en 2024.</p>

<h2>L’Assemblée d’aujourd’hui : aucune majorité absolue</h2>
<figure class="hemi-majorite"><img src="{DESSIN}" width="600" height="312" alt="Hémicycle de
 l’Assemblée nationale : {en_mandat} députés en mandat, {vacants} sièges vacants, colorés selon
 leur groupe."><figcaption class="doux petit">Chaque point est un député, à la couleur de son
 groupe, rangé dans l’ordre des sièges (la gauche de l’hémicycle à gauche). Le trait marque le
 milieu : il faut {MAJORITE} sièges pour une majorité absolue.</figcaption></figure>
<p>Aucun groupe ne dispose de la majorité absolue, fixée à {MAJORITE} sièges : le premier,
 {escape(nom_premier)}, compte {n_premier} députés. L’Assemblée
 compte {en_mandat} députés en mandat, répartis en {groupes_constitues}
 {"groupe" if groupes_constitues == 1 else "groupes"} et des non-inscrits{f", et {vacants} sièges vacants" if vacants else ""}.</p>
{_tableau(par_groupe, infos)}
<p class="doux petit">Effectifs calculés à partir des données ouvertes de l’Assemblée nationale,
 à jour au {escape(fraicheur or "date inconnue")}. Ils évoluent au fil des démissions, des
 élections partielles et des changements de groupe.</p>
<p>Dans une Assemblée où personne ne décide seul, chaque voix compte, y compris celle de votre
 député.</p>
{paragraphe_serre}

<h2>Comment voter</h2>
<p>Qu’il s’agisse de la présidentielle ou d’éventuelles législatives, une règle : ne pas
 attendre la dernière semaine.</p>
<ul class="pictos">
<li>{PICTO_CARTE}<div><b>Être inscrit sur les listes électorales</b> : en ligne, en mairie ou par courrier, avant
 une date limite fixée pour chaque élection (par courrier, la mairie doit recevoir le dossier au
 plus tard le 6e vendredi avant le premier tour). À 18 ans, l’inscription est en principe
 automatique ({_lien("inscription")}).</div></li>
<li>{PICTO_PROCURATION}<div><b>Voter par procuration</b> si vous êtes absent : en ligne sur Maprocuration puis au
 commissariat ou à la gendarmerie, ou entièrement en ligne avec une identité numérique certifiée
 France Identité, au plus tard le vendredi précédant chaque tour, à minuit
 ({_lien("procuration")}).</div></li>
<li>{PICTO_MONDE}<div><b>Vous vivez à l’étranger&nbsp;?</b> Votre député dépend de la liste sur laquelle vous êtes
 inscrit : choisissez votre pays sur la <a href="./">page d’accueil</a> (« J’habite à
 l’étranger »).</div></li>
</ul>

<div class="appel-lettre">
<div><h2>Ne découvrez pas votre député pendant la campagne</h2>
<p>Une élection, c’est quelques minutes dans l’isoloir pour juger des années de mandat. Pour
 voter en connaissance de cause, mieux vaut savoir dès maintenant ce qu’il a fait.</p></div>
<a class="bouton" href="./">Trouver mon député</a>
</div>
<p>Mon député rassemble ce que l’Assemblée publie, mais que personne n’a le temps de
 chercher :</p>
<ul>
<li><b>ses votes</b> sur les textes importants, et les fois où il s’est écarté de son groupe ;</li>
<li><b>ses amendements</b> et ce qu’ils sont devenus ;</li>
<li><b>ses interventions</b> en séance et <b>sa présence</b> en commission, telle que
 l’Assemblée l’enregistre, comparées à celles des autres députés ;</li>
<li><b>une lettre</b>, chaque semaine ou chaque mois, centrée sur les sujets que vous
 choisissez ;</li>
<li><b>la possibilité de lui écrire</b>, et de l’interroger sur un vote précis.</li>
</ul>
<p class="serre"><b>Vous n’êtes pas d’accord avec un vote&nbsp;?</b> Sur la fiche de votre député,
 chaque vote important porte un lien « L’interroger sur ce vote » : un message prêt à compléter,
 qui part de votre propre messagerie. Ce site ne le voit pas.</p>
<p>Aucune note, aucun classement : des faits, tirés des données officielles, et la même règle
 pour tous les députés (<a href="methodologie.html">Méthodologie</a>).</p>
<div class="actions"><a class="bouton plein" href="./">Trouver mon député</a>{lien_exemple}</div>

<h2>Questions fréquentes</h2>
<div class="faq">
<h3>Quand a lieu la présidentielle de 2027&nbsp;?</h3>
<p>Le dimanche 11 avril 2027 pour le premier tour et le dimanche 25 avril 2027 pour le second.
 Dans certains territoires, on vote la veille.</p>
<h3>Y aura-t-il des élections législatives en 2027&nbsp;?</h3>
<p>Seulement si le président élu dissout l’Assemblée nationale. Ce n’est pas automatique : il
 peut aussi la conserver jusqu’à son terme.</p>
<h3>Quand auront lieu les prochaines élections législatives&nbsp;?</h3>
<p>En 2029, sauf dissolution d’ici là. En cas de dissolution, elles ont lieu 20 à 40 jours
 après.</p>
<h3>Le président peut-il dissoudre l’Assemblée quand il le veut&nbsp;?</h3>
<p>Presque : il doit consulter le Premier ministre et les présidents des deux assemblées, et ne
 peut pas dissoudre dans l’année qui suit des élections législatives provoquées par une
 dissolution (article 12 de la Constitution).</p>
<h3>Les circonscriptions vont-elles changer avant les prochaines législatives&nbsp;?</h3>
<p>Pas pour d’éventuelles législatives en 2027 : la carte de 2009 resterait en vigueur. Un
 redécoupage pourrait être envisagé ensuite ; il devrait être voté par le Parlement.</p>
<h3>Combien faut-il de députés pour avoir la majorité absolue&nbsp;?</h3>
<p>{MAJORITE} sur {SIEGES}. Aujourd’hui, aucun groupe n’en dispose.</p>
<h3>Mon député actuel sera-t-il candidat&nbsp;?</h3>
<p>Personne ne le sait encore : chaque député décide de se représenter ou non, et les
 candidatures ne sont connues qu’à l’approche du scrutin. Ce que vous pouvez savoir dès
 maintenant, c’est ce qu’il a fait de son mandat.</p>
<h3>Comment savoir comment vote mon député&nbsp;?</h3>
<p>L’Assemblée publie chaque vote. Mon député les rassemble sur la fiche de chaque député, avec
 un lien vers chaque scrutin officiel.</p>
<h3>Puis-je écrire à mon député&nbsp;?</h3>
<p>Oui. Sa fiche donne son adresse officielle et vous aide à rédiger le message, qui part de
 votre propre messagerie. Sous chaque vote important, le lien « L’interroger sur ce vote »
 prépare un message sur ce vote précis.</p>
</div>
<p class="doux petit">Faits juridiques et dates vérifiés le {VERIFIE_LE}. Ce site n’est pas un
 site officiel ; seuls les textes officiels font foi.</p>
</div>"""
