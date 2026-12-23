"""Tests de DebugSys : fichier, niveau minimal, formats et méthodes par niveau."""
import os
import re
import tempfile
import unittest

import debug_sys
from debug_sys import Config, DebugSys, Levels, Logger, LogManager, Types

DATE = r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{6}"
METHODES = ("debug", "info", "warning", "error", "critical")


class TestDebugSys(unittest.TestCase):
    def setUp(self):
        """Prépare un dossier de logs qui n'existe pas encore."""
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.dossier = os.path.join(temporaire.name, "logs")

    def _creer(self, **reglages):
        """Crée un DebugSys qui écrit dans app.log."""
        return DebugSys(Config(self.dossier, "app.log", **reglages))

    def _lignes(self, nom="app.log"):
        """Renvoie les lignes d'un fichier du dossier de logs."""
        with open(os.path.join(self.dossier, nom), encoding="utf-8") as fichier:
            return fichier.read().splitlines()

    def test_ecrit_dans_le_fichier_configure(self):
        """Les cinq réglages, passés par position, donnent un fichier dans log_dir."""
        debug = DebugSys(Config(self.dossier, "app.log", Levels.INFO, "{type}|{message}", "%Y"))
        debug.info("bonjour")
        self.assertEqual(os.listdir(self.dossier), ["app.log"])
        self.assertEqual(self._lignes(), ["INFO|bonjour"])

    def test_format_par_defaut_identique_a_logger(self):
        self._creer().info("bonjour")
        self.assertEqual(len(self._lignes()), 1)
        self.assertRegex(self._lignes()[0], rf"^\(1\) : {DATE} : INFO : bonjour$")

    def test_methode_de_chaque_niveau(self):
        debug = self._creer(log_format="{type} {message}")
        for methode in METHODES:
            getattr(debug, methode)("m")
        self.assertEqual(self._lignes(), [f"{methode.upper()} m" for methode in METHODES])

    def test_niveaux_inferieurs_ignores(self):
        """Pour chaque niveau minimal, seuls ce niveau et les suivants sont écrits, numérotés sans trou."""
        for rang, minimum in enumerate(METHODES):
            with self.subTest(minimum=minimum):
                nom = f"{minimum}.log"
                debug = DebugSys(Config(self.dossier, nom, getattr(Levels, minimum.upper()), "{number} {type}"))
                for methode in METHODES:
                    getattr(debug, methode)("m")
                attendu = [f"{n} {methode.upper()}" for n, methode in enumerate(METHODES[rang:], 1)]
                self.assertEqual(self._lignes(nom), attendu)

    def test_log_avec_niveau_et_type_choisis(self):
        debug = self._creer(log_level=Levels.WARNING, log_format="{type} {message}")
        debug.log("ignoré")
        debug.log("ignoré", 29, "NOTE")
        debug.log("gardé", 30, ["NOTE", Types.ERROR])
        self.assertEqual(self._lignes(), ["NOTE | ERROR gardé"])

    def test_niveau_modifiable_apres_la_creation(self):
        debug = self._creer(log_level=Levels.ERROR, log_format="{message}")
        debug.info("avant")
        debug.config.log_level = Levels.INFO
        debug.info("après")
        self.assertEqual(self._lignes(), ["après"])

    def test_format_de_date(self):
        self._creer(log_format="{date}", log_date_format="le %d/%m/%Y").info("m")
        self.assertRegex(self._lignes()[0], r"^le \d{2}/\d{2}/\d{4}$")

    def test_format_invalide(self):
        """Un modèle invalide est refusé à la création, sans créer de fichier."""
        for modele in ("{inconnu}", "{}", "{message", "{number:zz}", "{message.absent}"):
            with self.subTest(modele=modele):
                with self.assertRaisesRegex(ValueError, "Format de log invalide"):
                    self._creer(log_format=modele)
        self.assertFalse(os.path.exists(self.dossier))

    def test_accolades_dans_le_message(self):
        """Le message n'est pas interprété comme un modèle."""
        self._creer(log_format="{{{message}}}").info("{number} {inconnu}")
        self.assertEqual(self._lignes(), ["{{number} {inconnu}}"])

    def test_une_entree_par_ligne(self):
        """Les sauts de ligne du message, du modèle et de la date sont échappés."""
        self._creer(log_format="{date}\n{message}", log_date_format="a\nb").info("c\nd")
        self.assertEqual(self._lignes(), [r"a\nb\nc\nd"])

    def test_numerotation_reprise(self):
        """La numérotation continue à la réouverture, où que soit le numéro dans le modèle."""
        modeles = ("({number}) : {date} : {type} : {message}", "{date} [{type}] #{number:05d} {message}",
                   "{message} n°{number}", "{number:>4}|{message}", "{number}\n{message}")
        for rang, modele in enumerate(modeles):
            with self.subTest(modele=modele):
                config = Config(self.dossier, f"{rang}.log", log_format=modele)
                for attendu in (2, 4):
                    debug = DebugSys(config)
                    debug.info("le 99 (12)")
                    debug.info("#42 n°7 suite")
                    self.assertEqual(debug.logger.num_log, attendu)

    def test_reprise_d_un_fichier_de_logger(self):
        """Un fichier écrit par Logger garde sa numérotation quand DebugSys prend la suite."""
        Logger(os.path.join(self.dossier, "app.log")).log("INFO", "ancien")
        self._creer(log_format="{number}|{message}").info("nouveau")
        self.assertEqual(self._lignes()[-1], "2|nouveau")

    def test_logger_et_log_manager_inchanges(self):
        """Utilisés seuls, ils gardent leur ligne d'initialisation et leur format."""
        manager = LogManager(app=Logger(os.path.join(self.dossier, "app.log")))
        manager.log("app", ["A", "B"], "x\ny")
        initialisation, entree = self._lignes()
        self.assertTrue(re.fullmatch(rf"\(-\) : {DATE} : INITIALISATION DU LOGGER ET CRÉATION DU FICHIER LOG", initialisation))
        self.assertTrue(re.fullmatch(rf"\(1\) : {DATE} : A \| B : x\\ny", entree))

    def test_noms_exportes(self):
        self.assertLessEqual({"DebugSys", "Config", "Levels", "Types"}, set(debug_sys.__all__))


if __name__ == "__main__":
    unittest.main()
