"""Tests de la marque ajoutée aux messages plus longs que la limite de taille."""
import os
import tempfile
import unittest

from debug_sys import Logger, LogManager


class TestTroncature(unittest.TestCase):
    """Vérifie qu'un message coupé est signalé sans jamais dépasser la limite."""

    def setUp(self):
        """Crée un logger dans un dossier temporaire."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, 'test.log')
        self.logger = Logger(self.path)

    def assert_last_content(self, expected: str):
        """Vérifie le contenu de la dernière entrée du journal."""
        with open(self.path, encoding='UTF8') as file:
            last_line = file.readlines()[-1]
        # Format d'une ligne : (numéro) : date : type : contenu
        self.assertEqual(last_line.rstrip('\n').split(' : ', 3)[3], expected)

    def test_default_limit(self):
        """Par défaut, 149 et 150 caractères restent inchangés, et 151 sont ramenés à 150."""
        for size, expected in ((149, 'a' * 149), (150, 'a' * 150), (151, 'a' * 149 + '…')):
            with self.subTest(size=size):
                self.logger.log('INFO', 'a' * size)
                self.assert_last_content(expected)

    def test_custom_limit(self):
        """Une limite choisie se comporte comme la limite par défaut."""
        for message, expected in (('abcd', 'abcd'), ('abcde', 'abcde'), ('abcdef', 'abcd…')):
            with self.subTest(message=message):
                self.logger.log('INFO', message, content_size_limit=5)
                self.assert_last_content(expected)

    def test_very_short_limits(self):
        """Le contenu ne dépasse pas la limite, même sans place pour le message ou pour la marque."""
        for limit, expected in ((2, 'a…'), (1, '…'), (0, ''), (-1, '')):
            with self.subTest(limit=limit):
                self.logger.log('INFO', 'abc', content_size_limit=limit)
                self.assert_last_content(expected)

    def test_empty_message(self):
        """Un message vide n'est pas signalé comme coupé, même avec une limite nulle."""
        self.logger.log('INFO', '', content_size_limit=0)
        self.assert_last_content('')

    def test_no_limit(self):
        """None désactive la limite."""
        self.logger.log('INFO', 'a' * 200, content_size_limit=None)
        self.assert_last_content('a' * 200)

    def test_mark_added_before_escaping(self):
        """La limite, marque comprise, compte les caractères avant l'échappement des sauts de ligne."""
        self.logger.log('INFO', 'a\n\n', content_size_limit=3)
        self.assert_last_content(r'a\n\n')
        self.logger.log('INFO', 'a\n\nb', content_size_limit=3)
        self.assert_last_content(r'a\n…')

    def test_through_log_manager(self):
        """LogManager signale aussi la coupe."""
        LogManager(app=self.logger).log('app', 'INFO', 'abcdef', content_size_limit=5)
        self.assert_last_content('abcd…')


if __name__ == '__main__':
    unittest.main()
