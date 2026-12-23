"""Tests du gestionnaire de logs (LogManager)."""
import unittest
import os
import tempfile
import shutil
from debug_sys.log_manager import LogManager

class TestLogManager(unittest.TestCase):
    def setUp(self):
        """
        Prépare un dossier temporaire pour les logs de test.
        """
        self.test_dir = tempfile.mkdtemp()
        self.log_manager = LogManager()

    def tearDown(self):
        """
        Supprime le dossier temporaire après chaque test.
        """
        shutil.rmtree(self.test_dir)

    def test_add_logger(self):
        """
        Ajoute un nouveau logger.
        """
        logger_name = 'test_logger'
        log_file = os.path.join(self.test_dir, 'test.log')
        
        # Ajoute le logger
        self.log_manager.add_logger(logger_name, log_file)
        
        # Vérifie que le logger existe
        self.assertIn(logger_name, self.log_manager.loggers)
        self.assertTrue(hasattr(self.log_manager, logger_name))

    def test_log_message(self):
        """
        Enregistre un message.
        """
        logger_name = 'test_logger'
        log_file = os.path.join(self.test_dir, 'test.log')
        
        # Ajoute le logger
        self.log_manager.add_logger(logger_name, log_file)
        
        # Enregistre un message
        message = 'Test log message'
        self.log_manager.log(logger_name, 'INFO', message)
        
        # Vérifie que le fichier log existe et contient le message
        with open(log_file, 'r') as f:
            log_content = f.read()
            self.assertIn(message, log_content)

    def test_print_logs(self):
        """
        Affiche les logs avec une limite.
        """
        logger_name = 'test_logger'
        log_file = os.path.join(self.test_dir, 'test.log')
        
        # Ajoute le logger
        self.log_manager.add_logger(logger_name, log_file)
        
        # Enregistre plusieurs messages
        for i in range(10):
            self.log_manager.log(logger_name, 'INFO', f'Log message {i}')
        
        # Capture les logs affichés
        import io
        import sys
        captured_output = io.StringIO()
        sys.stdout = captured_output
        
        # Affiche les 5 derniers logs
        self.log_manager.print_logs(logger_name, limit=5)
        
        # Rétablit la sortie standard
        sys.stdout = sys.__stdout__
        
        # Vérifie la sortie
        output = captured_output.getvalue()
        self.assertEqual(output.count('Log message'), 5)

    def test_clear_logs(self):
        """
        Efface les logs en les archivant.
        """
        logger_name = 'test_logger'
        log_file = os.path.join(self.test_dir, 'test.log')
        archive_dir = os.path.join(self.test_dir, 'archive')
        
        # Crée le dossier d'archives
        os.makedirs(archive_dir)
        
        # Ajoute le logger
        self.log_manager.add_logger(logger_name, log_file)
        
        # Enregistre des messages
        for i in range(10):
            self.log_manager.log(logger_name, 'INFO', f'Log message {i}')
        
        # Efface les logs en les archivant
        self.log_manager.clear_logs(logger_name, archive=True, saving_folder=archive_dir)
        
        # Vérifie que le fichier log est vide
        with open(log_file, 'r') as f:
            self.assertEqual(f.read().strip(), '')
        
        # Vérifie que l'archive existe
        archive_files = os.listdir(archive_dir)
        self.assertEqual(len(archive_files), 1)

    def test_invalid_logger(self):
        """
        Un logger inconnu lève une ValueError.
        """
        with self.assertRaises(ValueError):
            self.log_manager.log('non_existent_logger', 'INFO', 'Test message')

if __name__ == '__main__':
    unittest.main()
