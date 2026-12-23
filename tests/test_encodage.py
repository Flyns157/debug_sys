"""Tests de l'encodage des fichiers de log et de leurs archives."""
import builtins
import os
import tempfile
import unittest
from unittest import mock

from debug_sys.logger import Logger

# En UTF-8, « ” » contient l'octet 0x9d, qui n'existe pas en cp1252.
MESSAGE = "Été à Nîmes : il a dit “bonjour”"


class TestEncodage(unittest.TestCase):
    """Simule un système dont l'encodage par défaut est cp1252, comme souvent sous Windows."""

    def setUp(self):
        """Prépare un dossier temporaire et remplace open() dans debug_sys.logger."""
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.fichier = os.path.join(temporaire.name, "test.log")
        self.archives = os.path.join(temporaire.name, "archives")
        os.mkdir(self.archives)

        self.ouvertures_sans_encodage = []
        remplacement = mock.patch("debug_sys.logger.open", self._open_cp1252, create=True)
        remplacement.start()
        self.addCleanup(remplacement.stop)

    def _open_cp1252(self, chemin, mode="r", buffering=-1, encoding=None, **options):
        """Ouvre en cp1252 et note l'appel quand aucun encodage n'est précisé."""
        if encoding is None and "b" not in mode:
            self.ouvertures_sans_encodage.append((chemin, mode))
            encoding = "cp1252"
        return builtins.open(chemin, mode, buffering, encoding, **options)

    def _lire(self, chemin):
        """Lit un fichier en UTF-8, sans passer par l'open() simulé."""
        with open(chemin, encoding="utf-8") as fichier:
            return fichier.read()

    def test_archive_conserve_les_caracteres_non_ascii(self):
        logger = Logger(self.fichier)
        logger.log("INFO", MESSAGE)
        contenu = self._lire(self.fichier)
        self.assertIn(MESSAGE, contenu)

        self.assertTrue(logger.clear_logs(saving_folder=self.archives))

        archives = os.listdir(self.archives)
        self.assertEqual(len(archives), 1)
        self.assertEqual(self._lire(os.path.join(self.archives, archives[0])), contenu)
        self.assertEqual(self._lire(self.fichier), "")

    def test_toutes_les_ouvertures_precisent_l_encodage(self):
        logger = Logger(self.fichier)
        logger.log("INFO", MESSAGE)
        with mock.patch("builtins.print"):
            logger.print_logs()
        logger.clear_logs(saving_folder=self.archives)

        self.assertEqual(self.ouvertures_sans_encodage, [])


if __name__ == "__main__":
    unittest.main()
