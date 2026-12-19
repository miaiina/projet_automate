# -*- coding: utf-8 -*-
"""
Exemples de la documentation PDF : un exemple COMPLET par entrée.

Chaque exemple est un programme Python autonome (imports et automates
compris) : on peut le copier-coller dans un fichier ou un notebook et
l'exécuter tel quel. `docs/generer_documentation.py` exécute chacun d'eux
et place dans le PDF la sortie réellement produite.

La clé est le nom qualifié de l'entrée : `Classe.methode` ou `fonction`.
Les sorties sont rendues déterministes (ensembles triés) pour que le PDF
soit reproductible d'une session à l'autre.
"""

# ---------------------------------------------------------------------
# Morceaux de code communs (repris tels quels dans chaque exemple)
# ---------------------------------------------------------------------

IMPORT_DFA = "from automata_extensions.fa import ExtendedDFA\n"
IMPORT_NFA = "from automata_extensions.fa import ExtendedNFA\n"
IMPORT_DFA_NFA = (
    "from automata_extensions.fa import ExtendedDFA, ExtendedNFA\n"
)

# Figure 3.1.d du TD3 : compte les « a » modulo 3 (unique état final : 2).
DFA_FIG = '''
# Figure 3.1.d : mots dont le nombre de « a » est congru à 1 modulo 3
a = ExtendedDFA(
    states={"1", "2", "3"},
    input_symbols={"a", "b"},
    transitions={
        "1": {"a": "2", "b": "1"},
        "2": {"a": "3", "b": "2"},
        "3": {"a": "1", "b": "3"},
    },
    initial_state="1",
    final_states={"2"},
)
'''

# DFA avec un état inaccessible (3) et un état puits (2).
DFA_MORT = '''
# L'état 3 est inaccessible ; l'état 2 est un puits (aucun final atteignable)
a = ExtendedDFA(
    states={"0", "1", "2", "3"},
    input_symbols={"a", "b"},
    transitions={
        "0": {"a": "1", "b": "2"},
        "1": {"a": "1", "b": "1"},
        "2": {"a": "2", "b": "2"},
        "3": {"a": "0", "b": "3"},
    },
    initial_state="0",
    final_states={"1"},
)
'''

# Automate du notebook Cours06 (8 états, 5 classes d'équivalence).
DFA_COURS6 = '''
# Automate du notebook Cours06
a = ExtendedDFA(
    states={"1", "2", "3", "4", "5", "6", "7", "8"},
    input_symbols={"a", "b"},
    transitions={
        "1": {"a": "2", "b": "6"}, "2": {"a": "7", "b": "3"},
        "3": {"a": "1", "b": "3"}, "4": {"a": "3", "b": "7"},
        "5": {"a": "8", "b": "6"}, "6": {"a": "3", "b": "7"},
        "7": {"a": "7", "b": "5"}, "8": {"a": "7", "b": "3"},
    },
    initial_state="1",
    final_states={"3"},
)
'''

# DFA partiel (transition manquante) : langage a*.
DFA_PARTIEL = '''
# DFA partiel : il manque la transition « b » (langage a*)
a = ExtendedDFA(
    states={"0"},
    input_symbols={"a", "b"},
    transitions={"0": {"a": "0"}},
    initial_state="0",
    final_states={"0"},
    allow_partial=True,
)
'''

# Fabrique de DFA : nombre de « a » multiple de k (pour les opérations).
MULTIPLE = '''
def multiple_de(k):
    """DFA : mots sur {a, b} dont le nombre de « a » est multiple de k."""
    return ExtendedDFA(
        states={str(i) for i in range(k)},
        input_symbols={"a", "b"},
        transitions={
            str(i): {"a": str((i + 1) % k), "b": str(i)} for i in range(k)
        },
        initial_state="0",
        final_states={"0"},
    )


pair = multiple_de(2)      # nombre pair de « a »
mult4 = multiple_de(4)     # nombre de « a » multiple de 4
'''

# NFA avec epsilon-transition : langage a* | a+b+ (clé "" = epsilon).
NFA_EPS = '''
# NFA avec une epsilon-transition (clé "" = mot vide) : langage a* | a+b+
n = ExtendedNFA(
    states={"p", "q", "r"},
    input_symbols={"a", "b"},
    transitions={
        "p": {"a": {"p", "q"}, "": {"r"}},
        "q": {"b": {"q"}},
        "r": {"a": {"r"}},
    },
    initial_state="p",
    final_states={"q", "r"},
)
'''

# NFA sans epsilon : mots terminés par « ab ».
NFA_AB = '''
# NFA : mots sur {a, b} qui se terminent par « ab »
n = ExtendedNFA(
    states={"0", "1", "2"},
    input_symbols={"a", "b"},
    transitions={
        "0": {"a": {"0", "1"}, "b": {"0"}},
        "1": {"b": {"2"}},
        "2": {},
    },
    initial_state="0",
    final_states={"2"},
)
'''

GRAMMAIRE = '''
# Grammaire linéaire à droite : mots de {a, b}* où chaque « b » est suivi d'un « a »
texte = """
S -> aS | bA | ε
A -> aS
"""
'''


def _ex(*morceaux):
    """Assemble les morceaux d'un exemple (le dernier est la suite)."""
    return "".join(morceaux).strip("\n") + "\n"


EXEMPLES = {}

# ---------------------------------------------------------------------
# Classes d'automates
# ---------------------------------------------------------------------

EXEMPLES["ExtendedDFA"] = _ex(IMPORT_DFA, "from automata.fa.dfa import DFA\n", DFA_FIG, '''
print(a.accepts_input("bab"), a.accepts_input("abab"))
print(isinstance(a, DFA))   # hérite de automata.fa.dfa.DFA
''')

EXEMPLES["ExtendedDFA.copy"] = _ex(IMPORT_DFA, DFA_FIG, '''
b = a.copy()
print(b == a, b is a)
''')

EXEMPLES["ExtendedFA"] = _ex(IMPORT_DFA, "from automata_extensions.fa.fa import ExtendedFA\n", DFA_FIG, '''
print(isinstance(a, ExtendedFA))
print(sorted(a._successors("1")))   # successeurs : l'interface commune DFA/NFA/GNFA
''')

EXEMPLES["ExtendedGNFA"] = _ex(
    "from automata_extensions.fa import ExtendedGNFA\n", '''
# GNFA : les arêtes sont étiquetées par des expressions régulières
g = ExtendedGNFA(
    states={"debut", "q", "fin"},
    input_symbols={"a", "b"},
    transitions={
        "debut": {"q": "", "fin": None},
        "q": {"q": "a|b", "fin": ""},
    },
    initial_state="debut",
    final_state="fin",
)
print(sorted(g.states))
print(sorted(g.useful_states()))    # méthode d'analyse ajoutée par l'extension
print(g.to_regex())                 # méthode d'automata-lib : (a|b)*
''')

EXEMPLES["ExtendedNFA"] = _ex(IMPORT_NFA, "from automata.fa.nfa import NFA\n", NFA_AB, '''
print(n.accepts_input("aab"), n.accepts_input("aba"))
print(isinstance(n, NFA))   # hérite de automata.fa.nfa.NFA
''')

EXEMPLES["ExtendedNFA.copy"] = _ex(IMPORT_NFA, NFA_AB, '''
m = n.copy()
print(m == n, m is n)
''')

EXEMPLES["ExtendedNFA.eliminate_lambda"] = _ex(IMPORT_NFA, NFA_EPS, '''
# Redirige vers remove_epsilon_transitions()
sans = n.eliminate_lambda()
print("" in sans.transitions["p"])
print(sans.is_equivalent(n))
''')

EXEMPLES["ExtendedNFA.from_regex"] = _ex(IMPORT_NFA, '''
# Construction de Thompson
n = ExtendedNFA.from_regex("(a|b)*ab")
print(len(n.states))
print(n.accepts_input("bbab"), n.accepts_input("abb"))
''')

EXEMPLES["ExtendedNFA.from_grammar"] = _ex(IMPORT_NFA, "from automata_extensions.grammar import Grammar\n", GRAMMAIRE, '''
g = Grammar.from_string(texte)
n = ExtendedNFA.from_grammar(g)
print(n.accepts_input("aaba"), n.accepts_input("aab"))
''')

EXEMPLES["ExtendedNFA.from_grammar_string"] = _ex(IMPORT_NFA, GRAMMAIRE, '''
n = ExtendedNFA.from_grammar_string(texte)
print(n.accepts_input("aab"), n.accepts_input("aaba"), n.accepts_input(""))
''')

# ---------------------------------------------------------------------
# Analyse
# ---------------------------------------------------------------------

EXEMPLES["AnalyseMixin.accessible_states"] = _ex(IMPORT_DFA, DFA_MORT, '''
print(sorted(a.accessible_states()))
''')

EXEMPLES["AnalyseMixin.coaccessible_states"] = _ex(IMPORT_DFA, DFA_MORT, '''
print(sorted(a.coaccessible_states()))
''')

EXEMPLES["AnalyseMixin.useful_states"] = _ex(IMPORT_DFA, DFA_MORT, '''
print(sorted(a.useful_states()))
''')

EXEMPLES["AnalyseMixin.is_trim"] = _ex(IMPORT_DFA, DFA_MORT, '''
print(a.is_trim(), a.trim().is_trim())
''')

EXEMPLES["AnalyseMixin.trim"] = _ex(IMPORT_DFA, DFA_MORT, '''
t = a.trim()
print(sorted(t.states))
print(t.is_equivalent(a))
''')

EXEMPLES["AnalyseMixin.is_deterministic"] = _ex(IMPORT_DFA_NFA, DFA_FIG, NFA_AB, '''
print(a.is_deterministic(), n.is_deterministic())
''')

EXEMPLES["AnalyseMixin.is_complete"] = _ex(IMPORT_DFA, DFA_PARTIEL, '''
print(a.is_complete(), a.complete().is_complete())
''')

EXEMPLES["AnalyseMixin.pair_table"] = _ex(IMPORT_DFA, DFA_COURS6, '''
table = a.pair_table()
print(table[frozenset({"1", "5"})])                 # None : états équivalents
print(table[frozenset({"1", "2"})])                 # 1 : distingués au passage 1
print(sum(1 for v in table.values() if v is None))  # 3 paires équivalentes
''')

EXEMPLES["AnalyseMixin.distinguishable_states"] = _ex(IMPORT_DFA, DFA_COURS6, '''
paires = a.distinguishable_states()
print(len(paires))
print(sorted(tuple(sorted(p)) for p in paires)[:4])
''')

EXEMPLES["AnalyseMixin.pair_table_str"] = _ex(IMPORT_DFA, DFA_COURS6, '''
print(a.pair_table_str())
print()
print(a.pair_table_str(show_round=True))   # numéro de passage de chaque paire
''')

EXEMPLES["AnalyseMixin.print_pair_table"] = _ex(IMPORT_DFA, DFA_COURS6, '''
a.print_pair_table()
''')

EXEMPLES["AnalyseMixin.equivalence_classes"] = _ex(IMPORT_DFA, DFA_COURS6, '''
print(sorted(map(sorted, a.equivalence_classes())))
''')

EXEMPLES["AnalyseMixin.is_minimal"] = _ex(IMPORT_DFA, DFA_COURS6, '''
print(a.is_minimal(), a.minimize().is_minimal())
''')

EXEMPLES["AnalyseMixin.minimize"] = _ex(IMPORT_DFA, DFA_COURS6, '''
m = a.minimize()
print(len(a.states), "->", len(m.states))
print(sorted(m.states))
print(m.is_equivalent(a))
''')

# ---------------------------------------------------------------------
# Conversions
# ---------------------------------------------------------------------

EXEMPLES["ConversionsMixin.epsilon_closure"] = _ex(IMPORT_NFA, NFA_EPS, '''
print(sorted(n.epsilon_closure("p")))
print(sorted(n.epsilon_closure("q")))
''')

EXEMPLES["ConversionsMixin.epsilon_closure_of_set"] = _ex(IMPORT_NFA, NFA_EPS, '''
print(sorted(n.epsilon_closure_of_set({"p", "q"})))
''')

EXEMPLES["ConversionsMixin.remove_epsilon_transitions"] = _ex(IMPORT_NFA, NFA_EPS, '''
sans = n.remove_epsilon_transitions()
print(any("" in t for t in sans.transitions.values()))
print(sans.is_equivalent(n))
''')

EXEMPLES["ConversionsMixin.determinize"] = _ex(IMPORT_NFA, NFA_EPS, '''
d = n.determinize()
print(len(d.states), d.is_complete(), d.is_deterministic())
print(d.is_equivalent(n))
''')

EXEMPLES["ConversionsMixin.to_dfa"] = _ex(IMPORT_NFA, NFA_AB, '''
d = n.to_dfa()          # alias de determinize()
print(len(d.states))
print(d.accepts_input("aab"), d.accepts_input("aba"))
''')

EXEMPLES["ConversionsMixin.complete"] = _ex(IMPORT_DFA, DFA_PARTIEL, '''
c = a.complete()        # ajoute un état puits nommé "puits"
print(sorted(c.states))
print(dict(sorted(c.transitions["puits"].items())))
''')

EXEMPLES["ConversionsMixin.to_regex"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.to_regex())     # élimination d'états, style du cours
''')

EXEMPLES["ConversionsMixin.to_regex_arden"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.to_regex_arden())   # résolution du système d'équations (lemme d'Arden)
''')

EXEMPLES["ConversionsMixin.to_regex_optimum"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.to_regex_optimum())   # essaie tous les ordres d'élimination
''')

EXEMPLES["ConversionsMixin.to_regex_arden_optimum"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.to_regex_arden_optimum())
''')

EXEMPLES["ConversionsMixin.reverse"] = _ex(IMPORT_NFA, NFA_AB, '''
r = n.reverse()         # mots écrits à l'envers : commencent par « ba »
print(r.accepts_input("baa"), r.accepts_input("aab"))
''')

EXEMPLES["ConversionsMixin.brzozowski_minimize"] = _ex(IMPORT_DFA, DFA_COURS6, '''
m = a.brzozowski_minimize()     # inverser, déterminiser, deux fois
print(len(m.states))
print(m.is_equivalent(a))
''')

# ---------------------------------------------------------------------
# Grammaires
# ---------------------------------------------------------------------

EXEMPLES["GrammaireMixin.to_grammar"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.to_grammar())
''')

EXEMPLES["GrammaireMixin.derivation_tree"] = _ex(IMPORT_DFA, DFA_FIG, '''
arbre = a.derivation_tree("bab")
print(arbre.sequence())
''')

# ---------------------------------------------------------------------
# Graphe
# ---------------------------------------------------------------------

EXEMPLES["GrapheMixin.reachable_states"] = _ex(IMPORT_DFA, DFA_MORT, '''
print(sorted(a.reachable_states("0")))
print(sorted(a.reachable_states("3")))
''')

EXEMPLES["GrapheMixin.is_accessible"] = _ex(IMPORT_DFA, DFA_MORT, '''
print(a.is_accessible("1"), a.is_accessible("3"))
''')

EXEMPLES["GrapheMixin.is_coaccessible"] = _ex(IMPORT_DFA, DFA_MORT, '''
print(a.is_coaccessible("0"), a.is_coaccessible("2"))
''')

EXEMPLES["GrapheMixin.bfs"] = _ex(IMPORT_DFA, DFA_COURS6, '''
print(a.bfs())
''')

EXEMPLES["GrapheMixin.dfs"] = _ex(IMPORT_DFA, DFA_COURS6, '''
print(a.dfs())
print(a.dfs(recursive=True) == a.dfs())
''')

EXEMPLES["GrapheMixin.has_cycle"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.has_cycle())
''')

EXEMPLES["GrapheMixin.has_cycle_from"] = _ex(IMPORT_DFA, DFA_PARTIEL, '''
print(a.has_cycle_from("0"))    # la boucle sur « a »
''')

EXEMPLES["GrapheMixin.strongly_connected_components"] = _ex(IMPORT_DFA, DFA_COURS6, '''
for composante in a.strongly_connected_components():
    print(sorted(composante))
''')

EXEMPLES["GrapheMixin.is_strongly_connected"] = _ex(IMPORT_DFA, DFA_FIG, DFA_MORT.replace("a = ", "mort = ").replace("states={", "states={", 1), '''
print(a.is_strongly_connected(), mort.is_strongly_connected())
''')

EXEMPLES["GrapheMixin.induced_subautomaton"] = _ex(IMPORT_DFA, DFA_MORT, '''
s = a.induced_subautomaton({"0", "1"})
print(sorted(s.states))
print(dict(s.transitions["0"]))   # la transition « b » vers 2 a disparu
''')

EXEMPLES["GrapheMixin.accepts"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.accepts("bab"), a.accepts("abab"))   # alias de accepts_input
''')

# ---------------------------------------------------------------------
# Opérations
# ---------------------------------------------------------------------

EXEMPLES["OperationsMixin.product"] = _ex(IMPORT_DFA, MULTIPLE, '''
# Produit synchronisé : on choisit les états finaux avec une fonction
p = pair.product(mult4, lambda s1, s2: s1 in pair.final_states and s2 not in mult4.final_states)
print(len(p.states))
print(p.accepts_input("aa"), p.accepts_input("aaaa"))   # pair mais pas multiple de 4
''')

EXEMPLES["OperationsMixin.intersection"] = _ex(IMPORT_DFA, MULTIPLE, '''
i = multiple_de(2).intersection(multiple_de(3))
print(i.accepts_input("aaaaaa"), i.accepts_input("aaaa"))   # multiples de 6
''')

EXEMPLES["OperationsMixin.difference"] = _ex(IMPORT_DFA, MULTIPLE, '''
d = pair.difference(mult4)
print(d.accepts_input("aa"), d.accepts_input("aaaa"))
''')

EXEMPLES["OperationsMixin.symmetric_difference"] = _ex(IMPORT_DFA, MULTIPLE, '''
s = pair.symmetric_difference(mult4)
print(s.accepts_input("aa"), s.accepts_input("aaaa"), s.accepts_input("a"))
''')

EXEMPLES["OperationsMixin.union"] = _ex(IMPORT_DFA, MULTIPLE, '''
u = multiple_de(2).union(multiple_de(3))
print(u.accepts_input("aaa"), u.accepts_input("aa"), u.accepts_input("a"))
''')

EXEMPLES["OperationsMixin.complement"] = _ex(IMPORT_DFA, MULTIPLE, '''
c = pair.complement()
print(c.accepts_input("a"), c.accepts_input("aa"))
''')

EXEMPLES["OperationsMixin.concatenation"] = _ex(IMPORT_DFA, MULTIPLE, '''
c = multiple_de(2).concatenation(multiple_de(3))   # NFA
print(c.accepts_input("aaa"), c.accepts_input("a"))
''')

EXEMPLES["OperationsMixin.kleene_star"] = _ex(IMPORT_DFA, DFA_FIG, '''
e = a.kleene_star()     # (mots à 1 modulo 3)*
print(e.accepts_input(""), e.accepts_input("aaaa"), e.accepts_input("aa"))
''')

# ---------------------------------------------------------------------
# Mode pas à pas
# ---------------------------------------------------------------------

EXEMPLES["PasAPasMixin.determinization_steps"] = _ex(IMPORT_NFA, NFA_EPS, '''
for sous_ensemble, successeurs in n.determinization_steps():
    print(sorted(sous_ensemble), {s: sorted(t) for s, t in successeurs.items()})
''')

EXEMPLES["PasAPasMixin.determinization_table"] = _ex(IMPORT_NFA, NFA_EPS, '''
print(n.determinization_table())
''')

EXEMPLES["PasAPasMixin.moore_partitions"] = _ex(IMPORT_DFA, DFA_COURS6, '''
for numero, partition in enumerate(a.moore_partitions()):
    print(f"P{numero}", sorted(map(sorted, partition)))
''')

EXEMPLES["PasAPasMixin.moore_partitions_str"] = _ex(IMPORT_DFA, DFA_COURS6, '''
print(a.moore_partitions_str())
''')

EXEMPLES["PasAPasMixin.to_regex_steps"] = _ex(IMPORT_DFA, DFA_FIG, '''
etapes = a.to_regex_steps(order=["2", "1", "3"])
print(len(etapes))
print(etapes[-1]["aretes"])     # une seule arête : début -> fin
''')

EXEMPLES["PasAPasMixin.to_regex_steps_str"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.to_regex_steps_str(order=["2", "1", "3"]))
''')

# ---------------------------------------------------------------------
# Quotients
# ---------------------------------------------------------------------

EXEMPLES["QuotientMixin.left_quotient_word"] = _ex(IMPORT_DFA, DFA_FIG, '''
q = a.left_quotient_word("a")   # { w | aw est dans le langage }
print(q.accepts_input("aaa"), q.accepts_input("a"))
''')

EXEMPLES["QuotientMixin.right_quotient_word"] = _ex(IMPORT_DFA, DFA_FIG, '''
q = a.right_quotient_word("a")  # { w | wa est dans le langage }
print(q.accepts_input("a"), q.accepts_input("aaa"))
''')

EXEMPLES["QuotientMixin.residual_automaton"] = _ex(IMPORT_DFA, DFA_COURS6, '''
r = a.residual_automaton()      # automate minimal, états q0, q1, ...
print(sorted(r.states))
print(r.is_equivalent(a))
''')

EXEMPLES["QuotientMixin.quotient_by"] = _ex(IMPORT_DFA, DFA_FIG, '''
# Fusion des états 1 et 2 (association état -> représentant)
q = a.quotient_by({"1": "1", "2": "1", "3": "3"})
print(sorted(q.states))
''')

# ---------------------------------------------------------------------
# Relations entre langages
# ---------------------------------------------------------------------

EXEMPLES["RelationsMixin.is_empty"] = _ex(IMPORT_DFA, DFA_MORT, '''
print(a.is_empty(), a.difference(a).is_empty())
''')

EXEMPLES["RelationsMixin.is_finite"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.is_finite())
fini = a.intersection(a.complement())
print(fini.is_finite())
''')

EXEMPLES["RelationsMixin.is_universal"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.is_universal(), a.union(a.complement()).is_universal())
''')

EXEMPLES["RelationsMixin.shortest_word"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(repr(a.shortest_word()))              # 'a'
print(a.complement().shortest_word() == "")  # le mot vide
''')

EXEMPLES["RelationsMixin.inclusion_counterexample"] = _ex(IMPORT_DFA, MULTIPLE, '''
print(repr(pair.inclusion_counterexample(mult4)))    # 'aa' : pair, pas multiple de 4
print(mult4.inclusion_counterexample(pair))          # None : inclusion vraie
''')

EXEMPLES["RelationsMixin.is_included_in"] = _ex(IMPORT_DFA, MULTIPLE, '''
print(mult4.is_included_in(pair), pair.is_included_in(mult4))
''')

EXEMPLES["RelationsMixin.equivalence_counterexample"] = _ex(IMPORT_DFA, MULTIPLE, '''
print(repr(pair.equivalence_counterexample(mult4)))
print(pair.equivalence_counterexample(multiple_de(2)))
''')

EXEMPLES["RelationsMixin.is_equivalent"] = _ex(IMPORT_DFA, MULTIPLE, '''
print(pair.is_equivalent(multiple_de(2)), pair.is_equivalent(mult4))
''')

EXEMPLES["RelationsMixin.is_disjoint_from"] = _ex(IMPORT_DFA, MULTIPLE, '''
print(pair.is_disjoint_from(pair.complement()), pair.is_disjoint_from(mult4))
''')

EXEMPLES["RelationsMixin.is_isomorphic_to"] = _ex(IMPORT_DFA, MULTIPLE, '''
# Même automate, états renommés
renomme = ExtendedDFA(
    states={"x", "y"},
    input_symbols={"a", "b"},
    transitions={"x": {"a": "y", "b": "x"}, "y": {"a": "x", "b": "y"}},
    initial_state="x",
    final_states={"x"},
)
print(pair.is_isomorphic_to(renomme), pair.is_isomorphic_to(mult4))
''')

# ---------------------------------------------------------------------
# Algèbre
# ---------------------------------------------------------------------

EXEMPLES["AlgebreMixin.syntactic_monoid"] = _ex(IMPORT_DFA, DFA_FIG, '''
monoide = a.syntactic_monoid()
for mot, action in monoide.items():
    print(repr(mot), action)
''')

EXEMPLES["AlgebreMixin.is_morphism_to"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.is_morphism_to(a, {"1": "1", "2": "2", "3": "3"}))   # l'identité
print(a.is_morphism_to(a, {"1": "2", "2": "2", "3": "2"}))
''')

EXEMPLES["AlgebreMixin.project"] = _ex(IMPORT_DFA, DFA_FIG, '''
# Projection : on efface les « b » et on renomme « a » en « x »
p = a.project({"a": "x", "b": None})
print(p.accepts_input("x"), p.accepts_input("xx"))
''')

EXEMPLES["AlgebreMixin.is_prefix_closed"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.is_prefix_closed())
print(a.complement().intersection(a.complement()).is_prefix_closed())
''')

EXEMPLES["AlgebreMixin.prefix_closed_sublanguage"] = _ex(IMPORT_DFA, DFA_FIG, '''
s = a.prefix_closed_sublanguage()   # le mot vide n'est pas dans L : sous-langage vide
print(s.is_empty())
''')

# ---------------------------------------------------------------------
# Visualisation
# ---------------------------------------------------------------------

EXEMPLES["VisualisationMixin.execution_trace"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.execution_trace("bab"))
''')

EXEMPLES["VisualisationMixin.dot"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.dot())
''')

EXEMPLES["VisualisationMixin.svg"] = _ex(IMPORT_DFA, DFA_FIG, '''
dessin = a.svg(highlight="abab")    # parcours du mot en rouge
print(dessin.startswith("<?xml"), "</svg>" in dessin)
''')

EXEMPLES["VisualisationMixin.png"] = _ex(IMPORT_DFA, DFA_FIG, '''
octets = a.png()
print(octets[:4] == b"\\x89PNG")
''')

EXEMPLES["VisualisationMixin.pdf"] = _ex(IMPORT_DFA, DFA_FIG, '''
octets = a.pdf()
print(octets[:4])
''')

EXEMPLES["VisualisationMixin.save"] = _ex(IMPORT_DFA, DFA_FIG, '''
import os
import tempfile

with tempfile.TemporaryDirectory() as dossier:
    chemin = a.save(os.path.join(dossier, "a.tikz"))   # le format suit l'extension
    print(os.path.basename(str(chemin)))
    print(open(chemin, encoding="utf-8").read().startswith("\\\\begin{tikzpicture}"))
''')

EXEMPLES["VisualisationMixin.tikz"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.tikz())
''')

EXEMPLES["VisualisationMixin.latex"] = _ex(IMPORT_DFA, DFA_FIG, '''
document = a.latex()    # document autonome, à compiler avec pdflatex
print(document.splitlines()[0])
print("\\\\end{document}" in document)
''')

EXEMPLES["VisualisationMixin.transition_table"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.transition_table())
''')

EXEMPLES["VisualisationMixin.animate"] = _ex(IMPORT_DFA, DFA_FIG, '''
html = a.animate("abab")        # page HTML autonome : à afficher dans un notebook
print(html.lstrip()[:15])
print("Suivant" in html)
''')

# ---------------------------------------------------------------------
# Grammaires (paquet grammar)
# ---------------------------------------------------------------------

EXEMPLES["Rule"] = _ex('''
from automata_extensions.grammar import Rule

r = Rule(left="S", word="a", right="S")     # S -> aS
print(r)
print(Rule(left="A", word=""))              # A -> ε
''')

EXEMPLES["Grammar"] = _ex('''
from automata_extensions.grammar import Grammar, Rule

g = Grammar(start="S", rules=(Rule("S", "a", "S"), Rule("S", "b")))
print(g)
''')

EXEMPLES["Grammar.non_terminals"] = _ex("from automata_extensions.grammar import Grammar\n", GRAMMAIRE, '''
g = Grammar.from_string(texte)
print(sorted(g.non_terminals))
''')

EXEMPLES["Grammar.terminals"] = _ex("from automata_extensions.grammar import Grammar\n", GRAMMAIRE, '''
g = Grammar.from_string(texte)
print(sorted(g.terminals))
''')

EXEMPLES["Grammar.rules_of"] = _ex("from automata_extensions.grammar import Grammar\n", GRAMMAIRE, '''
g = Grammar.from_string(texte)
for regle in g.rules_of("S"):
    print(regle)
''')

EXEMPLES["Grammar.from_string"] = _ex("from automata_extensions.grammar import Grammar\n", GRAMMAIRE, '''
g = Grammar.from_string(texte)
print(g.start)
print(g)
''')

EXEMPLES["Grammar.generates"] = _ex("from automata_extensions.grammar import Grammar\n", GRAMMAIRE, '''
g = Grammar.from_string(texte)
print(g.generates("aaba"), g.generates("aab"), g.generates(""))
''')

EXEMPLES["DerivationStep"] = _ex(IMPORT_DFA, DFA_FIG, '''
etape = a.derivation_tree("ba")     # une DerivationStep : la première étape
print(etape.prefix == "", etape.non_terminal)
print(etape.rule)
''')

EXEMPLES["DerivationStep.form"] = _ex(IMPORT_DFA, DFA_FIG, '''
etape = a.derivation_tree("ba")
print([e.form() for e in etape.steps()])
''')

EXEMPLES["DerivationStep.steps"] = _ex(IMPORT_DFA, DFA_FIG, '''
etape = a.derivation_tree("ba")
print(len(etape.steps()))
''')

EXEMPLES["DerivationStep.word"] = _ex(IMPORT_DFA, DFA_FIG, '''
etape = a.derivation_tree("bab")
print(etape.word())
''')

EXEMPLES["DerivationStep.sequence"] = _ex(IMPORT_DFA, DFA_FIG, '''
print(a.derivation_tree("bab").sequence())
''')

# ---------------------------------------------------------------------
# Expressions régulières (paquet regex)
# ---------------------------------------------------------------------

REGEX_IMPORT = (
    "from automata_extensions.regex.regex import (\n"
    "    Alt, Cat, Empty, Eps, Star, Sym, alt, cat, star, parse, to_string,\n"
    ")\n"
)

EXEMPLES["Regex"] = _ex('''
from automata_extensions.regex.regex import Regex, Sym, parse

print(isinstance(Sym("a"), Regex), isinstance(parse("a*b"), Regex))
''')

EXEMPLES["Empty"] = _ex('''
from automata_extensions.regex.regex import Empty, to_string

print(to_string(Empty()))       # le langage vide s'écrit ∅
''')

EXEMPLES["Eps"] = _ex('''
from automata_extensions.regex.regex import Eps, to_string

print(to_string(Eps()))         # le mot vide s'écrit ()
''')

EXEMPLES["Sym"] = _ex('''
from automata_extensions.regex.regex import Sym, to_string

print(to_string(Sym("a")))
''')

EXEMPLES["Cat"] = _ex('''
from automata_extensions.regex.regex import Cat, Sym, to_string

print(to_string(Cat((Sym("a"), Sym("b")))))
''')

EXEMPLES["Alt"] = _ex('''
from automata_extensions.regex.regex import Alt, Sym, to_string

print(to_string(Alt((Sym("a"), Sym("b")))))
''')

EXEMPLES["Star"] = _ex('''
from automata_extensions.regex.regex import Star, Sym, to_string

print(to_string(Star(Sym("a"))))
''')

EXEMPLES["alt"] = _ex('''
from automata_extensions.regex.regex import Sym, alt, to_string

print(to_string(alt(Sym("a"), Sym("b"), Sym("a"))))     # doublons retirés
''')

EXEMPLES["cat"] = _ex('''
from automata_extensions.regex.regex import Eps, Sym, cat, to_string

print(to_string(cat(Sym("a"), Eps(), Sym("b"))))        # le mot vide disparaît
''')

EXEMPLES["star"] = _ex('''
from automata_extensions.regex.regex import Sym, star, to_string

print(to_string(star(star(Sym("a")))))                  # (a*)* = a*
''')

EXEMPLES["simplify"] = _ex('''
from automata_extensions.regex.regex import parse, simplify, to_string

print(to_string(simplify(parse("(a|a)*(b|())"))))
''')

EXEMPLES["is_nullable"] = _ex('''
from automata_extensions.regex.regex import is_nullable, parse

print(is_nullable(parse("a*")), is_nullable(parse("ab")))
''')

EXEMPLES["verifier_lettre"] = _ex('''
from automata_extensions.regex.regex import verifier_lettre

verifier_lettre("a")            # aucune erreur
try:
    verifier_lettre("*")        # caractère réservé
except ValueError as erreur:
    print("ValueError")
''')

EXEMPLES["to_string"] = _ex('''
from automata_extensions.regex.regex import parse, to_string

e = parse("(a|b)*ab")
print(to_string(e))
print(to_string(e, verbeux=True))   # parenthèses systématiques
''')

EXEMPLES["lettres"] = _ex('''
from automata_extensions.regex.regex import lettres, parse

print(sorted(lettres(parse("(a|b)*c"))))
''')

EXEMPLES["parse"] = _ex('''
from automata_extensions.regex.regex import parse, to_string

e = parse("a(b|c)*")
print(e)
print(to_string(e))
''')

EXEMPLES["thompson"] = _ex('''
from automata_extensions.regex.regex import parse, thompson

# Renvoie (états, transitions, état initial, état final) ; "" = epsilon
etats, transitions, initial, final = thompson(parse("(a|b)*ab"))
print(len(etats), initial, final)
print(sorted(transitions[initial]))
''')
