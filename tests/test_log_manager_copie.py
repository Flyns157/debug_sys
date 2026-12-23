"""Tests de la copie d'un LogManager et de l'accès à ses loggers par attribut."""
import copy
import os
import pickle
import tempfile
import unittest

from debug_sys.log_manager import LogManager


class TestCopieLogManager(unittest.TestCase):
    def setUp(self):
        """Crée un gestionnaire avec un logger, dans un dossier temporaire."""
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.gestionnaire = LogManager()
        self.gestionnaire.add_logger("app", os.path.join(dossier.name, "app.log"))

    def test_copie_donne_acces_aux_memes_loggers(self):
        """copy.copy() réussit et la copie partage les loggers de l'original."""
        copie = copy.copy(self.gestionnaire)

        self.assertIsInstance(copie, LogManager)
        self.assertIsNot(copie, self.gestionnaire)
        self.assertIs(copie.app, self.gestionnaire.app)
        self.assertIs(copie["app"], self.gestionnaire["app"])

    def test_copie_profonde_et_pickle(self):
        """deepcopy et pickle recréent aussi l'objet sans passer par __init__."""
        copies = {
            "deepcopy": copy.deepcopy(self.gestionnaire),
            "pickle": pickle.loads(pickle.dumps(self.gestionnaire)),
        }
        for methode, copie in copies.items():
            with self.subTest(methode=methode):
                self.assertIsNot(copie.app, self.gestionnaire.app)
                self.assertEqual(copie.app.file, self.gestionnaire.app.file)

    def test_attribut_inconnu_leve_attribute_error(self):
        """Un nom inconnu lève AttributeError, sur l'original comme sur la copie."""
        for objet in (self.gestionnaire, copy.copy(self.gestionnaire)):
            with self.assertRaisesRegex(AttributeError, "inconnu"):
                objet.inconnu

    def test_attribut_lu_avant_initialisation(self):
        """Avant __init__, tout attribut manquant lève AttributeError, même loggers."""
        vide = LogManager.__new__(LogManager)
        for nom in ("inconnu", "loggers"):
            with self.subTest(nom=nom), self.assertRaisesRegex(AttributeError, nom):
                getattr(vide, nom)


if __name__ == "__main__":
    unittest.main()
