"""Recherche de textes et page de chaque texte (feuille de route, point 4.4)."""

import os
import tempfile
import unittest

from collecte import rattachements, surnoms, textes
from tests.test_chargeurs import base_indicateurs


def base_textes(dossier):
    """La petite base des indicateurs, avec des titres de scrutins réalistes :
    S1 et S4 portent sur l'ensemble d'un texte, S2 sur la première partie d'un
    budget, S3 sur un amendement."""
    db = base_indicateurs(dossier)
    db.executemany("INSERT INTO dossiers (uid, titre) VALUES (?,?)", [
        ("DLA", "Proposition de loi visant à lever les contraintes du métier d’agriculteur"),
        ("DLB", "Projet de loi de finances pour 2026"),
        ("DLC", "Projet de loi relatif à la protection des enfants")])
    for uid, dossier_uid, titre in [
            ("S1", "DLA", "l’ensemble de la proposition de loi visant à lever les contraintes "
                          "du métier d'agriculteur (texte de la commission mixte paritaire)."),
            ("S2", "DLB", "l'ensemble de la première partie du projet de loi de finances pour "
                          "2026 (première lecture)."),
            ("S3", "DLA", "l'amendement n° 12 de M. Martin à l'article 2"),
            ("S4", "DLC", "l'ensemble du projet de loi relatif à la protection des enfants "
                          "(première lecture).")]:
        db.execute("UPDATE scrutins SET titre = ?, dossier_uid = ?, nb_pour = 2, nb_contre = 0,"
                   " nb_abstentions = 0, nb_exprimes = 2 WHERE uid = ?", (titre, dossier_uid, uid))
    return db


def ecrire(dossier, nom, contenu):
    chemin = os.path.join(dossier, nom)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(contenu)
    return chemin


class Surnoms(unittest.TestCase):
    def test_lecture_et_refus(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv = ecrire(tmp, "s.csv", "# commentaire\ndossier;statut;surnom;titre_officiel\n"
                         "DLA;validé;loi  Machin;t\nDLA;validé;loi Machin;t\nDLA;proposé;loi Truc;t\n"
                         "DLC;validé;loi Bidule;t\n")
            self.assertEqual(surnoms.valides(csv), {"DLA": ["loi Machin"], "DLC": ["loi Bidule"]})
            for faute in ("DLA;accepté;loi X;t", "pas un dossier;validé;loi X;t",
                          "DLA;validé;;t", "DLA;validé;" + "x" * 61 + ";t"):
                ecrire(tmp, "s.csv", "dossier;statut;surnom;titre_officiel\n" + faute + "\n")
                with self.assertRaises(ValueError):
                    surnoms.lire(csv)
            self.assertEqual(surnoms.lire(os.path.join(tmp, "absent.csv")), [])

    def test_fichier_livre(self):
        # Le fichier livré se lit ; la loi Duplomb y est, validée le 01/12/2026.
        self.assertIn("loi Duplomb", surnoms.valides()["DLR5L17N50819"])


class RattachementsAnciensScrutins(unittest.TestCase):
    def test_fichier_livre(self):
        lus = rattachements.lire()
        self.assertEqual(lus[2957], "DLR5L17N50819")   # loi Duplomb, texte de la CMP
        # Loi ordinaire et loi organique homonymes, votées le même jour.
        self.assertEqual(lus[1303], "DLR5L15N43846")
        self.assertEqual(lus[1304], "DLR5L17N50579")


class Textes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = base_textes(self.tmp.name)
        self.surnoms = ecrire(self.tmp.name, "s.csv", "dossier;statut;surnom;titre_officiel\n"
                              "DLA;validé;loi Duplomb;t\nDLC;proposé;loi Truc;t\n")
        self.libelles = ecrire(self.tmp.name, "l.csv", "dossier;statut;libelle;titre_officiel\n"
                               "DLC;validé;Protéger les enfants;t\n")

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def lister(self):
        return textes.lister(self.db, self.surnoms, self.libelles)

    def test_outils(self):
        self.assertEqual(textes.cle_recherche("Loi Duplomb :", "l’Agriculteur"),
                         "loi duplomb l agriculteur")
        self.assertEqual(textes.lecture("l'ensemble du texte (texte de la commission mixte "
                                        "paritaire)."), "texte de la commission mixte paritaire")
        self.assertEqual(textes.lecture("l'ensemble du texte"), "")
        self.assertEqual(textes.chemin("DLR5L17N50819"), "textes/dlr5l17n50819.html")

    def test_liste_des_textes(self):
        liste = self.lister()
        # Ni l'amendement ni la première partie du budget : seuls S4 puis S1.
        self.assertEqual([(t["uid"], [s["numero"] for s in t["scrutins"]]) for t in liste],
                         [("DLC", [4]), ("DLA", [1])])
        dla, dlc = liste[1], liste[0]
        self.assertEqual(dla["surnoms"], ["loi Duplomb"])
        self.assertEqual(dlc["surnoms"], [])                    # surnom seulement proposé
        self.assertEqual(textes.nom(dlc), "Protéger les enfants")  # intitulé validé
        self.assertEqual(textes.nom(dla), dla["titre"])

    def test_vote_intitule_du_seul_nom_du_texte(self):
        # « la proposition de résolution… » est un vote sur le texte entier ;
        # « l'article unique de… » n'est pas retenu (À DÉCIDER).
        self.db.executemany("INSERT INTO dossiers (uid, titre) VALUES (?,?)",
                            [("DLD", "Résolution D"), ("DLE", "Proposition de loi E")])
        self.db.executemany(
            "INSERT INTO scrutins (uid, numero, date, titre, dossier_uid) VALUES (?,?,?,?,?)",
            [("S5", 5, "2025-08-01", "la proposition de résolution visant à D (article 34-1 "
                                     "de la Constitution).", "DLD"),
             ("S6", 6, "2025-08-02", "le projet de loi autorisant l’approbation de F "
                                     "(première lecture).", "DLD"),
             ("S7", 7, "2025-08-03", "l'article unique de la proposition de loi E "
                                     "(première lecture).", "DLE")])
        liste = {t["uid"]: [s["numero"] for s in t["scrutins"]] for t in self.lister()}
        self.assertEqual(liste["DLD"], [5, 6])
        self.assertNotIn("DLE", liste)

    def test_page_de_recherche(self):
        html = textes.page_recherche(self.lister())
        self.assertIn('data-q="proposition de loi visant a lever les contraintes du metier d '
                      'agriculteur loi duplomb"', html)
        self.assertIn('href="textes/dla.html"', html)
        self.assertIn("Aussi appelé « loi Duplomb »", html)
        self.assertIn("Titre officiel : Projet de loi relatif", html)
        self.assertIn("2 textes", html)
        self.assertIn('src="textes.js"', html)

    def test_position_du_groupe(self):
        compte = {"pour": 6, "contre": 3, "abstention": 1, "sans": 2}
        self.assertIn("Pour", textes.position_groupe(compte, ("pour", True), "UN"))
        self.assertIn("(60 %)", textes.position_groupe(compte, ("pour", True), "UN"))
        self.assertEqual(textes.position_groupe(compte, ("pour", False), "UN"), "Partagé")
        self.assertEqual(textes.position_groupe(compte, None, "UN"), "Partagé")  # égalité
        self.assertIn("Pas de groupe", textes.position_groupe(compte, ("pour", True), "NI"))
        vide = dict.fromkeys(textes.COLONNES, 0)
        self.assertIn("Aucun vote", textes.position_groupe(vide, None, "UN"))

    def test_methodologie_periode_couverte(self):
        from collecte import site
        html = site.methodologie(self.db)
        self.assertIn("<b>Période couverte :</b>", html)
        self.assertIn("depuis\n le 10/01/2025, date du premier scrutin public publié", html)

    def test_page_d_un_texte(self):
        liste = {t["uid"]: t for t in self.lister()}
        chemins = {"PA1": "deputes/ada-durand.html", "PA2": "deputes/leo-martin.html"}
        titre, description, html = textes.page_texte(self.db, liste["DLA"], chemins,
                                                      "2026-12-01")
        self.assertEqual(titre, liste["DLA"]["titre"])
        self.assertIn("Aussi appelé « loi Duplomb ».", html)
        self.assertIn("Vote du 10/01/2025 : texte de la commission mixte paritaire", html)
        # Le groupe UN a voté pour à l'unanimité ; le non-inscrit n'a pas voté.
        self.assertIn('<span class="pos pour">Pour</span> <small class="doux">(100 %)</small>',
                      html)
        self.assertIn("Pas de groupe", html)
        self.assertIn('<a href="../deputes/ada-durand.html">Ada Durand</a>', html)
        self.assertIn("N’a pas voté (1) :</b> Max Roux", html)  # pas de fiche : sans lien
        self.assertNotIn("Zoé Petit", html)                      # pas encore députée
        self.assertIn('href="../textes.html"', html)
        # S4 : groupe à égalité, donc partagé.
        _, _, html = textes.page_texte(self.db, liste["DLC"], chemins, "2026-12-01")
        self.assertIn("<td>Partagé</td>", html)


if __name__ == "__main__":
    unittest.main()
