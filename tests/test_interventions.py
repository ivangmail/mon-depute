"""Recherche dans les interventions d'un député (feuille de route, point 4.4)."""

import json
import os
import tempfile
import unittest

from collecte import chargeurs, interventions, site, themes
from tests.test_chargeurs import archive, base_indicateurs


def base_interventions(dossier):
    """La petite base des indicateurs, avec deux textes et des interventions :
    texte n° 12 (DLA, commission des lois) et n° 30 (DLB, sans commission)."""
    db = base_indicateurs(dossier)
    db.executemany("INSERT INTO dossiers (uid, titre, commission_fond) VALUES (?,?,?)", [
        ("DLA", "proposition de loi sur la justice des mineurs", "C1"),
        ("DLB", "proposition de loi sur les communes", None)])
    db.executemany("INSERT INTO documents (uid, dossier_uid) VALUES (?,?)", [
        ("PIONANR5L17B0012", "DLA"), ("RAPPANR5L17B0013", "DLA"),
        ("PIONANR5L17BTA0030", "DLB"), ("PIONANR5L17B0030", "DLB")])
    db.executemany("INSERT INTO comptes_rendus (uid, date) VALUES (?,?)", [
        ("CR1", "2026-10-01"), ("CR2", "2026-10-02")])
    db.executemany(
        "INSERT INTO interventions (compte_rendu_uid, ordre, acteur_uid, qualite, role, sujet,"
        " nb_mots, texte, syceron, numeros_textes) VALUES (?,?,?,?,?,?,?,?,?,?)", [
            ("CR1", 1, "PA1", None, None, "Justice des mineurs", 4,
             "Les agriculteurs et la justice.", "101", "12 13"),
            ("CR1", 2, "PA1", None, "president", "Justice des mineurs", 2, "La parole est à…",
             "102", "12 13"),
            ("CR2", 1, "PA1", "rapporteure", None, "Justice des mineurs", 3, "Suite du débat.",
             "201", None),
            ("CR2", 2, "PA1", None, None, "Questions au gouvernement", 2, "Ma question.",
             "202", None),
            ("CR2", 3, "PA2", None, None, "Communes", 1, "Bravo !", "203", "30")])
    return db


class Numeros(unittest.TestCase):
    def test_numeros_annonces(self):
        self.assertEqual(chargeurs.numeros_textes(" (n° 1175 rectifié, 1187)"),
                         "1175 1187")
        self.assertEqual(chargeurs.numeros_textes(" (n[[o]] 0313)"), "313")
        self.assertIsNone(chargeurs.numeros_textes(""))
        self.assertIsNone(chargeurs.numeros_textes(None))

    def test_chargement_ancre_et_numeros(self):
        ns = "http://schemas.assemblee-nationale.fr/referentiel"
        para = ('<paragraphe ordre_absolu_seance="{0}" id_acteur="PA1" id_syceron="{1}">'
                '<orateurs><orateur><nom>Mme Durand</nom></orateur></orateurs>'
                '<texte>Texte {0}</texte></paragraphe>')
        xml = f"""<compteRendu xmlns="{ns}"><uid>CR1</uid><metadonnees>
<dateSeance>20261109160000000</dateSeance></metadonnees><contenu>
<point nivpoint="1" valeur=" (n[[o]] 12)"><texte>Justice</texte></point>
<point nivpoint="2">{para.format(1, "901")}</point>
<point nivpoint="1" valeur=""><texte>Questions</texte></point>
{para.format(2, "902")}
</contenu></compteRendu>"""
        with tempfile.TemporaryDirectory() as tmp:
            db = base_indicateurs(tmp)
            with db:
                chargeurs.charger_debats(db, [archive(tmp, "d.zip", {"CR1.xml": xml})])
            self.assertEqual([tuple(l) for l in db.execute(
                "SELECT sujet, syceron, numeros_textes FROM interventions ORDER BY ordre")],
                [("Justice", "901", "12"), ("Questions", "902", None)])
            db.close()


class Rubriques(unittest.TestCase):
    def test_sans_texte(self):
        r = interventions.rubrique_sans_texte
        self.assertEqual(r("Questions au Gouvernement (suite)"), interventions.QUESTIONS)
        self.assertEqual(r("Questions orales sans débat"), interventions.QUESTIONS)
        self.assertEqual(r("Motions de censure"), interventions.CENSURE)
        self.assertEqual(r("Déclaration du Gouvernement et débat"), interventions.DECLARATIONS)
        self.assertEqual(r("Débat sur la dette"), interventions.DECLARATIONS)
        self.assertEqual(r("Hommage"), interventions.AUTRES)
        self.assertEqual(r(None), interventions.AUTRES)
        # Les rubriques suivent les thèmes du site, sans doublon.
        self.assertEqual(interventions.RUBRIQUES[:len(themes.THEMES)], tuple(themes.THEMES))
        self.assertEqual(len(set(interventions.RUBRIQUES)), len(interventions.RUBRIQUES))


class Fichiers(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = base_interventions(self.tmp.name)
        self.libelles = os.path.join(self.tmp.name, "absent.csv")

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def test_rattachement(self):
        r = interventions.rattacher(self.db)
        self.assertEqual(r[("Justice des mineurs", "12 13")], "DLA")
        # Sans numéro, le point reprend le dossier du seul point de même titre.
        self.assertEqual(r[("Justice des mineurs", None)], "DLA")
        self.assertIsNone(r[("Questions au gouvernement", None)])
        # Un numéro de texte adopté (BTA) n'est pas un numéro de dépôt.
        self.assertEqual(r[("Communes", "30")], "DLB")

    def test_titre_ambigu_non_rattache(self):
        self.db.execute("INSERT INTO interventions (compte_rendu_uid, acteur_uid, sujet, texte,"
                        " numeros_textes) VALUES ('CR2', 'PA2', 'Justice des mineurs', 'x', '30')")
        self.assertIsNone(interventions.rattacher(self.db)[("Justice des mineurs", None)])

    def test_donnees_d_un_depute(self):
        index = interventions.Index(self.db, {"DLA"}, self.libelles, corrections={})
        d = interventions.donnees(self.db, "PA1", index)
        # Présidence exclue ; de la plus récente à la plus ancienne.
        self.assertEqual([x[7] for x in d["i"]],
                         ["Ma question.", "Suite du débat.", "Les agriculteurs et la justice."])
        rubriques = [d["r"][x[2]] for x in d["i"]]
        self.assertEqual(rubriques, [interventions.QUESTIONS, "Institutions, justice et sécurité",
                                     "Institutions, justice et sécurité"])
        question, suite, premiere = d["i"]
        self.assertEqual(question[5], -1)
        self.assertEqual(d["x"][premiere[5]],
                         ["Proposition de loi sur la justice des mineurs", "textes/dla.html"])
        self.assertEqual((premiere[3], premiere[4], premiere[0]), ("CR1", "101", "2026-10-01"))
        self.assertEqual(suite[6], "rapporteure")
        self.assertEqual(d["s"][premiere[1]], "Justice des mineurs")

    def test_texte_sans_page_ni_theme(self):
        index = interventions.Index(self.db, set(), self.libelles, corrections={})
        d = interventions.donnees(self.db, "PA2", index)
        self.assertEqual(d["x"], [["Proposition de loi sur les communes", ""]])
        self.assertEqual(d["r"], [interventions.AUTRES])

    def test_ecriture_et_section(self):
        index = interventions.Index(self.db, set(), self.libelles, corrections={})
        dossier = os.path.join(self.tmp.name, "site")
        os.makedirs(os.path.join(dossier, interventions.DOSSIER))
        ancien = os.path.join(dossier, interventions.DOSSIER, "pa999.json")
        open(ancien, "w").close()
        resume = interventions.ecrire(self.db, dossier, ["PA1", "PA3"], index)
        self.assertFalse(os.path.exists(ancien))
        with open(os.path.join(dossier, interventions.chemin("PA1")), encoding="utf-8") as f:
            self.assertEqual(len(json.load(f)["i"]), 3)
        self.assertEqual(resume["PA1"], (3, {interventions.QUESTIONS: 1,
                                             "Institutions, justice et sécurité": 2}))
        html = interventions.section("PA1", *resume["PA1"])
        self.assertIn('data-source="../interventions/pa1.json"', html)
        self.assertIn("Tous les thèmes (3)", html)
        self.assertIn("Institutions, justice et sécurité (2)", html)
        self.assertLess(html.index("Institutions"), html.index(interventions.QUESTIONS))
        self.assertNotIn("Défense", html)
        # Sans intervention, pas de bloc.
        self.assertEqual(resume["PA3"], (0, {}))
        self.assertEqual(interventions.section("PA3", *resume["PA3"]), "")

    def test_site(self):
        dossier = os.path.join(self.tmp.name, "site")
        chemins = site.generer(self.db, dossier, journal=lambda m: None)
        self.assertTrue(os.path.exists(os.path.join(dossier, "interventions", "pa1.json")))
        self.assertTrue(os.path.exists(os.path.join(dossier, interventions.SCRIPT)))
        with open(os.path.join(dossier, chemins["PA1"]), encoding="utf-8") as f:
            page = f.read()
        self.assertIn("Chercher dans ses interventions", page)
        self.assertIn('src="../interventions.js"', page)
        with open(os.path.join(dossier, "methodologie.html"), encoding="utf-8") as f:
            self.assertIn('id="interventions"', f.read())


if __name__ == "__main__":
    unittest.main()
