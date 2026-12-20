# automata-etendu

> **Pour apprendre à s'en servir : lisez [GUIDE.md](GUIDE.md)** (un exemple par famille de méthodes, avec les vraies sorties).

Extension de [`automata-lib`](https://pypi.org/project/automata-lib/) 9.2.0
(non modifiée) pour se rapprocher des fonctionnalités d'
[AUDE](https://aude.imag.fr/), via héritage et mixins.

Ce projet repose sur **[automata-lib](https://github.com/caleb531/automata)** de **Caleb Evans** (licence MIT, [documentation du projet d'origine](https://caleb531.github.io/automata/)). Son code n'est ni copié ni modifié : il est installé comme dépendance, en version **9.2.0**. Le présent dépôt est lui aussi sous licence MIT (voir [Licence](#licence)).

> **Auteur :** RAZAFIMAHARO Tiavina Herimiaina Gabrielle — projet du cours INF352, L2 Mathématiques-Informatiques(MIN)
> **Vidéo de présentation :** [lien YouTube ou Release GitHub]https://youtu.be/CjqsVGlikHM
> **Documentation complète (PDF) :** [`docs/documentation.pdf`](docs/documentation.pdf)
> **Notebook de démonstration :** [`notebooks/demonstration.ipynb`](notebooks/demonstration.ipynb)

## Installation

**Prérequis**

- Python **3.9 ou plus récent** (testé avec 3.12) ;
- `automata-lib` **9.2.0** ;
- [Graphviz](https://graphviz.org/download/) (binaire `dot`) pour les rendus `svg`, `png`, `pdf` ;
- `pygraphviz` et `coloraide` pour l'affichage automatique d'un automate dans une cellule de notebook.

Récupération du projet, puis installation des dépendances (`requirements.txt`) :

```bash
git clone https://github.com/miaiina/automata-etendu.git
cd automata-etendu
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

Graphviz : `sudo apt install graphviz` (Debian/Ubuntu), `brew install graphviz` (macOS), `conda install graphviz` (conda).

Utilisez l'un des deux scripts fournis (conda ou venv classique), puis
ajoutez pytest dans l'environnement activé :

```bash
conda activate automate-env-clean   # ou l'équivalent venv
pip install -r requirements.txt
```

Vérification :

```bash
python -c "from automata.fa.dfa import DFA; print('ok')"
python -c "import pygraphviz; print('ok')"
dot -V
pytest --version
```

## Installation (pour l'utiliser depuis n'importe quel dossier)

Dans l'environnement activé (`conda activate automate-env-clean`), depuis le
dossier du projet :

```bash
pip install -e . --no-deps
```

`-e` (mode éditable) : vos modifications du code sont prises en compte sans
réinstaller. `--no-deps` : on ne touche pas à `automata-lib`, déjà installée
par le script `setup_*`. Vérification, depuis un autre dossier :

```bash
cd ~ && python -c "import automata_extensions; print(automata_extensions.__file__)"
```

Les notebooks (`TD3.ipynb`, etc.) trouvent alors `automata_extensions`, où
qu'ils soient rangés. Sans installation, il faut lancer Jupyter depuis le
dossier du projet ou définir `PYTHONPATH`.

## Usage

```python
from automata_extensions.fa import ExtendedDFA

a = ExtendedDFA(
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
a.accessible_states()   # une fois le mixin analyse implémenté (phase 2)
```

### Exemples d'usage courant

```python
from automata_extensions.fa.dfa import ExtendedDFA as DFA
from automata_extensions.fa.nfa import ExtendedNFA as NFA

# Nombre de « a » multiple de 3
d = DFA(
    states={"0", "1", "2"},
    input_symbols={"a", "b"},
    transitions={
        "0": {"a": "1", "b": "0"},
        "1": {"a": "2", "b": "1"},
        "2": {"a": "0", "b": "2"},
    },
    initial_state="0",
    final_states={"0"},
)

print(d.accepts("aaa"))                       # True
print(d.to_regex_optimum())                   # (b|ab*ab*a)*
print(d.derivation_tree("aaa").sequence())    # 0 => a1 => aa2 => aaa0 => aaa
```

Équivalence de deux expressions régulières, avec mot témoin :

```python
e1 = NFA.from_regex("(a|b)*abb", input_symbols={"a", "b"})
e2 = NFA.from_regex("(a*b)*abb", input_symbols={"a", "b"})
print(e1.is_equivalent(e2))                  # False
print(e1.equivalence_counterexample(e2))     # aabb
```

## Visualisation (phase 6)

```python
a = ExtendedDFA(...)            # ou ExtendedNFA
a                               # dans un notebook : l'automate est dessiné tout seul
a.dot()                         # source DOT (texte pur)
a.svg(); a.png(); a.pdf()       # rendus Graphviz (binaire `dot` requis)
a.save("a.png")                 # .png .svg .pdf .dot .tex .tikz selon l'extension
a.svg(highlight="aab")          # parcours du mot en rouge (DFA)
a.tikz(); a.latex()             # TikZ / document LaTeX (se compile avec pdflatex)
a.transition_table()            # table de transitions en texte
a.execution_trace("aab")        # [('0','a','1'), ('1','a','2'), ('2','b','2')]

from IPython.display import HTML
HTML(a.animate("aab"))          # animation pas à pas (DFA)
```

Le rendu appelle directement le binaire `dot` (aucun paquet Python en plus,
pas de conflit pygraphviz/manim). `a.show_diagram()` d'automata-lib reste
disponible.

## Compatibilité avec les notebooks du cours

Les notebooks `Cours06`, `TD3`, `TD4` et `TD5` importent
`from automata_extensions.fa.dfa import ExtendedDFA as DFA` (et idem pour
`nfa`) : ces modules existent. Toutes les méthodes d'extension qu'ils
appellent sont implémentées, et leurs sorties enregistrées servent de
tests :

- `pair_table_str(show_round=...)` et `print_pair_table(show_round=...)`
  reproduisent exactement les tables de `Cours06` ;
- `to_regex()` reproduit exactement le texte des TD (toute union entre
  parenthèses, parenthèses doublées sous une étoile) ;
- `to_regex_optimum()` donne une expression de même langage que celle du
  cours, jamais plus longue sur les exemples de TD3 ; elle est écrite à
  l'identique dans la moitié des cas (à longueur égale, on garde la
  première dans l'ordre alphabétique, comme le cours), et parfois plus
  courte. Le résultat ne dépend pas de la graine de hachage de Python :
  deux sessions donnent le même texte.

Pour rejouer un notebook de bout en bout avec votre environnement :

```bash
PYTHONPATH=~/projet_automate/automata-etendu \
  jupyter nbconvert --to notebook --execute ~/projet_automate/ressources/TD3.ipynb \
  --output-dir /tmp/essai_notebooks
```

## Notebook de démonstration

```bash
jupyter lab notebooks/demonstration.ipynb
```

Il parcourt toutes les fonctionnalités, de la visualisation à l'algèbre des langages, et se termine par un cas pratique : décider si deux expressions régulières sont équivalentes. La documentation exhaustive (PDF) est dans [`docs/`](docs/documentation.pdf).

## Structure

```
automata_extensions/
├── fa/
│   ├── fa.py        # ExtendedFA : interface commune (_successors, ...)
│   ├── dfa.py        # ExtendedDFA
│   ├── nfa.py        # ExtendedNFA
│   ├── gnfa.py       # ExtendedGNFA
│   └── mixins/
│       ├── analyse.py         # accessibilité, trim, minimisation...
│       ├── conversions.py     # to_dfa, to_regex, epsilon-transitions, reverse, Brzozowski...
│       ├── operations.py      # produit, intersection, union, différence, complément, concaténation, étoile
│       ├── relations.py       # vide/fini/universel, plus court mot, inclusion, équivalence, isomorphisme
│       ├── graphe.py          # parcours, cycles, composantes fortement connexes, sous-automate
│       ├── quotients.py       # quotients par un mot, résiduels, fusion d'états
│       ├── algebre.py         # monoïde syntaxique, morphismes, projection, préfixes
│       ├── pas_a_pas.py       # déterminisation, partitions de Moore, élimination d'états, étape par étape
│       ├── grammaire.py       # to_grammar, derivation_tree
│       └── visualisation.py   # dot, svg/png/pdf, tikz/latex, table, trace, animation
├── grammar/ # grammar.py : Grammar, Rule, DerivationStep (phase 5)
├── pda/   # ExtendedDPDA : sous-classe d'automata-lib, sans extension (phase 7b)
├── regex/ # regex.py : arbre d'expressions, analyseur, Thompson (phases 3b, 3c)  ; mixins/ vide
└── tm/    # ExtendedDTM : sous-classe d'automata-lib, sans extension (phase 7b)

tests/
├── conftest.py                  # fixtures (automates du poly d'exercices)
├── test_dfa_algorithms.py       # tests de plomberie (phase 1)
├── test_mixins_analyse.py       # phase 2
├── test_mixins_conversions.py   # phases 3a, 3c (reverse, Brzozowski)
├── test_regex.py                # phases 3b, 3c (to_regex, Arden, analyseur, Thompson)
├── test_relations.py            # phase 4 (opérations et relations)
├── test_grammaire.py            # phase 5 (grammaires, dérivations)
├── test_graphe.py               # phase 7a (graphe, cycles, composantes connexes)
├── test_quotients_algebre.py    # phase 7a (quotients, monoïde, morphismes, préfixes)
├── test_pas_a_pas.py            # phase 8 (mode pas à pas)
├── test_guide.py                # exécute les extraits de GUIDE.md
├── test_packaging.py            # garde-fou pour `pip install -e .`
├── test_squelettes.py           # phase 7b : pda/tm importables
└── test_mixins_visualisation.py # phase 6
```

## Tests

```bash
pytest tests/ -v                       # toute la suite
pytest tests/test_mixins_analyse.py -v # un mixin en particulier
```

## État d'avancement

- [x] Phase 1 — squelette, `ExtendedFA`, `ExtendedDFA/NFA/GNFA`, `conftest.py`
- [x] Phase 2 — mixin analyse (accessibilité, trim, distinguabilité, minimisation)
- [x] Phase 3a — conversions : fermeture epsilon, remove_epsilon_transitions, determinize/to_dfa, complete
- [x] Phase 3b — automate -> regex : to_regex, to_regex_arden, to_regex_optimum, to_regex_arden_optimum (arbre d'expressions dans `regex/regex.py`)
- [x] Phase 3c — reverse, brzozowski_minimize, Thompson (`ExtendedNFA.from_regex`, analyseur dans `regex/regex.py`)
- [x] Phase 4 — opérations (product, intersection, union, difference, symmetric_difference, complement, concatenation, kleene_star) et relations (is_empty, is_finite, shortest_word, is_included_in, is_equivalent, is_disjoint_from, is_isomorphic_to, contre-exemples)
- [x] Phase 5 — grammaires régulières : `to_grammar`, `derivation_tree`, `ExtendedNFA.from_grammar` / `from_grammar_string` (paquet `automata_extensions/grammar/`)
- [x] Phase 6 — visualisation : `dot`, `svg`/`png`/`pdf`/`save` (Graphviz), `tikz`/`latex`, `transition_table`, `execution_trace`, `animate`, affichage automatique en notebook
- [x] Phase 7a — rattrapage de la doc : graphe (`is_accessible`, `reachable_states`, `bfs`, `dfs`, `has_cycle`, `strongly_connected_components`, `induced_subautomaton`, `copy`...), quotients (`left_quotient_word`, `right_quotient_word`, `residual_automaton`, `quotient_by`), algèbre (`syntactic_monoid`, `is_morphism_to`, `project`, `is_prefix_closed`, `prefix_closed_sublanguage`), `is_deterministic`, `is_universal`
- [x] Phase 8 — mode pas à pas : `determinization_steps`/`determinization_table`, `moore_partitions`/`moore_partitions_str`, `to_regex_steps`/`to_regex_steps_str` (avec choix de l'ordre d'élimination) ; guide d'utilisation `GUIDE.md` testé
- [x] Phase 7b — `pda/`, `tm/` : sous-classes minces d'automata-lib, **volontairement sans extension** (la documentation les traite comme hors du cadre des automates finis et ne décrit aucune extension pour eux) ; `regex/mixins/` vide (les algorithmes sur les expressions sont dans `regex/regex.py` et `fa/mixins/conversions.py`)

## Licence

Distribué sous licence **MIT** : voir [`LICENSE`](LICENSE). `automata-lib` © 2016-2025 Caleb Evans, également sous licence MIT ([projet d'origine](https://github.com/caleb531/automata)).
