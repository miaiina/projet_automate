# -*- coding: utf-8 -*-
"""
Tests des conversions automate -> expression régulière (phase 3b) et
de l'arbre d'expressions (`automata_extensions.regex.regex`).

Arbitre indépendant : le module `re` de la bibliothèque standard. Les
expressions produites utilisent seulement `|`, `*`, `()` et des lettres,
qui ont le même sens en syntaxe `re` et en syntaxe automata-lib. On
vérifie que l'expression reconnaît exactement les mêmes mots que
l'automate, pour tous les mots jusqu'à une certaine longueur.
"""
import re
from itertools import product

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.regex.regex import (
    Alt, Cat, EMPTY, EPS, Star, Sym, alt, cat, parse, simplify, star,
    to_string,
)


def tous_les_mots(alphabet, longueur_max):
    for longueur in range(longueur_max + 1):
        for lettres in product(sorted(alphabet), repeat=longueur):
            yield "".join(lettres)


def accepte(expression, mot):
    if expression == "∅":
        return False
    return re.fullmatch(expression, mot) is not None


def meme_langage(automate, expression, longueur_max=6):
    return all(
        automate.accepts_input(mot) == accepte(expression, mot)
        for mot in tous_les_mots(automate.input_symbols, longueur_max)
    )


# ---------------------------------------------------------------------
# to_regex, to_regex_arden, variantes optimum : même langage que l'automate
# ---------------------------------------------------------------------

def test_to_regex_meme_langage(
    dfa_fig_3_1_a, dfa_fig_6_1_a, dfa_table_6_1_a, dfa_mod3,
    nfa_fig_7_1_a, nfa_epsilon,
):
    for automate in (dfa_fig_3_1_a, dfa_fig_6_1_a, dfa_table_6_1_a,
                     dfa_mod3, nfa_fig_7_1_a, nfa_epsilon):
        assert meme_langage(automate, automate.to_regex())


def test_to_regex_arden_meme_langage(
    dfa_fig_3_1_a, dfa_fig_6_1_a, dfa_table_6_1_a, dfa_mod3,
    nfa_fig_7_1_a, nfa_epsilon,
):
    for automate in (dfa_fig_3_1_a, dfa_fig_6_1_a, dfa_table_6_1_a,
                     dfa_mod3, nfa_fig_7_1_a, nfa_epsilon):
        assert meme_langage(automate, automate.to_regex_arden())


def test_to_regex_optimum_meme_langage(
    dfa_fig_3_1_a, dfa_fig_6_1_a, dfa_table_6_1_a, dfa_mod3,
    nfa_fig_7_1_a, nfa_epsilon,
):
    for automate in (dfa_fig_3_1_a, dfa_fig_6_1_a, dfa_table_6_1_a,
                     dfa_mod3, nfa_fig_7_1_a, nfa_epsilon):
        assert meme_langage(automate, automate.to_regex_optimum())


def test_to_regex_arden_optimum_meme_langage(
    dfa_fig_3_1_a, dfa_fig_6_1_a, dfa_table_6_1_a, dfa_mod3,
    nfa_fig_7_1_a, nfa_epsilon,
):
    for automate in (dfa_fig_3_1_a, dfa_fig_6_1_a, dfa_table_6_1_a,
                     dfa_mod3, nfa_fig_7_1_a, nfa_epsilon):
        assert meme_langage(automate, automate.to_regex_arden_optimum())


def test_optimum_nest_jamais_plus_long(dfa_fig_6_1_a, dfa_mod3, nfa_epsilon):
    for automate in (dfa_fig_6_1_a, dfa_mod3, nfa_epsilon):
        assert len(automate.to_regex_optimum()) <= len(automate.to_regex())
        assert (
            len(automate.to_regex_arden_optimum())
            <= len(automate.to_regex_arden())
        )


def test_to_regex_optimum_dfa_mod3_est_court(dfa_mod3):
    # (b|ab*ab*a)* est connue ; on exige seulement une expression pas
    # plus longue que celle-là.
    assert len(dfa_mod3.to_regex_optimum()) <= len("(b|ab*ab*a)*")


# ---------------------------------------------------------------------
# Cas limites : langage vide, mot vide seul
# ---------------------------------------------------------------------

def test_langage_vide(dfa_vide):
    assert dfa_vide.to_regex() == "∅"
    assert dfa_vide.to_regex_arden() == "∅"
    assert dfa_vide.to_regex_optimum() == "∅"
    assert dfa_vide.to_regex_arden_optimum() == "∅"


def test_mot_vide_seul(dfa_mot_vide_seul):
    assert dfa_mot_vide_seul.to_regex() == "()"
    assert dfa_mot_vide_seul.to_regex_arden() == "()"
    assert dfa_mot_vide_seul.to_regex_optimum() == "()"
    assert dfa_mot_vide_seul.to_regex_arden_optimum() == "()"


def test_symbole_non_ecrivable_leve_valueerror():
    automate = ExtendedDFA(
        states={'0'},
        input_symbols={'*'},
        transitions={'0': {'*': '0'}},
        initial_state='0',
        final_states={'0'},
    )
    with pytest.raises(ValueError):
        automate.to_regex()


# ---------------------------------------------------------------------
# Arbre d'expressions : constructeurs, simplification, affichage
# ---------------------------------------------------------------------

a, b, c = Sym('a'), Sym('b'), Sym('c')


def test_to_string_parentheses():
    assert to_string(a) == "a"
    assert to_string(EPS) == "()"
    assert to_string(EMPTY) == "∅"
    assert to_string(alt(a, b)) == "a|b"
    assert to_string(cat(a, alt(b, c))) == "a(b|c)"
    assert to_string(star(alt(a, b))) == "(a|b)*"
    assert to_string(star(cat(a, b))) == "(ab)*"
    assert to_string(star(a)) == "a*"
    assert to_string(alt(a, EPS)) == "a|()"


def test_constructeurs_identites_triviales():
    assert alt(a, EMPTY) == a
    assert alt(a, a) == a
    assert alt(alt(a, b), c) == alt(a, b, c)
    assert cat(a, EPS) == a
    assert cat(a, EMPTY) == EMPTY
    assert cat(cat(a, b), c) == cat(a, b, c)
    assert star(EMPTY) == EPS
    assert star(EPS) == EPS
    assert star(star(a)) == star(a)


def test_simplify():
    assert simplify(alt(a, star(a))) == star(a)
    assert simplify(alt(star(a), EPS)) == star(a)
    assert simplify(star(alt(a, EPS))) == star(a)
    assert simplify(cat(star(a), star(a))) == star(a)
    # Une expression déjà simple ne change pas.
    assert simplify(cat(a, alt(b, c))) == cat(a, alt(b, c))


# ---------------------------------------------------------------------
# Analyseur d'expressions (phase 3c)
# ---------------------------------------------------------------------

def test_parse_arbre():
    assert parse("a") == a
    assert parse("(a|b)*a") == cat(star(alt(a, b)), a)
    assert parse("a+") == cat(a, star(a))
    assert parse("a?") == alt(a, EPS)
    assert parse("()") == EPS
    assert parse("") == EPS
    assert parse("a|") == alt(a, EPS)
    assert parse("∅") == EMPTY
    assert parse(".a", alphabet={'a', 'b'}) == cat(alt(a, b), a)


def test_parse_et_to_string_sont_coherents():
    for texte in ["a", "a|b", "ab", "a*", "(a|b)*a", "a(b|c)*", "(ab)*c",
                  "a|()", "()", "∅"]:
        assert to_string(parse(texte)) == texte


def test_parse_erreurs():
    for texte in ["(a", "a)", "*a", "+", "a&b", "a{2}", "a\\b"]:
        with pytest.raises(ValueError):
            parse(texte)
    with pytest.raises(ValueError):
        parse("c", alphabet={'a', 'b'})      # lettre hors de l'alphabet
    with pytest.raises(ValueError):
        parse(".a")                          # joker sans alphabet


# ---------------------------------------------------------------------
# Thompson : ExtendedNFA.from_regex (phase 3c)
# ---------------------------------------------------------------------

def from_regex_meme_langage(texte, alphabet=("a", "b"), longueur_max=6):
    nfa = ExtendedNFA.from_regex(texte, input_symbols=set(alphabet))
    return all(
        nfa.accepts_input(mot) == accepte(texte, mot)
        for mot in tous_les_mots(alphabet, longueur_max)
    )


def test_from_regex_meme_langage_que_re():
    for texte in ["a", "ab", "a|b", "a*", "(a|b)*a", "a*b?", "(ab)+",
                  "a|()", "()", "(a|b)*abb", ".a", "a.b", "((a|b)*)*",
                  "(a*|b)*", "a+b+", "(a|b)?a"]:
        assert from_regex_meme_langage(texte), texte


def test_from_regex_langage_vide():
    nfa = ExtendedNFA.from_regex("∅", input_symbols={'a', 'b'})
    for mot in tous_les_mots(('a', 'b'), 4):
        assert not nfa.accepts_input(mot)
    union = ExtendedNFA.from_regex("a|∅", input_symbols={'a', 'b'})
    assert union.accepts_input("a")
    assert not union.accepts_input("")


def test_from_regex_construit_un_extendednfa():
    nfa = ExtendedNFA.from_regex("a|b", input_symbols={'a', 'b'})
    assert isinstance(nfa, ExtendedNFA)
    assert len(nfa.final_states) == 1


def test_from_regex_alphabet_deduit_de_lexpression():
    nfa = ExtendedNFA.from_regex("ab|c")
    assert nfa.input_symbols == {'a', 'b', 'c'}
    assert nfa.accepts_input("c")


def test_thompson_nombre_detats():
    # Thompson : 2 états par lettre ou mot vide, 2 de plus par union ou
    # étoile, les concaténations n'en ajoutent pas.
    def taille(texte):
        return len(ExtendedNFA.from_regex(
            texte, input_symbols={'a', 'b'}).states)
    assert taille("a") == 2
    assert taille("()") == 2
    assert taille("ab") == 4
    assert taille("a|b") == 6
    assert taille("a*") == 4


def test_from_regex_erreurs():
    for texte in ["(a", "a)", "*a", "a&b", "a{2}", "c"]:
        with pytest.raises(ValueError):
            ExtendedNFA.from_regex(texte, input_symbols={'a', 'b'})
    with pytest.raises(ValueError):
        ExtendedNFA.from_regex(".a")


# ---------------------------------------------------------------------
# Aller-retour : automate -> expression -> automate
# ---------------------------------------------------------------------

def test_aller_retour_automate_regex_automate(
    dfa_fig_3_1_a, dfa_fig_6_1_a, dfa_table_6_1_a, dfa_mod3, dfa_vide,
    dfa_mot_vide_seul, nfa_fig_7_1_a, nfa_epsilon,
):
    for automate in (dfa_fig_3_1_a, dfa_fig_6_1_a, dfa_table_6_1_a, dfa_mod3,
                     dfa_vide, dfa_mot_vide_seul, nfa_fig_7_1_a, nfa_epsilon):
        retour = ExtendedNFA.from_regex(
            automate.to_regex_optimum(), input_symbols=automate.input_symbols
        )
        for mot in tous_les_mots(automate.input_symbols, 6):
            assert automate.accepts_input(mot) == retour.accepts_input(mot), mot


# ---------------------------------------------------------------------
# Texte exact : sorties enregistrées du cours (TD3) et exemple de la doc
# ---------------------------------------------------------------------

def test_to_regex_exemple_de_la_doc(dfa_mod3):
    assert dfa_mod3.to_regex() == "(b*|b*ab*a((b|ab*ab*a))*ab*)"


def test_to_regex_identique_aux_sorties_du_cours_td3(
    automate_fig_3_1_b, automate_fig_3_1_c, automate_fig_3_1_d,
    automate_fig_3_1_e, automate_fig_3_1_f,
):
    assert automate_fig_3_1_b.to_regex() == "b*ab*a((a|b))*"
    assert automate_fig_3_1_c.to_regex() == "aa((a|b))*"
    assert automate_fig_3_1_d.to_regex() == (
        "(b*ab*|b*ab*a((b|ab*ab*a))*ab*ab*)"
    )
    assert automate_fig_3_1_e.to_regex() == "(a|aa(aaa)*aa)"
    assert automate_fig_3_1_f.to_regex() == (
        "(a(ba)*|(b|a(ba)*(a|bb))((ab|(b|aa)(ba)*(a|bb)))*(b|aa)(ba)*)"
    )


def test_to_regex_optimum_donne_le_meme_langage_que_le_cours(
    automate_fig_3_1_d, automate_fig_3_1_e,
):
    # Le cours donne (b|ab*ab*a)*ab* et (aaa)*a : l'écriture de
    # `to_regex_optimum()` peut différer, le langage est le même (vraie
    # équivalence de langages, pas des mots échantillons).
    cas = [(automate_fig_3_1_d, "(b|ab*ab*a)*ab*", {'a', 'b'}),
           (automate_fig_3_1_e, "(aaa)*a", {'a'})]
    for automate, du_cours, alphabet in cas:
        obtenu = ExtendedNFA.from_regex(
            automate.to_regex_optimum(), input_symbols=alphabet)
        attendu = ExtendedNFA.from_regex(du_cours, input_symbols=alphabet)
        assert obtenu.is_equivalent(attendu)


def test_styles_de_parentheses():
    expression = star(alt(a, b))
    assert to_string(expression) == "(a|b)*"
    assert to_string(expression, verbeux=True) == "((a|b))*"
    assert to_string(alt(a, b), verbeux=True) == "(a|b)"
    assert to_string(cat(a, alt(b, c)), verbeux=True) == "a(b|c)"
    assert to_string(star(cat(a, b)), verbeux=True) == "(ab)*"
    assert to_string(alt(a, EPS), verbeux=True) == "(a|())"


# ---------------------------------------------------------------------
# to_regex_optimum : reproductibilité, qualité, comparaison avec le cours
# ---------------------------------------------------------------------

def test_optimum_identique_aux_sorties_du_cours_td3(
    automate_fig_3_1_d, automate_fig_3_1_e, automate_fig_3_1_f,
    automate_16_7,
):
    # Textes exacts enregistrés dans TD3 : à longueur égale, le cours garde
    # l'expression la première dans l'ordre alphabétique.
    assert automate_fig_3_1_d.to_regex_optimum() == "(b|ab*ab*a)*ab*"
    assert automate_fig_3_1_e.to_regex_optimum() == "(aaa)*a"
    assert automate_fig_3_1_f.to_regex_optimum() == (
        "(ba)*(a|bb)(ab|(b|aa)(ba)*(a|bb))*"
    )
    assert automate_16_7.to_regex_optimum() == "(a|b|c)*b(a|b|c)"


def test_optimum_jamais_plus_long_que_le_cours_td3(automate_15_7_bis):
    # Le cours donne (47 caractères) :
    du_cours = "aab|baa(()|b)|((()|b)a|())aba(aba)*(()|a(()|b))"
    obtenu = automate_15_7_bis.to_regex_optimum()
    assert len(obtenu) <= len(du_cours)
    # Écrites différemment, mais de même langage (vraie équivalence).
    a = ExtendedNFA.from_regex(obtenu, input_symbols={'a', 'b'})
    b = ExtendedNFA.from_regex(du_cours, input_symbols={'a', 'b'})
    assert a.is_equivalent(b)
    assert automate_15_7_bis.is_equivalent(a)


def test_optimum_ne_depend_pas_de_la_graine_de_hachage_de_python():
    # L'ordre des éléments d'un ensemble de chaînes change d'une exécution
    # de Python à l'autre (PYTHONHASHSEED). Les expressions produites ne
    # doivent pas en dépendre : on relance le même calcul avec plusieurs
    # graines et on compare les résultats.
    import os
    import subprocess
    import sys

    programme = (
        "from automata_extensions.fa import ExtendedNFA\n"
        "n = ExtendedNFA(states={'1','2','3'}, input_symbols={'a','b','c'},\n"
        "    transitions={'1': {'a': {'1'}, 'b': {'1','2'}, 'c': {'1'}},\n"
        "                 '2': {'a': {'3'}, 'b': {'3'}, 'c': {'3'}}, '3': {}},\n"
        "    initial_state='1', final_states={'3'})\n"
        "d = n.to_dfa()\n"
        "for m in (d.to_regex, d.to_regex_arden, d.to_regex_optimum, "
        "d.to_regex_arden_optimum, n.to_regex, n.to_regex_optimum):\n"
        "    print(m())\n"
    )
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    resultats = set()
    for graine in ("0", "1", "2", "3"):
        environnement = dict(os.environ, PYTHONHASHSEED=graine)
        environnement["PYTHONPATH"] = os.pathsep.join(
            [racine] + [p for p in sys.path if p]
        )
        sortie = subprocess.run(
            [sys.executable, "-c", programme], capture_output=True,
            text=True, env=environnement, cwd=racine,
        )
        assert sortie.returncode == 0, sortie.stderr
        resultats.add(sortie.stdout)
    assert len(resultats) == 1


# ---------------------------------------------------------------------
# simplify : nouvelles identités
# ---------------------------------------------------------------------

def test_simplify_epsilon_ou_x_etoile_x():
    x = alt(a, b)
    assert simplify(alt(EPS, cat(x, star(x)))) == star(x)
    assert simplify(alt(EPS, cat(star(x), x))) == star(x)       # x* x
    assert to_string(simplify(alt(EPS, cat(a, star(a))))) == "a*"


def test_simplify_fusion_de_p_q_et_p_x_etoile_x_q():
    # b | a·a*·b  =  a*·b
    assert simplify(alt(b, cat(a, star(a), b))) == cat(star(a), b)
    # c | a·a*·c  =  a*·c , avec b à côté (exemple du cours : (a*c|b)*)
    assert to_string(
        simplify(star(alt(b, c, cat(a, star(a), c))))
    ) == "(b|a*c)*"


def test_simplify_factorise_seulement_si_cest_plus_court():
    # b·b* | b·b*·a | b·b*·c  ->  b·b*·(() | a | c) : 11 caractères au lieu de 13
    b_etoile = cat(b, star(b))
    resultat = simplify(alt(b_etoile, cat(b_etoile, a), cat(b_etoile, c)))
    assert to_string(resultat) == "bb*(()|a|c)"
    # a·b | a·c : 5 caractères ; factorisé a(b|c) en ferait 6 : inchangé.
    assert to_string(simplify(alt(cat(a, b), cat(a, c)))) == "ab|ac"


def test_simplify_factorise_un_suffixe_commun():
    # abcd | efcd | ghcd (14 caractères)  ->  (ab|ef|gh)cd (12 caractères)
    mots = ("ab", "ef", "gh")
    termes = [cat(*[Sym(l) for l in m + "cd"]) for m in mots]
    assert to_string(simplify(alt(*termes))) == "(ab|ef|gh)cd"


def expression_aleatoire(rng, profondeur):
    if profondeur == 0 or rng.random() < 0.2:
        return rng.choice([a, b, a, b, EPS])
    choix = rng.choice(["alt", "cat", "star", "motif_etoile", "prefixe"])
    sous = lambda: expression_aleatoire(rng, profondeur - 1)
    if choix == "star":
        return star(sous())
    if choix == "motif_etoile":              # p·x·x*·q | p·q
        p, x, q = sous(), sous(), sous()
        return alt(cat(p, x, star(x), q), cat(p, q))
    if choix == "prefixe":                   # p·r | p·s | p·t
        p = sous()
        return alt(cat(p, sous()), cat(p, sous()), cat(p, sous()))
    parties = [sous() for _ in range(rng.choice([2, 2, 3]))]
    return alt(*parties) if choix == "alt" else cat(*parties)


def test_simplify_conserve_le_langage_sur_des_expressions_aleatoires():
    import random

    rng = random.Random(20241113)
    verifiees = modifiees = 0
    while verifiees < 250:
        expression = expression_aleatoire(rng, 3)
        avant = to_string(expression)
        if len(avant) > 60:
            # Le module `re` de Python, qui sert d'arbitre, devient
            # exponentiellement lent sur des étoiles très imbriquées.
            continue
        simplifiee = simplify(expression)
        apres = to_string(simplifiee)
        verifiees += 1
        modifiees += simplifiee != expression
        for mot in tous_les_mots(('a', 'b'), 5):
            assert accepte(avant, mot) == accepte(apres, mot), (
                avant, apres, mot,
            )
    # Le test serait creux si simplify ne changeait presque rien.
    assert modifiees > 50
