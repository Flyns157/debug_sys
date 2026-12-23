"""Tests du README : ses exemples Python doivent s'exécuter tels quels."""
import contextlib
import io
import os
import re
import tempfile
import unittest
import warnings
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"
BLOC_PYTHON = re.compile(r"^```python\n(.*?)^```", re.MULTILINE | re.DOTALL)


class TestReadme(unittest.TestCase):
    def setUp(self):
        """Place le test dans un dossier temporaire, où les exemples écrivent leurs fichiers."""
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        # Les nettoyages s'exécutent en ordre inverse : on quitte le dossier avant de le supprimer.
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(temporaire.name)

    def test_exemples_python_dans_l_ordre(self):
        """Les exemples s'enchaînent dans une même session, sans erreur ni avertissement."""
        texte = README.read_text(encoding="utf-8")
        blocs = list(BLOC_PYTHON.finditer(texte))
        self.assertTrue(blocs, "aucun exemple Python trouvé dans le README")

        session = {"__name__": "readme"}
        sortie = io.StringIO()
        with warnings.catch_warnings(), contextlib.redirect_stdout(sortie):
            warnings.simplefilter("error")
            for bloc in blocs:
                # Les lignes vides ajoutées font correspondre les numéros de ligne à ceux du README.
                decalage = "\n" * texte.count("\n", 0, bloc.start(1))
                exec(compile(decalage + bloc[1], str(README), "exec"), session)

        # print_logs() et clear_logs() affichent leurs erreurs au lieu de les lever.
        self.assertNotIn("Une erreur s'est produite", sortie.getvalue())


if __name__ == "__main__":
    unittest.main()
