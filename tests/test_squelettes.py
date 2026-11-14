# -*- coding: utf-8 -*-
"""
Phase 7b : les dossiers pda/, tm/ et les mixins vides sont des squelettes
volontaires (la documentation ne décrit aucune extension pour les automates
à pile ni les machines de Turing). Ces tests garantissent qu'ils restent
importables et qu'ils héritent bien des classes d'automata-lib.
"""
import importlib

from automata.pda.dpda import DPDA
from automata.tm.dtm import DTM

from automata_extensions.pda.dpda import ExtendedDPDA
from automata_extensions.tm.dtm import ExtendedDTM


def test_les_classes_etendues_heritent_de_la_bibliotheque():
    assert issubclass(ExtendedDPDA, DPDA)
    assert issubclass(ExtendedDTM, DTM)


def test_les_modules_squelettes_s_importent():
    for nom in (
        "automata_extensions.pda", "automata_extensions.pda.mixins",
        "automata_extensions.pda.mixins.libs",
        "automata_extensions.tm", "automata_extensions.tm.mixins",
        "automata_extensions.tm.mixins.libs",
        "automata_extensions.regex", "automata_extensions.regex.mixins",
        "automata_extensions.regex.mixins.libs",
        "automata_extensions.regex.regex", "automata_extensions.grammar",
    ):
        assert importlib.import_module(nom) is not None
