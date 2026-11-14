"""ExtendedDPDA : sous-classe de `automata.pda.dpda.DPDA`, sans méthode
ajoutée.

Choix volontaire (phase 7b) : la documentation du projet traite les
automates à pile comme hors du cadre « automates finis / langages
réguliers » et indique qu'ils suivent déjà le même schéma d'appel que
DFA/NFA (`accepts_input`, `read_input_stepwise`, `show_diagram`...),
fourni par automata-lib elle-même. Aucune extension n'est décrite, donc
aucune n'est inventée ici. La classe existe pour que la structure du
projet soit complète et pour accueillir de futurs mixins (voir
`pda/mixins/libs.py`) si un besoin précis apparaît.
"""
from __future__ import annotations

from automata.pda.dpda import DPDA


class ExtendedDPDA(DPDA):
    """DPDA d'automata-lib, sans extension pour l'instant."""
