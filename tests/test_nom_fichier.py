"""Tests du nom du fichier créé par le constructeur de Logger."""
import os
import tempfile
import unittest

from debug_sys.logger import Logger


class TestNomFichier(unittest.TestCase):
    """Vérifie que le fichier initialisé est bien celui où sont écrits les messages."""

    def setUp(self):
        """Prépare un dossier temporaire vide."""
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.dossier = temporaire.name

    def _chemin(self, nom):
        """Donne le chemin d'un fichier du dossier temporaire."""
        return os.path.join(self.dossier, nom)

    def _lire(self, nom):
        """Lit un fichier du dossier temporaire."""
        with open(self._chemin(nom), encoding="utf-8") as fichier:
            return fichier.read()

    def test_cree_uniquement_le_fichier_log(self):
        for nom in ("foo", "bar.log"):
            with self.subTest(nom=nom), tempfile.TemporaryDirectory() as dossier:
                logger = Logger(os.path.join(dossier, nom))
                logger.log("INFO", "bonjour")

                attendu = nom.removesuffix(".log") + ".log"
                self.assertEqual(os.listdir(dossier), [attendu])
                with open(os.path.join(dossier, attendu), encoding="utf-8") as fichier:
                    lignes = fichier.read().splitlines()
                self.assertEqual(len(lignes), 2)
                self.assertIn("INITIALISATION DU LOGGER", lignes[0])
                self.assertIn("bonjour", lignes[1])

    def test_fichier_homonyme_sans_extension_intact(self):
        with open(self._chemin("foo"), "w", encoding="utf-8") as fichier:
            fichier.write("données")

        Logger(self._chemin("foo")).log("INFO", "bonjour")

        self.assertEqual(self._lire("foo"), "données")
        self.assertIn("INITIALISATION DU LOGGER", self._lire("foo.log"))

    def test_fichier_log_existant_conserve(self):
        with open(self._chemin("foo.log"), "w", encoding="utf-8") as fichier:
            fichier.write("ancien\n")

        Logger(self._chemin("foo"))

        self.assertEqual(os.listdir(self.dossier), ["foo.log"])
        self.assertEqual(self._lire("foo.log"), "ancien\n")


if __name__ == "__main__":
    unittest.main()
