"""Tests de la langue des messages d'erreur de LogManager : ils sont en français."""
import unittest

from debug_sys import LogManager


class TestLangueMessages(unittest.TestCase):
    """Vérifie le texte des erreurs, dont le type reste celui attendu par Python."""

    def test_argument_qui_n_est_pas_un_logger(self):
        """L'erreur cite le type reçu, pour un argument positionnel comme par mot-clé."""
        attendu = "^Tous les arguments doivent être de type 'Logger', et non 'int'$"
        with self.assertRaisesRegex(TypeError, attendu):
            LogManager(1)
        with self.assertRaisesRegex(TypeError, attendu):
            LogManager(api=1)

    def test_nom_inconnu(self):
        """L'accès par attribut et l'accès entre crochets citent le nom demandé."""
        manager = LogManager()
        with self.assertRaisesRegex(AttributeError, "^L'objet 'LogManager' n'a pas d'attribut 'inconnu'$"):
            manager.inconnu
        with self.assertRaises(KeyError) as contexte:
            manager["inconnu"]
        self.assertEqual(contexte.exception.args, ("L'objet 'LogManager' n'a pas de logger 'inconnu'",))


if __name__ == "__main__":
    unittest.main()
