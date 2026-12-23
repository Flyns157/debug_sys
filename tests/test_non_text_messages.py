"""Tests de l'enregistrement des messages et des types qui ne sont pas du texte."""
import os
import tempfile
import unittest

from debug_sys import Logger, LogManager


class TestNonTextMessages(unittest.TestCase):
    """Vérifie que tout objet est enregistré sous sa forme str()."""

    def setUp(self):
        """Crée un logger dans un dossier temporaire."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, 'test.log')
        self.logger = Logger(self.path)

    def assert_last_entry(self, expected: str):
        """Vérifie le type et le contenu de la dernière ligne du journal."""
        with open(self.path, encoding='UTF8') as file:
            last_line = file.readlines()[-1]
        # Format d'une ligne : (numéro) : date : type : contenu
        self.assertEqual(last_line.rstrip('\n').split(' : ', 2)[2], expected)

    def test_exception(self):
        """Une exception est enregistrée avec son message d'origine."""
        self.logger.log('ERROR', ValueError('boom'))
        self.assert_last_entry('ERROR : boom')

    def test_integer(self):
        """Un entier est enregistré."""
        self.logger.log('INFO', 42)
        self.assert_last_entry('INFO : 42')

    def test_none(self):
        """None est enregistré."""
        self.logger.log('INFO', None)
        self.assert_last_entry('INFO : None')

    def test_mixed_type_list(self):
        """Les types non textuels d'une liste ou d'un tuple sont convertis."""
        for msg_type in (['A', 1, None], ('A', 1, None)):
            with self.subTest(msg_type=msg_type):
                self.logger.log(msg_type, 'message')
                self.assert_last_entry('A | 1 | None : message')

    def test_size_limit_applies_to_converted_text(self):
        """La limite de taille s'applique au texte obtenu après conversion."""
        self.logger.log('ERROR', ValueError('abcdef'), content_size_limit=3)
        self.assert_last_entry('ERROR : abc')

    def test_through_log_manager(self):
        """LogManager transmet les objets non textuels au logger."""
        LogManager(app=self.logger).log('app', ['ERROR', 500], ValueError('boom'))
        self.assert_last_entry('ERROR | 500 : boom')


if __name__ == '__main__':
    unittest.main()
