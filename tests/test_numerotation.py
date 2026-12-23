"""Tests de la numérotation des entrées : reprise d'un fichier existant et partage entre threads."""
import copy
import os
import pickle
import re
import sys
import tempfile
import threading
import unittest

from debug_sys.logger import Logger

DATE = "2026-12-23 14:17:05.123456"


class CasNumerotation(unittest.TestCase):
    """Outils communs : un dossier temporaire et la lecture des numéros d'un log."""

    def setUp(self):
        """Prépare un dossier temporaire et le chemin d'un log."""
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.dossier = temporaire.name
        self.chemin = os.path.join(self.dossier, "test.log")

    def _ecrire(self, contenu):
        """Remplit le log avec les octets donnés."""
        with open(self.chemin, "wb") as fichier:
            fichier.write(contenu)

    def _lire(self, chemin=None):
        """Renvoie le contenu d'un fichier, le log par défaut."""
        with open(chemin or self.chemin, encoding="utf-8", errors="replace") as fichier:
            return fichier.read()

    def _numeros(self, contenu=None):
        """Renvoie les numéros des entrées, dans l'ordre du texte donné ou du log."""
        return [int(n) for n in re.findall(r"^\((\d{1,18})\) : ", self._lire() if contenu is None else contenu, re.M)]


class TestReprise(CasNumerotation):
    """Vérifie le premier numéro utilisé à l'ouverture d'un fichier."""

    def _numero_suivant(self):
        """Ouvre le log, y écrit un message et renvoie le numéro de celui-ci."""
        Logger(self.chemin).log("INFO", "suite")
        return self._numeros()[-1]

    def test_nouveau_fichier(self):
        self.assertEqual(self._numero_suivant(), 1)

    def test_reprise_apres_le_dernier_numero(self):
        for _ in range(3):
            logger = Logger(self.chemin)
            logger.log("INFO", "a")
            logger.log("INFO", "b")
        self.assertEqual(self._numeros(), [1, 2, 3, 4, 5, 6])

    def test_ancien_fichier_avec_doublons(self):
        """Un fichier dont la numérotation repartait à 1 reprend après son plus grand numéro."""
        self._ecrire("".join(f"({n}) : {DATE} : INFO : a\n" for n in (1, 2, 3, 1, 2)).encode())
        self.assertEqual(self._numero_suivant(), 4)

    def test_fichier_vide(self):
        self._ecrire(b"")
        self.assertEqual(self._numero_suivant(), 1)

    def test_octets_invalides(self):
        """Des octets qui ne sont pas de l'UTF-8 ne masquent pas les numéros."""
        self._ecrire(b"\xff\xfe\x00\n" + f"(7) : {DATE} : INFO : ".encode() + b"\xe9\n\x80\n")
        self.assertEqual(self._numero_suivant(), 8)

    def test_lignes_qui_ne_sont_pas_des_entrees(self):
        """Un numéro sans date, au milieu d'une ligne ou démesuré est ignoré."""
        lignes = [f"(2) : {DATE} : INFO : voir (50) : {DATE}", "(99) : autre", f"({'9' * 5000}) : {DATE} : x"]
        self._ecrire(("\n".join(lignes) + "\n").encode())
        self.assertEqual(self._numero_suivant(), 3)

    def test_chemin_illisible(self):
        """Un chemin impossible à lire, ici un dossier, ne fait pas échouer la création."""
        os.mkdir(self.chemin)
        self.assertEqual(Logger(self.chemin).num_log, 0)

    def test_numerotation_continue_apres_clear_logs(self):
        logger = Logger(self.chemin)
        logger.log("INFO", "a")
        self.assertTrue(logger.clear_logs(archive=False))
        logger.log("INFO", "b")
        self.assertEqual(self._numeros(), [2])


class TestThreads(CasNumerotation):
    """Vérifie qu'un Logger partagé entre threads ne perd ni ne duplique rien."""

    THREADS = 8
    MESSAGES = 150

    def setUp(self):
        """Force des changements de thread très fréquents pour révéler les accès non protégés."""
        super().setUp()
        self.addCleanup(sys.setswitchinterval, sys.getswitchinterval())
        sys.setswitchinterval(1e-6)
        self.logger = Logger(self.chemin)

    def _lancer(self):
        """Démarre les threads d'écriture et les renvoie."""
        def ecrire():
            for _ in range(self.MESSAGES):
                self.logger.log("INFO", "message")

        threads = [threading.Thread(target=ecrire) for _ in range(self.THREADS)]
        for thread in threads:
            thread.start()
        return threads

    def test_numeros_uniques_et_ordonnes(self):
        for thread in self._lancer():
            thread.join()
        self.assertEqual(self._numeros(), list(range(1, self.THREADS * self.MESSAGES + 1)))

    def test_archivages_pendant_les_ecritures(self):
        """Chaque message se retrouve une seule fois, dans une archive ou dans le log."""
        archives = os.path.join(self.dossier, "archives")
        os.mkdir(archives)
        threads = self._lancer()
        while any(thread.is_alive() for thread in threads):
            self.assertTrue(self.logger.clear_logs(saving_folder=archives))
        contenu = self._lire() + "".join(self._lire(os.path.join(archives, nom)) for nom in os.listdir(archives))
        self.assertEqual(sorted(self._numeros(contenu)), list(range(1, self.THREADS * self.MESSAGES + 1)))

    def test_message_ecrit_pendant_l_archivage(self):
        """Un message envoyé entre la copie et l'effacement reste dans le log."""
        thread = threading.Thread(target=self.logger.log, args=("INFO", "pendant"))
        archiver = self.logger._write_archive

        def archiver_puis_ecrire(*args):
            """Archive, puis laisse à l'autre thread le temps d'écrire s'il n'est pas bloqué."""
            archiver(*args)
            thread.start()
            thread.join(0.3)

        self.logger._write_archive = archiver_puis_ecrire
        self.assertTrue(self.logger.clear_logs())
        thread.join()
        self.assertIn("pendant", self._lire())


class TestVerrou(CasNumerotation):
    """Vérifie que le verrou ne gêne ni la copie ni les appels imbriqués."""

    def test_copie_et_pickle(self):
        """Une copie garde le fichier et le numéro, et reste utilisable."""
        logger = Logger(self.chemin)
        logger.log("INFO", "a")
        copies = (copy.copy(logger), copy.deepcopy(logger), pickle.loads(pickle.dumps(logger)))
        for copie in copies:
            self.assertEqual((copie.file, copie.num_log), (logger.file, 1))
            copie.log("INFO", "b")
            self.assertEqual(copie.num_log, 2)

    def test_message_qui_journalise_pendant_sa_conversion(self):
        """Un objet dont __str__ appelle log() ne bloque pas et garde les numéros dans l'ordre."""
        logger = Logger(self.chemin)

        class Bavard:
            def __str__(self):
                logger.log("INFO", "interne")
                return "externe"

        logger.log("INFO", Bavard())
        self.assertEqual(self._numeros(), [1, 2])


if __name__ == "__main__":
    unittest.main()
