"""Tests du nombre de lignes affichées par print_logs."""
import contextlib
import io
import os
import tempfile
import unittest

from debug_sys.log_manager import LogManager
from debug_sys.logger import Logger


class TestPrintLogs(unittest.TestCase):
    """Vérifie les valeurs limites du nombre de lignes demandé."""

    def setUp(self):
        """Crée un fichier journal temporaire de trois lignes."""
        test_dir = tempfile.TemporaryDirectory()
        self.addCleanup(test_dir.cleanup)
        self.log_file = os.path.join(test_dir.name, 'test.log')
        with open(self.log_file, 'w', encoding='UTF8') as file:
            file.write('ligne 1\nligne 2\nligne 3\n')
        self.logger = Logger(self.log_file)

    def printed_lines(self, num_lines):
        """Renvoie les lignes affichées par print_logs(num_lines)."""
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.logger.print_logs(num_lines)
        return output.getvalue().splitlines()

    def test_zero_prints_nothing(self):
        """Zéro ligne demandée : rien n'est affiché."""
        self.assertEqual(self.printed_lines(0), [])

    def test_negative_raises_value_error(self):
        """Un nombre négatif est refusé, sans rien afficher."""
        output = io.StringIO()
        with contextlib.redirect_stdout(output), self.assertRaises(ValueError):
            self.logger.print_logs(-1)
        self.assertEqual(output.getvalue(), '')

    def test_negative_raises_value_error_through_manager(self):
        """LogManager.print_logs transmet l'erreur à l'appelant."""
        manager = LogManager()
        manager.add_logger('test_logger', self.log_file)
        with self.assertRaises(ValueError):
            manager.print_logs('test_logger', limit=-1)

    def test_limit_below_line_count_prints_last_lines(self):
        """Seules les dernières lignes sont affichées, dans l'ordre."""
        self.assertEqual(self.printed_lines(2), ['ligne 2', 'ligne 3'])

    def test_limit_above_line_count_prints_all_lines(self):
        """Une limite trop grande affiche tout le fichier."""
        self.assertEqual(self.printed_lines(10), ['ligne 1', 'ligne 2', 'ligne 3'])


if __name__ == '__main__':
    unittest.main()
