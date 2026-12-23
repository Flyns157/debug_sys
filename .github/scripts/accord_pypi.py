"""Vérifie que l'environnement GitHub « pypi » exige l'accord d'un approbateur.

Utilisé par le workflow release.yml. Lit sur l'entrée standard la description de
l'environnement renvoyée par l'API GitHub, et affiche la sortie « protege ».

GitHub crée sans protection un environnement manquant : sans ce contrôle, les paquets
pourraient partir sur PyPI sans l'accord de personne.
"""
import json
import sys


def exige_un_accord(environnement):
    """Indique si l'environnement a au moins un approbateur obligatoire."""
    return any(
        regle.get("type") == "required_reviewers" and regle.get("reviewers")
        for regle in environnement.get("protection_rules") or []
    )


if __name__ == "__main__":
    print(f"protege={str(exige_un_accord(json.load(sys.stdin))).lower()}")
