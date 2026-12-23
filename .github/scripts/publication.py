"""Décide si la version courante est à publier et prépare ses notes.

Utilisé par le workflow release.yml, depuis la racine du dépôt :

    python .github/scripts/publication.py NOTES.md

Écrit les notes de la version dans NOTES.md si elle est à publier, et affiche dans tous
les cas les sorties « tag » et « publier » au format attendu par GITHUB_OUTPUT.
"""
import re
import subprocess
import sys
from pathlib import Path


def lire_version(depot):
    """Renvoie la valeur de `__version__`, sans importer le paquet."""
    source = Path(depot, "debug_sys", "__init__.py").read_text(encoding="utf-8")
    version = re.search(r'^__version__ = "([^"]+)"$', source, re.MULTILINE)
    if version is None:
        raise ValueError("__version__ est introuvable dans debug_sys/__init__.py")
    return version[1]


def est_a_publier(depot, tag):
    """Indique si le tag est encore à créer ou s'il désigne déjà le commit courant.

    Le second cas permet de relancer une publication interrompue après la pose du tag.
    Un tag posé sur un autre commit désigne une version déjà publiée.
    """
    def commit(reference):
        """Renvoie le commit désigné par la référence, ou une chaîne vide si elle n'existe pas."""
        return subprocess.run(
            ["git", "rev-parse", "--quiet", "--verify", reference + "^{commit}"],
            cwd=depot, capture_output=True, text=True,
        ).stdout.strip()

    courant = commit("HEAD")
    if not courant:
        raise ValueError(f"{depot} n'est pas un dépôt Git avec au moins un commit")
    return commit(f"refs/tags/{tag}") in ("", courant)


def extraire_notes(changelog, version):
    """Renvoie le contenu de la section « ## version - date » du CHANGELOG."""
    section = re.search(
        rf"^## {re.escape(version)} - \d{{4}}-\d{{2}}-\d{{2}}\n(.*?)(?=^## |\Z)",
        changelog,
        re.MULTILINE | re.DOTALL,
    )
    if section is None or not section[1].strip():
        raise ValueError(f"CHANGELOG.md n'a pas de section datée et remplie pour {version}")
    return section[1].strip() + "\n"


def main(fichier_notes, depot="."):
    """Prépare la publication de la version courante du dépôt."""
    version = lire_version(depot)
    tag = f"v{version}"
    publier = est_a_publier(depot, tag)
    if publier:
        changelog = Path(depot, "CHANGELOG.md").read_text(encoding="utf-8")
        Path(fichier_notes).write_text(extraire_notes(changelog, version), encoding="utf-8")
    print(f"tag={tag}")
    print(f"publier={str(publier).lower()}")


if __name__ == "__main__":
    main(sys.argv[1])
