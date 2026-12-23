"""Tests de l'avertissement émis quand le nom d'un logger masque un attribut de LogManager."""
import os
import tempfile
import unittest
import warnings

from debug_sys import Logger, LogManager


class TestNomsMasquants(unittest.TestCase):
    def setUp(self):
        """Prépare un chemin de fichier log dans un dossier temporaire."""
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.fichier = os.path.join(dossier.name, "a.log")

    def test_constructeur_avertit(self):
        """Le constructeur avertit et le logger reste accessible entre crochets."""
        logger = Logger(self.fichier)
        with self.assertWarnsRegex(UserWarning, r"manager\['log'\]") as contexte:
            manager = LogManager(log=logger)
        self.assertEqual(contexte.filename, __file__)
        self.assertIs(manager["log"], logger)
        self.assertTrue(callable(manager.log))

    def test_add_logger_avertit(self):
        """add_logger avertit et le logger reste accessible entre crochets."""
        manager = LogManager()
        with self.assertWarnsRegex(UserWarning, r"manager\['log'\]") as contexte:
            manager.add_logger("log", self.fichier)
        self.assertEqual(contexte.filename, __file__)
        self.assertEqual(manager["log"].file, self.fichier)

    def test_attribut_d_instance_avertit(self):
        """L'attribut 'loggers', qui n'est pas une méthode, est aussi signalé."""
        with self.assertWarns(UserWarning):
            LogManager(loggers=Logger(self.fichier))
        with self.assertWarns(UserWarning):
            LogManager().add_logger("loggers", self.fichier)

    def test_nom_libre_sans_avertissement(self):
        """Un nom libre n'avertit pas, même quand on remplace volontairement un logger existant."""
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            manager = LogManager(Logger(self.fichier), app=Logger(self.fichier))
            del manager.loggers["app"]
            manager.add_logger("app", self.fichier)
            manager.add_logger("LOG", self.fichier)
        self.assertIs(manager.app, manager["app"])


if __name__ == "__main__":
    unittest.main()
