"""Tests de la version : une seule source, partagée par le module et le paquet."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib import metadata
from pathlib import Path

import debug_sys

RACINE = Path(__file__).resolve().parent.parent


class TestVersion(unittest.TestCase):
    def test_version_du_module_egale_a_celle_du_paquet_installe(self):
        """Installe le projet dans un dossier temporaire et compare les versions.

        pip télécharge setuptools pour construire le paquet : le test a besoin du réseau.
        """
        with tempfile.TemporaryDirectory() as temporaire:
            # La construction se fait sur une copie, pour ne rien écrire dans le dépôt.
            sources = Path(temporaire, "sources")
            cible = Path(temporaire, "installation")
            shutil.copytree(
                RACINE,
                sources,
                ignore=shutil.ignore_patterns(".*", "build", "dist", "*.egg-info", "venv", "env"),
            )
            resultat = subprocess.run(
                [
                    sys.executable, "-m", "pip", "install",
                    # Construction isolée : ne dépend pas du setuptools de la machine.
                    "--use-pep517",
                    "--no-deps",
                    "--target", str(cible),
                    str(sources),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(resultat.returncode, 0, resultat.stderr)

            versions = [
                paquet.version
                for paquet in metadata.distributions(name="debug_sys", path=[str(cible)])
            ]

        self.assertEqual(versions, [debug_sys.__version__])


if __name__ == "__main__":
    unittest.main()
