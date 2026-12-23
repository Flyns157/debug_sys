"""Tests du contrôle qui empêche un envoi sur PyPI sans accord."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / ".github" / "scripts" / "accord_pypi.py"


class TestAccordPypi(unittest.TestCase):
    def sortie(self, environnement):
        """Lance le script sur cette description et renvoie sa sortie."""
        return subprocess.run(
            [sys.executable, str(SCRIPT)],
            input=json.dumps(environnement), capture_output=True, text=True, check=True,
        ).stdout.strip()

    def test_approbateur_obligatoire(self):
        regles = [
            {"type": "branch_policy"},
            {"type": "required_reviewers", "reviewers": [{"type": "User"}]},
        ]
        self.assertEqual(self.sortie({"protection_rules": regles}), "protege=true")

    def test_sans_approbateur_rien_n_est_envoye(self):
        for environnement in (
            {},
            {"message": "Not Found", "status": "404"},
            {"protection_rules": []},
            {"protection_rules": [{"type": "wait_timer", "wait_timer": 30}]},
            {"protection_rules": [{"type": "required_reviewers", "reviewers": []}]},
        ):
            with self.subTest(environnement=environnement):
                self.assertEqual(self.sortie(environnement), "protege=false")


if __name__ == "__main__":
    unittest.main()
