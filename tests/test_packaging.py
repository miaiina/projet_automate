# -*- coding: utf-8 -*-
"""
Garde-fou pour l'installation (`pip install -e .`) : tout dossier du paquet
qui contient du code Python doit avoir un `__init__.py`, sinon il serait
absent du paquet installé et les imports échoueraient en dehors du dossier
du projet.
"""
from pathlib import Path

try:                      # tomllib existe à partir de Python 3.11
    import tomllib
except ImportError:
    tomllib = None

RACINE = Path(__file__).resolve().parent.parent
PAQUET = RACINE / "automata_extensions"


def test_chaque_dossier_de_code_a_un_init():
    manquants = []
    for dossier in [PAQUET] + [p for p in PAQUET.rglob("*") if p.is_dir()]:
        if "__pycache__" in dossier.parts:
            continue
        a_du_code = any(f.suffix == ".py" for f in dossier.iterdir())
        if a_du_code and not (dossier / "__init__.py").exists():
            manquants.append(str(dossier.relative_to(RACINE)))
    assert manquants == []


def test_pyproject_est_valide_et_declare_le_paquet():
    if tomllib is None:
        return
    donnees = tomllib.loads((RACINE / "pyproject.toml").read_text("utf-8"))
    assert donnees["project"]["name"] == "automata-etendu"
    assert any("automata-lib" in d for d in donnees["project"]["dependencies"])
    assert donnees["tool"]["setuptools"]["packages"]["find"]["include"] == [
        "automata_extensions*"
    ]
