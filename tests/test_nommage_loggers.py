"""Tests du nommage des loggers passés au constructeur de LogManager."""
import os
import tempfile
import unittest

from debug_sys import Logger, LogManager


class TestNommageLoggers(unittest.TestCase):
    def setUp(self):
        """Place chaque test dans un dossier temporaire contenant les dossiers l et m."""
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        # Les nettoyages s'exécutent en ordre inverse : on quitte le dossier avant de le supprimer.
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(temporaire.name)
        os.mkdir("l")
        os.mkdir("m")

    def test_nom_sans_dossier_ni_extension(self):
        """Le nom est celui du fichier seul, en majuscules, quel que soit le chemin."""
        chemins = {
            "a.log": "A",
            "l/a.log": "A",
            "./l/a.log": "A",
            os.path.join("l", "a.log"): "A",
            os.path.abspath("a.log"): "A",
            "l/sans_extension": "SANS_EXTENSION",
            "l/app.2026.log": "APP.2026",
        }
        for chemin, nom in chemins.items():
            with self.subTest(chemin=chemin):
                self.assertEqual(list(LogManager(Logger(chemin)).loggers), [nom])

    def test_loggers_du_meme_dossier_tous_accessibles(self):
        """Deux fichiers d'un même dossier ne se remplacent pas."""
        a, b = Logger("./l/a.log"), Logger("./l/b.log")
        manager = LogManager(a, b)
        self.assertIs(manager.A, a)
        self.assertIs(manager.B, b)

    def test_meme_nom_de_fichier_leve_une_erreur(self):
        """L'erreur cite le nom en double et les deux fichiers."""
        with self.assertRaises(ValueError) as contexte:
            LogManager(Logger("l/a.log"), Logger("m/a.log"))
        for extrait in ("'A'", "l/a.log", "m/a.log"):
            self.assertIn(extrait, str(contexte.exception))

    def test_conflit_avec_un_mot_cle_leve_une_erreur(self):
        """Un logger positionnel ne remplace pas un logger passé par mot-clé."""
        with self.assertRaises(ValueError):
            LogManager(Logger("l/a.log"), A=Logger("m/b.log"))

    def test_mot_cle_garde_son_nom(self):
        """Le mot-clé sert de nom tel quel, même si deux fichiers s'appellent pareil."""
        a, b = Logger("l/a.log"), Logger("m/a.log")
        self.assertEqual(LogManager(a, autre=b).loggers, {"A": a, "autre": b})

    def test_add_logger_nom_deja_pris_leve_une_erreur(self):
        """L'erreur cite le nom et le fichier existant, dont le logger reste utilisable."""
        manager = LogManager()
        manager.add_logger("api", "l/a.log")
        existant = manager["api"]
        with self.assertRaises(ValueError) as contexte:
            manager.add_logger("api", "m/b.log")
        for extrait in ("'api'", "l/a.log"):
            self.assertIn(extrait, str(contexte.exception))
        self.assertIs(manager["api"], existant)
        self.assertFalse(os.path.exists("m/b.log"))
        manager.log("api", "INFO", "toujours actif")
        with open("l/a.log", encoding="UTF8") as fichier:
            self.assertIn("toujours actif", fichier.read())

    def test_add_logger_refuse_un_nom_du_constructeur(self):
        """Un logger passé au constructeur est protégé de la même façon."""
        a = Logger("l/a.log")
        manager = LogManager(a)
        with self.assertRaises(ValueError):
            manager.add_logger("A", "m/b.log")
        self.assertIs(manager.A, a)

    def test_remplacement_volontaire(self):
        """Retirer l'ancien logger permet de réutiliser son nom, sans toucher à son fichier."""
        manager = LogManager()
        manager.add_logger("api", "l/a.log")
        del manager.loggers["api"]
        manager.add_logger("api", "m/b.log")
        self.assertEqual(manager.api.file, "m/b.log")
        self.assertTrue(os.path.exists("l/a.log"))


if __name__ == "__main__":
    unittest.main()
