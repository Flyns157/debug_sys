"""Tests de la création du dossier parent du fichier de log par le constructeur de Logger."""
import os
import tempfile
import unittest

from debug_sys.logger import Logger


class TestDossierParent(unittest.TestCase):
    """Vérifie que le fichier de log est créé, que son dossier existe ou non."""

    def setUp(self):
        """Prépare un dossier temporaire vide."""
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.dossier = temporaire.name

    def _verifier_log(self, chemin):
        """Crée un logger, y écrit un message et vérifie le contenu du fichier."""
        Logger(chemin).log("INFO", "bonjour")

        with open(chemin, encoding="utf-8") as fichier:
            lignes = fichier.read().splitlines()
        self.assertEqual(len(lignes), 2)
        self.assertIn("INITIALISATION DU LOGGER", lignes[0])
        self.assertIn("bonjour", lignes[1])

    def test_cree_un_dossier_manquant(self):
        self._verifier_log(os.path.join(self.dossier, "logs", "app.log"))

    def test_cree_plusieurs_niveaux_de_dossiers(self):
        self._verifier_log(os.path.join(self.dossier, "logs", "2026", "api", "app.log"))

    def test_dossier_existant_conserve(self):
        dossier = os.path.join(self.dossier, "logs")
        os.mkdir(dossier)
        with open(os.path.join(dossier, "autre.txt"), "w", encoding="utf-8"):
            pass

        self._verifier_log(os.path.join(dossier, "app.log"))

        self.assertCountEqual(os.listdir(dossier), ["app.log", "autre.txt"])

    def test_nom_de_fichier_sans_dossier(self):
        # contextlib.chdir n'existe qu'à partir de Python 3.11. Le retour au dossier initial
        # s'exécute avant la suppression du dossier temporaire, que Windows refuserait sinon.
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.dossier)
        self._verifier_log("app.log")

        self.assertEqual(os.listdir(self.dossier), ["app.log"])


if __name__ == "__main__":
    unittest.main()
