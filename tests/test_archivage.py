"""Tests de l'archivage des logs par Logger.clear_logs()."""
import builtins
import os
import re
import tempfile
import unittest
from unittest import mock

from debug_sys.logger import Logger

DATE = "2026-12-23 14:17:05.123456"
NOM = "2026-12-23_141705"


class TestArchivage(unittest.TestCase):
    """Vérifie qu'aucun log n'est perdu et que les archives sont bien nommées."""

    def setUp(self):
        """Prépare un dossier temporaire avec un sous-dossier d'archives."""
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.dossier = temporaire.name
        self.archives = os.path.join(self.dossier, "archives")
        os.mkdir(self.archives)

    def _logger(self, contenu, nom="test.log"):
        """Crée un logger dont le fichier contient exactement le texte donné."""
        chemin = os.path.join(self.dossier, nom)
        with open(chemin, "w", encoding="utf-8") as fichier:
            fichier.write(contenu)
        return Logger(chemin)

    def _lire(self, chemin):
        """Renvoie le contenu d'un fichier."""
        with open(chemin, encoding="utf-8") as fichier:
            return fichier.read()

    def _contenu_archives(self):
        """Renvoie le contenu de chaque archive, par nom de fichier."""
        return {nom: self._lire(os.path.join(self.archives, nom)) for nom in os.listdir(self.archives)}

    def test_noms_identiques_sans_ecrasement(self):
        """Des logs commencés dans la même seconde donnent chacun leur archive."""
        contenus = [f"(-) : {DATE} : logger {i}\n" for i in range(3)]
        for i, contenu in enumerate(contenus):
            logger = self._logger(contenu, f"{i}.log")
            self.assertTrue(logger.clear_logs(saving_folder=self.archives))

        self.assertEqual(self._contenu_archives(), {
            f"{NOM}.log": contenus[0],
            f"{NOM}_1.log": contenus[1],
            f"{NOM}_2.log": contenus[2],
        })

    def test_nom_independant_du_numero_de_la_premiere_ligne(self):
        """Le nom reste la date de la première entrée, quelle que soit la longueur de son numéro."""
        for numero in ("-", "1", "10", "100", "123456"):
            with self.subTest(numero=numero):
                logger = self._logger(f"({numero}) : {DATE} : INFO : message\n")
                self.assertTrue(logger.clear_logs(saving_folder=self.archives))
                self.assertEqual(os.listdir(self.archives), [f"{NOM}.log"])
                os.remove(os.path.join(self.archives, f"{NOM}.log"))

    def test_premiere_ligne_sans_date_valide(self):
        """Sans date exploitable, le nom utilise l'heure actuelle et reste valide sous Windows."""
        for contenu in ("texte: quelconque\n", "(1) : 2026-02-31 10:00:00 : INFO : a\n"):
            with self.subTest(contenu=contenu):
                logger = self._logger(contenu)
                self.assertTrue(logger.clear_logs(saving_folder=self.archives))
                (nom, archive), = self._contenu_archives().items()
                self.assertRegex(nom, re.compile(r"\A\d{4}-\d{2}-\d{2}_\d{6}\.log\Z"))
                self.assertNotIn("2026-02-31", nom)
                self.assertEqual(archive, contenu)
                os.remove(os.path.join(self.archives, nom))

    def test_log_vide_sans_archive(self):
        """Archiver un log vide réussit sans créer de fichier."""
        self.assertTrue(self._logger("").clear_logs(saving_folder=self.archives))
        self.assertEqual(os.listdir(self.archives), [])

    def test_log_conserve_si_l_archivage_echoue(self):
        """Une écriture interrompue laisse le log intact et aucune archive incomplète."""
        contenu = f"(1) : {DATE} : INFO : message\n"
        logger = self._logger(contenu)

        def open_disque_plein(chemin, mode="r", *args, **options):
            """Ouvre le fichier, mais échoue après une écriture partielle dans une archive."""
            fichier = builtins.open(chemin, mode, *args, **options)
            if os.path.dirname(chemin) == self.archives:
                ecrire = fichier.write

                def write(texte):
                    ecrire(texte[:5])
                    raise OSError("disque plein")

                fichier = mock.MagicMock(wraps=fichier)
                fichier.write.side_effect = write
                fichier.__exit__.side_effect = lambda *_: fichier.close()
                fichier.__enter__.return_value = fichier
            return fichier

        with mock.patch("debug_sys.logger.open", open_disque_plein, create=True), mock.patch("builtins.print"):
            self.assertFalse(logger.clear_logs(saving_folder=self.archives))

        self.assertEqual(self._lire(logger.file), contenu)
        self.assertEqual(os.listdir(self.archives), [])


if __name__ == "__main__":
    unittest.main()
