"""
Expressions régulières sous forme d'arbre (AST), indépendantes de tout
automate.

Ce module est utilisé par les conversions automate -> regex
(`ConversionsMixin.to_regex`, Arden, variantes `optimum`). Il définit :

- les noeuds : `Empty` (le langage vide), `Eps` (le mot vide), `Sym`
  (une lettre), `Cat` (concaténation), `Alt` (union), `Star` (étoile) ;
- des constructeurs "intelligents" `alt`, `cat`, `star`, qui appliquent
  uniquement les identités triviales (aplatir, retirer le vide et le mot
  vide là où c'est évident) ;
- `simplify`, qui applique en plus quelques règles algébriques ;
- `to_string`, qui écrit l'expression avec la syntaxe d'automata-lib :
  `|` pour l'union, `*` pour l'étoile, `()` pour le mot vide. Le langage
  vide s'écrit `∅` (symbole non reconnu par automata-lib : il ne peut
  apparaître qu'en résultat complet, jamais à l'intérieur d'une
  expression).

Attention : dans automata-lib, `+` est l'opérateur "un ou plus" (postfixe)
et non l'union ; on n'écrit donc jamais `a+b` pour une union.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Tuple

# Caractères qui ne peuvent pas être des lettres d'une expression écrite.
CARACTERES_RESERVES = set("()|*+?.&^~{}\\∅")


# ----------------------------------------------------------------------
# Noeuds
# ----------------------------------------------------------------------

class Regex:
    """Classe de base des noeuds d'expression régulière."""


@dataclass(frozen=True)
class Empty(Regex):
    """Le langage vide."""


@dataclass(frozen=True)
class Eps(Regex):
    """Le langage réduit au mot vide."""


@dataclass(frozen=True)
class Sym(Regex):
    """Une lettre."""
    char: str


@dataclass(frozen=True)
class Cat(Regex):
    """Concaténation (au moins deux facteurs)."""
    parts: Tuple[Regex, ...]


@dataclass(frozen=True)
class Alt(Regex):
    """Union (au moins deux termes)."""
    parts: Tuple[Regex, ...]


@dataclass(frozen=True)
class Star(Regex):
    """Étoile de Kleene."""
    inner: Regex


EMPTY = Empty()
EPS = Eps()


# ----------------------------------------------------------------------
# Constructeurs (identités triviales seulement)
# ----------------------------------------------------------------------

def alt(*termes):
    """Union de plusieurs expressions : aplatit les unions imbriquées,
    retire le langage vide et les doublons. Complexité : O(n²) pour n
    termes (test d'appartenance dans une liste)."""
    parts = []
    for terme in termes:
        for element in (terme.parts if isinstance(terme, Alt) else (terme,)):
            if isinstance(element, Empty):
                continue
            if element not in parts:
                parts.append(element)
    if not parts:
        return EMPTY
    if len(parts) == 1:
        return parts[0]
    return Alt(tuple(parts))


def cat(*facteurs):
    """Concaténation : aplatit les concaténations imbriquées, retire le
    mot vide, et renvoie le langage vide si un facteur est vide.
    Complexité : O(n)."""
    parts = []
    for facteur in facteurs:
        if isinstance(facteur, Empty):
            return EMPTY
        for element in (
            facteur.parts if isinstance(facteur, Cat) else (facteur,)
        ):
            if not isinstance(element, Eps):
                parts.append(element)
    if not parts:
        return EPS
    if len(parts) == 1:
        return parts[0]
    return Cat(tuple(parts))


def star(expression):
    """Étoile : le vide* et le mot vide* valent le mot vide, et (x*)*
    vaut x*. Complexité : O(1)."""
    if isinstance(expression, (Empty, Eps)):
        return EPS
    if isinstance(expression, Star):
        return expression
    return Star(expression)


# ----------------------------------------------------------------------
# Propriétés et simplification
# ----------------------------------------------------------------------

def is_nullable(expression):
    """Vrai si le mot vide appartient au langage de l'expression.
    Complexité : O(taille de l'expression)."""
    if isinstance(expression, (Eps, Star)):
        return True
    if isinstance(expression, (Empty, Sym)):
        return False
    if isinstance(expression, Alt):
        return any(is_nullable(p) for p in expression.parts)
    return all(is_nullable(p) for p in expression.parts)


def _facteurs(terme):
    """Facteurs d'un terme : les parties d'une concaténation, ou le terme
    lui-même."""
    return list(terme.parts) if isinstance(terme, Cat) else [terme]


def _taille(expression):
    """Nombre de caractères de l'écriture compacte de l'expression (la
    même que `to_string` sans l'option `verbeux`), sans vérifier les
    lettres. Sert à comparer deux écritures."""
    if isinstance(expression, Empty):
        return 1
    if isinstance(expression, Eps):
        return 2
    if isinstance(expression, Sym):
        return 1
    if isinstance(expression, Star):
        interieur = expression.inner
        return _taille(interieur) + 1 + (0 if isinstance(interieur, Sym) else 2)
    total = sum(
        _taille(p) + (2 if isinstance(p, Alt) else 0)
        for p in expression.parts
    )
    if isinstance(expression, Alt):
        total += len(expression.parts) - 1
    return total


def _fusionner_etoiles(termes):
    """Dans une union, remplace  p·x·x*·q  et  p·q  par  p·x*·q  (et de
    même avec  x*·x). C'est l'identité  p·q | p·x·x*·q = p·(() | x·x*)·q
    = p·x*·q. Avec p et q vides, elle donne  () | x·x*  =  x*."""
    continuer = True
    while continuer:
        continuer = False
        for terme in termes:
            facteurs = _facteurs(terme)
            for k in range(len(facteurs) - 1):
                a, b = facteurs[k], facteurs[k + 1]
                if isinstance(b, Star) and b.inner == a:
                    etoile = b
                elif isinstance(a, Star) and a.inner == b:
                    etoile = a
                else:
                    continue
                reste = cat(*(facteurs[:k] + facteurs[k + 2:]))
                if reste == terme or reste not in termes:
                    continue
                fusion = cat(*(facteurs[:k] + [etoile] + facteurs[k + 2:]))
                termes = [
                    fusion if t == terme else t
                    for t in termes if t != reste
                ]
                continuer = True
                break
            if continuer:
                break
    return termes


def _prefixe_commun(listes):
    """Plus long préfixe commun à des listes de facteurs."""
    commun = []
    for facteurs in zip(*listes):
        if all(f == facteurs[0] for f in facteurs):
            commun.append(facteurs[0])
        else:
            break
    return commun


def _factoriser(termes):
    """Factorise le plus long préfixe commun (puis le plus long suffixe
    commun) de plusieurs termes d'une union, mais seulement si l'écriture
    obtenue est strictement plus courte :  b·b* | b·b*·a | b·b*·c  devient
    b·b*·(() | a | c). Les identités utilisées sont  p·r | p·s = p·(r | s)
    et  r·q | s·q = (r | s)·q."""
    for suffixe in (False, True):
        def cle(t):
            facteurs = _facteurs(t)
            return facteurs[-1] if suffixe else facteurs[0]

        groupes = {}
        for terme in termes:
            groupes.setdefault(cle(terme), []).append(terme)

        remplacements = {}
        for groupe in groupes.values():
            if len(groupe) < 2:
                continue
            listes = [_facteurs(t)[::-1] if suffixe else _facteurs(t)
                      for t in groupe]
            commun = _prefixe_commun(listes)
            restes = [cat(*(l[len(commun):][::-1] if suffixe
                            else l[len(commun):])) for l in listes]
            union = simplify(alt(*restes))
            sortie = (commun[::-1] if suffixe else commun)
            fusion = (cat(union, *sortie) if suffixe
                      else cat(*sortie, union))
            if _taille(fusion) < _taille(alt(*groupe)):
                remplacements[id(groupe[0])] = (groupe, fusion)

        if remplacements:
            nouveaux, retires = [], set()
            for terme in termes:
                if id(terme) in retires:
                    continue
                if id(terme) in remplacements:
                    groupe, fusion = remplacements[id(terme)]
                    retires.update(id(g) for g in groupe)
                    nouveaux.append(fusion)
                else:
                    nouveaux.append(terme)
            termes = nouveaux
    return termes


def _simplifier_union(termes):
    """Simplifie les termes d'une union jusqu'à ce que plus rien ne
    change (au plus 20 passes)."""
    for _ in range(20):
        avant = termes
        termes = [t for t in dict.fromkeys(termes) if not isinstance(t, Empty)]
        interieurs_des_etoiles = {
            t.inner for t in termes if isinstance(t, Star)
        }
        termes = [t for t in termes if t not in interieurs_des_etoiles]
        if any(isinstance(t, Eps) for t in termes) and any(
            is_nullable(t) for t in termes if not isinstance(t, Eps)
        ):
            termes = [t for t in termes if not isinstance(t, Eps)]
        termes = _fusionner_etoiles(termes)
        termes = _factoriser(termes)
        if termes == avant:
            break
    return termes


def _simplifier(expression):
    """Simplifie une expression en conservant son langage.

    Règles appliquées, de bas en haut, en plus de celles des
    constructeurs `alt`, `cat` et `star` :
    - x | x*      ->  x*          (x est inclus dans x*)
    - x | ()      ->  x           si x contient déjà le mot vide
    - (x | ())*   ->  x*
    - x* x*       ->  x*          (deux étoiles identiques consécutives)
    - () | x x*   ->  x*          (et x* x ; plus généralement
                                   p q | p x x* q  ->  p x* q)
    - factorisation du plus long préfixe ou suffixe commun d'une union,
      seulement si l'écriture devient plus courte :
      b b* | b b* a | b b* c  ->  b b* (() | a | c)

    Ce n'est pas une forme normale : deux expressions de même langage
    peuvent rester différentes après `simplify`. Complexité : O(n²) dans
    le pire cas pour une expression de taille n.
    """
    if isinstance(expression, (Empty, Eps, Sym)):
        return expression

    if isinstance(expression, Star):
        interieur = simplify(expression.inner)
        if isinstance(interieur, Alt):
            sans_eps = [p for p in interieur.parts if not isinstance(p, Eps)]
            if len(sans_eps) != len(interieur.parts):
                interieur = alt(*sans_eps)
        return star(interieur)

    if isinstance(expression, Cat):
        facteurs = [simplify(p) for p in expression.parts]
        resultat = []
        for facteur in facteurs:
            if (
                resultat
                and isinstance(facteur, Star)
                and resultat[-1] == facteur
            ):
                continue
            resultat.append(facteur)
        return cat(*resultat)

    termes = []
    for partie in expression.parts:
        simplifie = simplify(partie)
        termes.extend(
            simplifie.parts if isinstance(simplifie, Alt) else (simplifie,)
        )
    return alt(*_simplifier_union(termes))


@lru_cache(maxsize=200_000)
def simplify(expression):
    """Simplifie une expression en conservant son langage (voir les règles
    ci-dessous). Le résultat est mémorisé : les expressions sont des
    objets immuables, et les algorithmes `optimum` simplifient des milliers
    de fois les mêmes sous-expressions d'un ordre d'élimination à l'autre."""
    return _simplifier(expression)


# ----------------------------------------------------------------------
# Affichage
# ----------------------------------------------------------------------

def verifier_lettre(lettre):
    """Lève `ValueError` si `lettre` ne peut pas être écrite dans une
    expression régulière (pas un caractère unique, ou caractère
    réservé comme `*`, `+`, `|`, `(`...)."""
    if len(lettre) != 1 or lettre in CARACTERES_RESERVES:
        raise ValueError(
            f"Le symbole {lettre!r} ne peut pas apparaître dans une "
            "expression régulière : il faut un caractère unique qui n'est "
            f"pas l'un de {''.join(sorted(CARACTERES_RESERVES))}."
        )


def _avec_parentheses(expression, verbeux):
    return "(" + to_string(expression, verbeux) + ")"


def to_string(expression, verbeux=False):
    """Écrit l'expression avec la syntaxe d'automata-lib (`|`, `*`, `()`
    pour le mot vide). Le langage vide s'écrit `∅`. Complexité :
    O(taille).

    Deux styles de parenthèses :

    - `verbeux=False` (défaut, style compact) : seulement les parenthèses
      nécessaires. Exemple : `(b|ab*ab*a)*ab*`.
    - `verbeux=True` (style du cours) : toute union est entre
      parenthèses, même au sommet, et une étoile met des parenthèses
      autour de tout ce qui n'est pas une lettre, ce qui double celles
      d'une union. Exemple : `(b*|b*ab*a((b|ab*ab*a))*ab*)`.
    """
    if isinstance(expression, Empty):
        return "∅"
    if isinstance(expression, Eps):
        return "()"
    if isinstance(expression, Sym):
        verifier_lettre(expression.char)
        return expression.char
    if isinstance(expression, Alt):
        corps = "|".join(
            _avec_parentheses(p, verbeux) if isinstance(p, Alt)
            else to_string(p, verbeux)
            for p in expression.parts
        )
        return "(" + corps + ")" if verbeux else corps
    if isinstance(expression, Cat):
        return "".join(
            _avec_parentheses(p, verbeux)
            if isinstance(p, Alt) and not verbeux
            else to_string(p, verbeux)
            for p in expression.parts
        )
    interieur = expression.inner
    texte = (
        to_string(interieur, verbeux)
        if isinstance(interieur, Sym)
        else _avec_parentheses(interieur, verbeux)
    )
    return texte + "*"


# ----------------------------------------------------------------------
# Analyse (texte -> arbre)
# ----------------------------------------------------------------------

_OPERATEURS_NON_PRIS_EN_CHARGE = set("&^~{}\\")


def lettres(expression):
    """Ensemble des lettres qui apparaissent dans l'expression.
    Complexité : O(taille de l'expression)."""
    if isinstance(expression, Sym):
        return {expression.char}
    if isinstance(expression, (Alt, Cat)):
        resultat = set()
        for partie in expression.parts:
            resultat |= lettres(partie)
        return resultat
    if isinstance(expression, Star):
        return lettres(expression.inner)
    return set()


class _Analyseur:
    """Analyseur par descente récursive. Grammaire :

        alternative   :=  concatenation ( '|' concatenation )*
        concatenation :=  repetition*          (vide : le mot vide)
        repetition    :=  atome ( '*' | '+' | '?' )*
        atome         :=  lettre | '.' | '∅' | '(' alternative ')'

    `()` est le mot vide. `.` désigne n'importe quelle lettre de
    l'alphabet (qui doit alors être donné). Les opérateurs `&`, `^`, `~`,
    `{}` d'automata-lib ne sont pas pris en charge.
    """

    def __init__(self, texte, alphabet):
        self.texte = texte
        self.i = 0
        self.alphabet = None if alphabet is None else sorted(alphabet)

    def _erreur(self, message):
        raise ValueError(
            f"{message} (position {self.i} dans {self.texte!r})"
        )

    def _courant(self):
        return self.texte[self.i] if self.i < len(self.texte) else None

    def analyser(self):
        expression = self._alternative()
        if self._courant() is not None:
            self._erreur("parenthèse fermante sans parenthèse ouvrante")
        return expression

    def _alternative(self):
        termes = [self._concatenation()]
        while self._courant() == "|":
            self.i += 1
            termes.append(self._concatenation())
        return alt(*termes)

    def _concatenation(self):
        facteurs = []
        while self._courant() not in (None, "|", ")"):
            facteurs.append(self._repetition())
        return cat(*facteurs)

    def _repetition(self):
        expression = self._atome()
        while self._courant() in ("*", "+", "?"):
            operateur = self._courant()
            self.i += 1
            if operateur == "*":
                expression = star(expression)
            elif operateur == "+":
                expression = cat(expression, star(expression))
            else:
                expression = alt(expression, EPS)
        return expression

    def _atome(self):
        c = self._courant()
        if c == "(":
            self.i += 1
            expression = self._alternative()
            if self._courant() != ")":
                self._erreur("parenthèse ouvrante jamais fermée")
            self.i += 1
            return expression
        if c in ("*", "+", "?"):
            self._erreur(f"l'opérateur {c!r} n'a rien à répéter")
        if c in _OPERATEURS_NON_PRIS_EN_CHARGE:
            self._erreur(f"l'opérateur {c!r} n'est pas pris en charge")
        if c == "∅":
            self.i += 1
            return EMPTY
        if c == ".":
            if self.alphabet is None:
                self._erreur(
                    "le joker '.' demande de préciser l'alphabet "
                    "(input_symbols)"
                )
            self.i += 1
            return alt(*[Sym(lettre) for lettre in self.alphabet])
        if self.alphabet is not None and c not in self.alphabet:
            self._erreur(f"la lettre {c!r} n'est pas dans l'alphabet")
        self.i += 1
        return Sym(c)


def parse(texte, alphabet=None):
    """Analyse une expression régulière écrite avec la syntaxe
    d'automata-lib (sous-ensemble : lettres, `|`, `*`, `+`, `?`, `()`,
    `.`) et renvoie son arbre. `∅` désigne le langage vide (extension :
    c'est ce que produit `to_string`).

    Si `alphabet` est donné, les lettres doivent lui appartenir et `.`
    désigne n'importe laquelle d'entre elles. Lève `ValueError` en cas
    d'erreur de syntaxe. Complexité : O(n) pour un texte de n caractères
    (hors expansion de `.`).
    """
    return _Analyseur(texte, alphabet).analyser()


# ----------------------------------------------------------------------
# Construction de Thompson (arbre -> automate avec epsilon-transitions)
# ----------------------------------------------------------------------

class _ConstructeurThompson:
    def __init__(self):
        self.transitions = {}
        self._compteur = 0

    def _nouvel_etat(self):
        nom = f"q{self._compteur}"
        self._compteur += 1
        self.transitions[nom] = {}
        return nom

    def _relier(self, source, symbole, cible):
        self.transitions[source].setdefault(symbole, set()).add(cible)

    def construire(self, expression):
        """Renvoie (début, fin) du fragment associé à `expression`."""
        if isinstance(expression, Empty):
            return self._nouvel_etat(), self._nouvel_etat()
        if isinstance(expression, (Eps, Sym)):
            debut, fin = self._nouvel_etat(), self._nouvel_etat()
            symbole = "" if isinstance(expression, Eps) else expression.char
            self._relier(debut, symbole, fin)
            return debut, fin
        if isinstance(expression, Cat):
            fragments = [self.construire(p) for p in expression.parts]
            for (_, fin), (debut_suivant, _) in zip(fragments, fragments[1:]):
                self._relier(fin, "", debut_suivant)
            return fragments[0][0], fragments[-1][1]
        if isinstance(expression, Alt):
            debut, fin = self._nouvel_etat(), self._nouvel_etat()
            for partie in expression.parts:
                debut_p, fin_p = self.construire(partie)
                self._relier(debut, "", debut_p)
                self._relier(fin_p, "", fin)
            return debut, fin
        debut, fin = self._nouvel_etat(), self._nouvel_etat()
        debut_i, fin_i = self.construire(expression.inner)
        self._relier(debut, "", debut_i)
        self._relier(debut, "", fin)
        self._relier(fin_i, "", debut_i)
        self._relier(fin_i, "", fin)
        return debut, fin


def thompson(expression):
    """Construction de Thompson : renvoie (états, transitions, état
    initial, état final) d'un automate avec epsilon-transitions (clé
    `""`) qui reconnaît le langage de l'expression.

    Chaque noeud de l'arbre produit des états neufs (`q0`, `q1`, ...) :
    - lettre a, mot vide : deux états reliés par a (ou epsilon) ;
    - langage vide : deux états sans transition ;
    - concaténation : le final de chaque fragment est relié par epsilon
      au début du suivant ;
    - union : un nouveau début et une nouvelle fin, reliés par epsilon
      aux fragments ;
    - étoile : un nouveau début et une nouvelle fin, avec epsilon pour
      entrer, sortir, et reboucler.

    Complexité : O(n) états et transitions pour une expression de
    taille n.
    """
    constructeur = _ConstructeurThompson()
    debut, fin = constructeur.construire(expression)
    return set(constructeur.transitions), constructeur.transitions, debut, fin
