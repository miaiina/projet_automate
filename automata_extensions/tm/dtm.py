"""ExtendedDTM : sous-classe de `automata.tm.dtm.DTM`, sans méthode ajoutée.

Choix volontaire (phase 7b) : comme pour les automates à pile, la
documentation du projet ne décrit aucune extension pour les machines de
Turing (hors du cadre des automates finis, même schéma d'appel que
DFA/NFA fourni par automata-lib). La classe existe pour que la structure
du projet soit complète et pour accueillir de futurs mixins (voir
`tm/mixins/libs.py`).
"""
from __future__ import annotations

from automata.tm.dtm import DTM


class ExtendedDTM(DTM):
    """DTM d'automata-lib, sans extension pour l'instant."""
