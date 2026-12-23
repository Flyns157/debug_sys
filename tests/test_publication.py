"""Tests du script qui décide de publier une version et en extrait les notes."""
import contextlib
import importlib.util
import io
import subprocess
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent

# Le script est hors du paquet : il est chargé depuis son fichier.
_spec = importlib.util.spec_from_file_location(
    "publication", RACINE / ".github" / "scripts" / "publication.py"
)
publication = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(publication)

CHANGELOG = """# Changelog

## Non publié

- À venir.

## 2.0.0 - 2026-02-01

### Modifié

- Été. (#2)

## 1.0.0 - 2026-01-01

- Première version.
"""


class TestNotes(unittest.TestCase):
    def test_section_de_la_version_seule(self):
        self.assertEqual(
            publication.extraire_notes(CHANGELOG, "2.0.0"), "### Modifié\n\n- Été. (#2)\n"
        )

    def test_derniere_section_du_fichier(self):
        self.assertEqual(publication.extraire_notes(CHANGELOG, "1.0.0"), "- Première version.\n")

    def test_section_absente_vide_ou_sans_date_refusee(self):
        for changelog in (
            CHANGELOG,
            "## 3.0.0 - 2026-03-01\n\n## 2.0.0 - 2026-02-01\n\n- Été.\n",
            "## 3.0.0\n\n- Sans date.\n",
        ):
            with self.subTest(changelog=changelog), self.assertRaises(ValueError):
                publication.extraire_notes(changelog, "3.0.0")


class TestDecision(unittest.TestCase):
    """Lance le script sur un dépôt Git temporaire dont la version est 2.0.0."""

    def setUp(self):
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.depot = Path(temporaire.name, "depot")
        self.notes = Path(temporaire.name, "notes.md")
        (self.depot / "debug_sys").mkdir(parents=True)
        self.ecrire_version("2.0.0")
        (self.depot / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
        self.git("init", "--quiet")
        self.commit()

    def git(self, *arguments):
        """Lance git dans le dépôt temporaire, sans dépendre de la configuration locale."""
        subprocess.run(
            [
                "git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *arguments,
            ],
            cwd=self.depot, check=True, capture_output=True,
        )

    def commit(self):
        """Ajoute un commit vide au dépôt temporaire."""
        self.git("commit", "--quiet", "--allow-empty", "--message", "test")

    def ecrire_version(self, version):
        """Change la version du paquet dans le dépôt temporaire."""
        (self.depot / "debug_sys" / "__init__.py").write_text(
            f'"""Paquet."""\n__version__ = "{version}"\n', encoding="utf-8"
        )

    def sorties(self):
        """Lance le script et renvoie les lignes affichées."""
        with contextlib.redirect_stdout(io.StringIO()) as affichage:
            publication.main(self.notes, self.depot)
        return affichage.getvalue().splitlines()

    def test_nouvelle_version_publiee(self):
        self.git("tag", "--annotate", "v1.0.0", "--message", "ancienne")
        self.assertEqual(self.sorties(), ["tag=v2.0.0", "publier=true"])
        self.assertIn("Été", self.notes.read_text(encoding="utf-8"))

    def test_version_deja_taguee_sur_un_autre_commit_ignoree(self):
        self.git("tag", "--annotate", "v2.0.0", "--message", "publiée")
        self.commit()
        self.assertEqual(self.sorties(), ["tag=v2.0.0", "publier=false"])
        self.assertFalse(self.notes.exists())

    def test_publication_interrompue_reprise(self):
        self.git("tag", "--annotate", "v2.0.0", "--message", "interrompue")
        self.assertEqual(self.sorties(), ["tag=v2.0.0", "publier=true"])

    def test_version_sans_notes_refusee(self):
        self.ecrire_version("3.0.0")
        with self.assertRaises(ValueError):
            self.sorties()


if __name__ == "__main__":
    unittest.main()
