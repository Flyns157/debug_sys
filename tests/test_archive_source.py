"""Tests de l'archive source : elle doit contenir tout ce que son installation demande."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib import metadata
from pathlib import Path

import debug_sys

RACINE = Path(__file__).resolve().parent.parent


class TestArchiveSource(unittest.TestCase):
    def executer(self, *arguments, **options):
        """Lance Python avec ces arguments et échoue en affichant sa sortie d'erreur."""
        resultat = subprocess.run(
            [sys.executable, *arguments], capture_output=True, text=True, **options
        )
        self.assertEqual(resultat.returncode, 0, resultat.stderr)

    def test_archive_source_s_installe(self):
        """Construit l'archive source, puis l'installe dans un dossier temporaire.

        pip télécharge setuptools : le test a besoin du réseau.
        """
        with tempfile.TemporaryDirectory() as temporaire:
            # La construction se fait sur une copie, pour ne rien écrire dans le dépôt.
            sources = Path(temporaire, "sources")
            outils = Path(temporaire, "outils")
            archives = Path(temporaire, "archives")
            cible = Path(temporaire, "installation")
            shutil.copytree(
                RACINE,
                sources,
                ignore=shutil.ignore_patterns(".*", "build", "dist", "*.egg-info", "venv", "env"),
            )

            # Python 3.12+ n'inclut plus setuptools : il est installé à part, le temps du test.
            self.executer("-m", "pip", "install", "--target", str(outils), "setuptools")
            self.executer(
                "-c",
                "import sys; from setuptools import build_meta; build_meta.build_sdist(sys.argv[1])",
                str(archives),
                cwd=sources,
                env={**os.environ, "PYTHONPATH": str(outils)},
            )
            (archive,) = archives.glob("*.tar.gz")

            self.executer(
                "-m", "pip", "install", "--use-pep517", "--no-deps",
                "--target", str(cible), str(archive),
            )
            versions = [
                paquet.version
                for paquet in metadata.distributions(name="debug_sys", path=[str(cible)])
            ]

        self.assertEqual(versions, [debug_sys.__version__])


if __name__ == "__main__":
    unittest.main()
