# -*- coding: utf-8 -*-
"""
Fixtures pytest du projet.

Les automates ci-dessous sont repris EXACTEMENT de `exemple_automates.py`
(poly d'exercices), pour que les tests utilisent les mêmes cas que vos
TD. On ne réimporte pas `exemple_automates.py` directement : ce fichier
dessine 40 diagrammes PNG dès son import (boucle en bas du fichier), ce
qui serait lent et dépendrait de Graphviz à chaque lancement de pytest.
Les définitions sont donc recopiées ici telles quelles, à la main.

Si vous voulez réutiliser un automate de `exemple_automates.py` qui n'a
pas encore de fixture ici, utilisez `vers_extended()` ci-dessous.
"""
import pytest

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


def vers_extended(automate):
    """Convertit un DFA/NFA "normal" de automata-lib en sa version
    étendue (ExtendedDFA/ExtendedNFA), en conservant exactement sa
    définition (mêmes états, transitions, etc.).

    Permet de réutiliser directement un automate défini dans
    `exemple_automates.py` sans avoir à le recopier à la main.
    """
    if isinstance(automate, DFA):
        cls = ExtendedDFA
    elif isinstance(automate, NFA):
        cls = ExtendedNFA
    else:
        raise TypeError(f"Type non pris en charge : {type(automate)!r}")
    return cls(
        states=automate.states,
        input_symbols=automate.input_symbols,
        transitions=automate.transitions,
        initial_state=automate.initial_state,
        final_states=automate.final_states,
    )


# ---------------------------------------------------------------------
# DFA
# ---------------------------------------------------------------------

@pytest.fixture
def dfa_fig_3_1_a():
    """Poly, fig 3.1.a : accepte les mots sur {a,b} qui se terminent
    par 'a'. DFA complet, 3 états, tous accessibles."""
    return ExtendedDFA(
        states={'1', '2', '3'},
        input_symbols={'a', 'b'},
        transitions={
            '1': {'a': '2', 'b': '3'},
            '2': {'a': '2', 'b': '3'},
            '3': {'a': '3', 'b': '3'},
        },
        initial_state='1',
        final_states={'2'},
    )


@pytest.fixture
def dfa_fig_6_1_a():
    """Poly, fig 6.1.a : 4 états, 2 finaux. Utile pour tester la
    minimisation (états 3 et 4 potentiellement équivalents)."""
    return ExtendedDFA(
        states={'1', '2', '3', '4'},
        input_symbols={'a', 'b'},
        transitions={
            '1': {'a': '2', 'b': '1'},
            '2': {'a': '2', 'b': '3'},
            '3': {'a': '4', 'b': '3'},
            '4': {'a': '4', 'b': '3'},
        },
        initial_state='1',
        final_states={'3', '4'},
    )


@pytest.fixture
def dfa_table_6_1_a():
    """Poly, table 6.1.a : 5 états, 1 seul final."""
    return ExtendedDFA(
        states={'0', '1', '2', '3', '4'},
        input_symbols={'a', 'b'},
        transitions={
            '0': {'a': '0', 'b': '1'},
            '1': {'a': '2', 'b': '3'},
            '2': {'a': '2', 'b': '3'},
            '3': {'a': '2', 'b': '4'},
            '4': {'a': '0', 'b': '1'},
        },
        initial_state='0',
        final_states={'3'},
    )


# ---------------------------------------------------------------------
# NFA
# ---------------------------------------------------------------------

@pytest.fixture
def nfa_fig_7_1_a():
    """Poly, fig 7.1.a : NFA non déterministe (symbole 'a' menant à
    deux états depuis l'état '1')."""
    return ExtendedNFA(
        states={'1', '2', '3'},
        input_symbols={'a', 'b'},
        transitions={
            '1': {'a': {'1', '2'}, 'b': '1'},
            '2': {'a': '3', 'b': '3'},
            '3': {},
        },
        initial_state='1',
        final_states={'3'},
    )


@pytest.fixture
def nfa_fig_8_1_a():
    """Poly, fig 8.1.a : NFA avec des transitions notées 'ϵ' dans le
    poly. Attention : automata-lib attend la chaîne vide '' comme clé
    pour une véritable epsilon-transition ; ici 'ϵ' est repris tel
    quel comme symbole du poly, pas encore adapté à la convention de
    la bibliothèque (à clarifier en phase 3, epsilon_closure)."""
    return ExtendedNFA(
        states={'0', '1', '2', '3', '4'},
        input_symbols={'a', 'b', 'ϵ'},
        transitions={
            '0': {'a': '1', 'ϵ': '3'},
            '1': {'a': '2', 'b': '0'},
            '2': {'b': '1'},
            '3': {'a': '4'},
            '4': {'b': '3', 'ϵ': '2'},
        },
        initial_state='0',
        final_states={'1', '2', '3', '4'},
    )


@pytest.fixture
def nfa_epsilon():
    """NFA avec une VRAIE epsilon-transition (clé "" : convention
    d'automata-lib), repris de la documentation du projet.

    Langage reconnu : a* | a+b+ (mots "", "a", "aa", "ab", "aab", "abb"
    acceptés ; "b", "ba", "aba", "bb" rejetés)."""
    return ExtendedNFA(
        states={'p', 'q', 'r'},
        input_symbols={'a', 'b'},
        transitions={
            'p': {'a': {'p', 'q'}, '': {'r'}},
            'q': {'b': {'q'}},
            'r': {'a': {'r'}},
        },
        initial_state='p',
        final_states={'q', 'r'},
    )


@pytest.fixture
def dfa_partiel():
    """DFA partiel (allow_partial=True) : un seul état '0', avec
    seulement la transition 'a' (boucle). Langage : a*."""
    return ExtendedDFA(
        states={'0'},
        input_symbols={'a', 'b'},
        transitions={'0': {'a': '0'}},
        initial_state='0',
        final_states={'0'},
        allow_partial=True,
    )


@pytest.fixture
def dfa_mod3():
    """DFA de la documentation : accepte les mots dont le nombre de 'a'
    est un multiple de 3 (les 'b' ne changent pas d'état)."""
    return ExtendedDFA(
        states={'0', '1', '2'},
        input_symbols={'a', 'b'},
        transitions={
            '0': {'a': '1', 'b': '0'},
            '1': {'a': '2', 'b': '1'},
            '2': {'a': '0', 'b': '2'},
        },
        initial_state='0',
        final_states={'0'},
    )


@pytest.fixture
def dfa_vide():
    """DFA dont le langage est vide (aucun état final)."""
    return ExtendedDFA(
        states={'0'},
        input_symbols={'a', 'b'},
        transitions={'0': {'a': '0', 'b': '0'}},
        initial_state='0',
        final_states=set(),
    )


@pytest.fixture
def dfa_mot_vide_seul():
    """DFA dont le langage est {epsilon} : l'état initial est final,
    toute lettre mène à un état-puits."""
    return ExtendedDFA(
        states={'0', '1'},
        input_symbols={'a', 'b'},
        transitions={
            '0': {'a': '1', 'b': '1'},
            '1': {'a': '1', 'b': '1'},
        },
        initial_state='0',
        final_states={'0'},
    )


@pytest.fixture
def dfa_unaire():
    """DFA sur l'alphabet {a} seulement : langage a*."""
    return ExtendedDFA(
        states={'0'},
        input_symbols={'a'},
        transitions={'0': {'a': '0'}},
        initial_state='0',
        final_states={'0'},
    )


@pytest.fixture
def dfa_fini():
    """DFA du langage fini {a, ab} (complet, avec un état-puits)."""
    return ExtendedDFA(
        states={'0', '1', '2', '3'},
        input_symbols={'a', 'b'},
        transitions={
            '0': {'a': '1', 'b': '3'},
            '1': {'a': '3', 'b': '2'},
            '2': {'a': '3', 'b': '3'},
            '3': {'a': '3', 'b': '3'},
        },
        initial_state='0',
        final_states={'1', '2'},
    )


@pytest.fixture
def automate_cours_6():
    """Automate du notebook Cours06 (8 états, un seul état final '3') :
    sert à comparer la table des paires aux sorties enregistrées du cours."""
    return ExtendedDFA(
        states={'1', '2', '3', '4', '5', '6', '7', '8'},
        input_symbols={'a', 'b'},
        transitions={
            '1': {'a': '2', 'b': '6'},
            '2': {'a': '7', 'b': '3'},
            '3': {'a': '1', 'b': '3'},
            '4': {'a': '3', 'b': '7'},
            '5': {'a': '8', 'b': '6'},
            '6': {'a': '3', 'b': '7'},
            '7': {'a': '7', 'b': '5'},
            '8': {'a': '7', 'b': '3'},
        },
        initial_state='1',
        final_states={'3'},
    )


@pytest.fixture
def automate_cours_6_bis():
    """Deuxième automate du notebook Cours06 (7 états)."""
    return ExtendedDFA(
        states={'1', '2', '3', '4', '5', '6', '7'},
        input_symbols={'a', 'b'},
        transitions={
            '1': {'a': '2', 'b': '4'},
            '2': {'a': '3', 'b': '5'},
            '3': {'a': '3', 'b': '6'},
            '4': {'a': '5', 'b': '4'},
            '5': {'a': '6', 'b': '7'},
            '6': {'a': '6', 'b': '7'},
            '7': {'a': '7', 'b': '7'},
        },
        initial_state='1',
        final_states={'1', '2', '3', '5', '6'},
    )


# ---------------------------------------------------------------------
# Automates de TD3 (figures 3.1.b à 3.1.f), repris du notebook
# ---------------------------------------------------------------------

@pytest.fixture
def automate_fig_3_1_b():
    return ExtendedDFA(
        states={'1', '2', '3'},
        input_symbols={'a', 'b'},
        transitions={
            '1': {'a': '2', 'b': '1'},
            '2': {'a': '3', 'b': '2'},
            '3': {'a': '3', 'b': '3'},
        },
        initial_state='1',
        final_states={'3'},
    )


@pytest.fixture
def automate_fig_3_1_c():
    return ExtendedNFA(
        states={'1', '2', '3'},
        input_symbols={'a', 'b'},
        transitions={
            '1': {'a': '2'},
            '2': {'a': '3'},
            '3': {'a': '3', 'b': '3'},
        },
        initial_state='1',
        final_states={'3'},
    )


@pytest.fixture
def automate_fig_3_1_d():
    return ExtendedDFA(
        states={'1', '2', '3'},
        input_symbols={'a', 'b'},
        transitions={
            '1': {'a': '2', 'b': '1'},
            '2': {'a': '3', 'b': '2'},
            '3': {'a': '1', 'b': '3'},
        },
        initial_state='1',
        final_states={'2'},
    )


@pytest.fixture
def automate_fig_3_1_e():
    return ExtendedNFA(
        states={'1', '2', '3'},
        input_symbols={'a'},
        transitions={'1': {'a': '2'}, '2': {'a': '3'}, '3': {'a': '1'}},
        initial_state='1',
        final_states={'2'},
    )


@pytest.fixture
def automate_fig_3_1_f():
    return ExtendedNFA(
        states={'1', '2', '3'},
        input_symbols={'a', 'b'},
        transitions={
            '1': {'a': '2', 'b': '3'},
            '2': {'a': '3', 'b': '1'},
            '3': {'a': '1', 'b': '2'},
        },
        initial_state='1',
        final_states={'2'},
    )


# ---------------------------------------------------------------------
# Autres automates de TD3 (exercices 15 et 16), pour figer to_regex_optimum
# ---------------------------------------------------------------------

@pytest.fixture
def automate_15_7_bis():
    """TD3, exercice 15.7 : DFA de 11 états (les états portent des noms de
    plusieurs caractères)."""
    return ExtendedDFA(
        states={'q0', 'qa', 'qb', 'qaa', 'qab', 'qba', 'qbb',
                'Sab', 'Sba', 'Saa', 'T'},
        input_symbols={'a', 'b'},
        transitions={
            'q0':  {'a': 'qa',  'b': 'qb'},
            'qa':  {'a': 'qaa', 'b': 'qab'},
            'qb':  {'a': 'qba', 'b': 'qbb'},
            'qaa': {'a': 'T',   'b': 'Sab'},
            'qab': {'a': 'Sba', 'b': 'T'},
            'qba': {'a': 'Saa', 'b': 'T'},
            'qbb': {'a': 'T',   'b': 'T'},
            'Saa': {'a': 'T',   'b': 'Sab'},
            'Sab': {'a': 'Sba', 'b': 'T'},
            'Sba': {'a': 'Saa', 'b': 'T'},
            'T':   {'a': 'T',   'b': 'T'},
        },
        initial_state='q0',
        final_states={'Sab', 'Sba', 'Saa'},
    )


@pytest.fixture
def automate_16_7():
    """TD3, exercice 16.7 : NFA de Thompson de (a|b|c)*b(a|b|c)."""
    return ExtendedNFA.from_regex(
        "(a|b|c)*b(a|b|c)", input_symbols={'a', 'b', 'c'}
    )
