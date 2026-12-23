"""Tests de l'échappement des sauts de ligne, qui empêche d'imiter une fausse entrée."""
import os
import tempfile
import unittest

from debug_sys import Logger


class TestSautsDeLigne(unittest.TestCase):
    """Vérifie qu'une entrée occupe toujours une seule ligne."""

    def setUp(self):
        """Crée un logger dans un dossier temporaire."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, 'test.log')
        self.logger = Logger(self.path)

    def assert_single_entry(self, expected: str):
        """Vérifie que le journal contient une seule entrée après l'initialisation, avec le texte attendu."""
        # newline='' conserve les \r, que la lecture en mode texte convertirait en \n.
        with open(self.path, encoding='UTF8', newline='') as file:
            lines = file.read().splitlines()
        self.assertEqual(len(lines), 2, lines)
        # Format d'une ligne : (numéro) : date : type : contenu
        self.assertEqual(lines[1].split(' : ', 2)[2], expected)

    def test_forged_entry_in_message(self):
        """L'exemple du ticket #9 ne produit pas de seconde entrée."""
        self.logger.log('INFO', 'x\n(99) : 2020 : CRITICAL : forged')
        self.assert_single_entry(r'INFO : x\n(99) : 2020 : CRITICAL : forged')

    def test_carriage_return_in_message(self):
        """Les \\r, seuls ou suivis de \\n, sont échappés."""
        self.logger.log('INFO', 'a\rb\r\nc')
        self.assert_single_entry(r'INFO : a\rb\r\nc')

    def test_line_break_in_type(self):
        """Le type est échappé comme le message."""
        self.logger.log('INFO\r\nFAUX', 'message')
        self.assert_single_entry(r'INFO\r\nFAUX : message')

    def test_line_break_in_type_list(self):
        """Chaque type d'une liste est échappé."""
        self.logger.log(['INFO', 'A\nB'], 'message')
        self.assert_single_entry(r'INFO | A\nB : message')

    def test_other_line_separators(self):
        """Les autres séparateurs reconnus par str.splitlines() sont échappés."""
        self.logger.log('INFO', 'a\vb\fc\x1cd\x1de\x1ef\x85g\u2028h\u2029i')
        self.assert_single_entry(r'INFO : a\x0bb\x0cc\x1cd\x1de\x1ef\x85g\u2028h\u2029i')

    def test_line_break_in_log_error(self):
        """Une erreur d'enregistrement dont le texte contient un saut de ligne reste sur une ligne."""
        class Unprintable:
            def __str__(self):
                raise ValueError('x\n(99) : 2020 : CRITICAL : forged')

        self.logger.log('INFO', Unprintable())
        self.assert_single_entry(r'LOG_ERROR : x\n(99) : 2020 : CRITICAL : forged')

    def test_size_limit_applies_before_escaping(self):
        """La limite compte les caractères d'origine et ne coupe jamais une séquence échappée."""
        self.logger.log('INFO', 'a\nbcd', content_size_limit=3)
        self.assert_single_entry(r'INFO : a\n…')

    def test_other_characters_unchanged(self):
        """Les accents, tabulations et barres obliques inverses sont conservés."""
        self.logger.log('INFO', 'été\tC:\\temp')
        self.assert_single_entry('INFO : été\tC:\\temp')


if __name__ == '__main__':
    unittest.main()
