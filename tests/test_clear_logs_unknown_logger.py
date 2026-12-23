"""Tests de LogManager.clear_logs() pour un logger inconnu."""
import contextlib
import io
import unittest

from debug_sys.log_manager import LogManager


class TestClearLogsUnknownLogger(unittest.TestCase):
    """clear_logs() signale un logger inconnu comme log() et print_logs()."""

    def setUp(self):
        """Crée un gestionnaire sans aucun logger."""
        self.log_manager = LogManager()

    def test_raises_same_error_as_other_methods(self):
        """Les trois méthodes lèvent une ValueError avec le même message."""
        with self.assertRaises(ValueError) as log_error:
            self.log_manager.log('inconnu', 'INFO', 'message')
        with self.assertRaises(ValueError) as print_error:
            self.log_manager.print_logs('inconnu')
        with self.assertRaises(ValueError) as clear_error:
            self.log_manager.clear_logs('inconnu')

        self.assertEqual(str(clear_error.exception), str(log_error.exception))
        self.assertEqual(str(clear_error.exception), str(print_error.exception))

    def test_prints_nothing(self):
        """L'erreur n'est accompagnée d'aucun affichage."""
        output = io.StringIO()
        with contextlib.redirect_stdout(output), self.assertRaises(ValueError):
            self.log_manager.clear_logs('inconnu')

        self.assertEqual(output.getvalue(), '')


if __name__ == '__main__':
    unittest.main()
