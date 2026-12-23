"""Tests de la valeur renvoyée par clear_logs() quand le fichier de log est absent."""
import os
import tempfile
import unittest

from debug_sys.log_manager import LogManager
from debug_sys.logger import Logger


class TestClearLogsFichierAbsent(unittest.TestCase):
    """clear_logs() renvoie exactement False si le fichier de log n'existe plus."""

    def setUp(self):
        """Crée un logger, puis supprime son fichier."""
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.dossier = temporaire.name
        self.logger = Logger(os.path.join(self.dossier, "test.log"))
        os.remove(self.logger.file)

    def test_logger(self):
        """Logger.clear_logs() renvoie False, avec ou sans archivage, sans créer de fichier."""
        for archive in (True, False):
            with self.subTest(archive=archive):
                self.assertIs(self.logger.clear_logs(archive=archive), False)
                self.assertEqual(os.listdir(self.dossier), [])

    def test_log_manager(self):
        """LogManager.clear_logs() transmet la valeur renvoyée par le logger."""
        self.assertIs(LogManager(journal=self.logger).clear_logs("journal"), False)


if __name__ == "__main__":
    unittest.main()
