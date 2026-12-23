"""Tests de l'avertissement émis quand le dossier d'archive demandé n'existe pas."""
import os
import tempfile
import unittest
import warnings
from unittest import mock

from debug_sys.log_manager import LogManager
from debug_sys.logger import Logger

CONTENU = "(1) : 2026-12-23 14:17:05.123456 : INFO : message\n"
ARCHIVE = "2026-12-23_141705.log"


class TestDossierArchiveAbsent(unittest.TestCase):
    """Vérifie que le repli vers le dossier du log est conservé et signalé."""

    def setUp(self):
        """Prépare un log d'une entrée, un dossier d'archives et le chemin d'un dossier absent."""
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.dossier = temporaire.name
        self.archives = os.path.join(self.dossier, "archives")
        os.mkdir(self.archives)
        self.absent = os.path.join(self.dossier, "absent")
        self.logger = self._logger(CONTENU)

    def _logger(self, contenu):
        """Crée un logger dont le fichier contient exactement le texte donné."""
        chemin = os.path.join(self.dossier, "test.log")
        with open(chemin, "w", encoding="utf-8") as fichier:
            fichier.write(contenu)
        return Logger(chemin)

    def _verifier_repli(self, avertissement, demande):
        """Vérifie les dossiers cités, la ligne désignée et la présence de l'archive à côté du log."""
        message = str(avertissement.warning)
        self.assertIn(f"'{demande}'", message)
        self.assertIn(f"'{os.path.abspath(self.dossier)}'", message)
        self.assertEqual(avertissement.filename, __file__)
        with open(os.path.join(self.dossier, ARCHIVE), encoding="utf-8") as archive:
            self.assertEqual(archive.read(), CONTENU)

    def test_dossier_absent(self):
        """L'archive est rangée à côté du log, avec un avertissement, et le dossier n'est pas créé."""
        with self.assertWarns(UserWarning) as avertissement:
            self.assertTrue(self.logger.clear_logs(saving_folder=self.absent))
        self._verifier_repli(avertissement, self.absent)
        self.assertFalse(os.path.exists(self.absent))

    def test_dossier_absent_par_le_manager(self):
        """L'avertissement désigne la ligne de l'appelant, et non celle de LogManager."""
        manager = LogManager(app=self.logger)
        with self.assertWarns(UserWarning) as avertissement:
            self.assertTrue(manager.clear_logs("app", saving_folder=self.absent))
        self._verifier_repli(avertissement, self.absent)

    def test_chemin_d_un_fichier(self):
        """Un chemin qui désigne un fichier est traité comme un dossier absent."""
        with self.assertWarns(UserWarning) as avertissement:
            self.assertTrue(self.logger.clear_logs(saving_folder=self.logger.file))
        self._verifier_repli(avertissement, self.logger.file)

    def test_avertissement_enregistre_dans_le_meme_log(self):
        """Un avertissement redirigé vers le log en cours d'archivage n'est pas effacé avec lui."""
        def showwarning(message, *args, **options):
            """Enregistre l'avertissement dans le log au lieu de l'afficher."""
            self.logger.log("WARNING", message, 1000)

        with warnings.catch_warnings(), mock.patch("warnings.showwarning", showwarning):
            warnings.simplefilter("always")
            self.assertTrue(self.logger.clear_logs(saving_folder=self.absent))
        with open(self.logger.file, encoding="utf-8") as log:
            self.assertIn(f"'{self.absent}'", log.read())

    def test_avertissement_transforme_en_erreur(self):
        """Avec un filtre « error », l'appelant reçoit l'erreur et l'archive est déjà écrite."""
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            with self.assertRaises(UserWarning):
                self.logger.clear_logs(saving_folder=self.absent)
        self.assertTrue(os.path.exists(os.path.join(self.dossier, ARCHIVE)))
        self.assertEqual(os.path.getsize(self.logger.file), 0)

    def test_sans_avertissement(self):
        """Rien n'est signalé si le dossier existe, n'est pas demandé ou ne sert pas."""
        cas = {
            "dossier existant": (CONTENU, {"saving_folder": self.archives}),
            "dossier non fourni": (CONTENU, {}),
            "sans archivage": (CONTENU, {"archive": False, "saving_folder": self.absent}),
            "log vide": ("", {"saving_folder": self.absent}),
        }
        for nom, (contenu, options) in cas.items():
            with self.subTest(nom), warnings.catch_warnings(record=True) as avertissements:
                warnings.simplefilter("always")
                self.assertTrue(self._logger(contenu).clear_logs(**options))
                self.assertEqual(avertissements, [])


if __name__ == "__main__":
    unittest.main()
