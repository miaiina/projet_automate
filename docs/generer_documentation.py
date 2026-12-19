# -*- coding: utf-8 -*-
"""
Génération de la documentation PDF (`docs/documentation.pdf`).

Le PDF est GÉNÉRÉ À PARTIR DU CODE :

- les signatures et les descriptions viennent des docstrings ;
- la complexité est lue dans la ligne « Complexité : ... » de la docstring ;
- chaque exemple (`docs/exemples.py`) est EXÉCUTÉ à la génération, et le
  cadre « Sortie » contient ce qu'il a réellement affiché.

La documentation ne peut donc pas contredire le code. La liste des entrées
est calculée par introspection : la génération s'arrête avec une erreur
(`KeyError`) si une classe, une méthode ou une fonction publique n'a pas
d'exemple dans `docs/exemples.py`, ou si un exemple n'est plus exécutable.

Usage (depuis la racine du projet, environnement activé) :

    pip install reportlab
    python docs/generer_documentation.py            # écrit docs/documentation.pdf
"""
from __future__ import annotations

import contextlib
import importlib
import inspect
import io
import pkgutil
import re
import sys
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import automata_extensions  # noqa: E402
from exemples import EXEMPLES  # noqa: E402

# Classes d'organisation interne (mixins) et squelettes sans extension :
# elles ne sont pas documentées en tant que classes (leurs méthodes, si).
CLASSES_NON_DOCUMENTEES = {
    "AlgebreMixin", "AnalyseMixin", "ConversionsMixin", "GrammaireMixin",
    "GrapheMixin", "OperationsMixin", "PasAPasMixin", "QuotientMixin",
    "RelationsMixin", "VisualisationMixin",
    "ExtendedDPDA", "ExtendedDTM",
}

# Titre de chaque section, dans l'ordre d'apparition (clé : nom du module).
SECTIONS = [
    ("fa.dfa", "Classes d'automates"),
    ("fa.fa", "Classes d'automates"),
    ("fa.gnfa", "Classes d'automates"),
    ("fa.nfa", "Classes d'automates"),
    ("fa.mixins.analyse", "Analyse et minimisation"),
    ("fa.mixins.conversions", "Conversions"),
    ("fa.mixins.operations", "Opérations sur les langages"),
    ("fa.mixins.relations", "Relations entre langages"),
    ("fa.mixins.graphe", "Graphe sous-jacent"),
    ("fa.mixins.quotients", "Quotients et résiduels"),
    ("fa.mixins.algebre", "Algèbre des langages"),
    ("fa.mixins.pas_a_pas", "Mode pas à pas"),
    ("fa.mixins.grammaire", "Grammaires : depuis un automate"),
    ("grammar.grammar", "Grammaires régulières"),
    ("regex.regex", "Expressions régulières"),
    ("fa.mixins.visualisation", "Visualisation"),
]


# ---------------------------------------------------------------------
# Introspection : liste des entrées publiques
# ---------------------------------------------------------------------

class Entree:
    """Une entrée de la documentation (classe, méthode ou fonction)."""

    def __init__(self, nom, module, genre, objet):
        self.nom = nom            # "AnalyseMixin.trim", "to_string", "Rule"
        self.module = module      # "fa.mixins.analyse"
        self.genre = genre        # classe / méthode / méthode de classe / ...
        self.objet = objet

    @property
    def nom_court(self):
        return self.nom.split(".")[-1]

    @property
    def doc(self):
        return inspect.getdoc(self.objet) or ""

    @property
    def titre(self):
        """Titre affiché : les méthodes des mixins s'appellent directement
        sur l'automate, on n'affiche donc pas le nom du mixin."""
        classe = self.nom.split(".")[0]
        if "." in self.nom and classe.endswith("Mixin"):
            return self.nom_court
        return self.nom

    @property
    def origine(self):
        classe = self.nom.split(".")[0]
        if "." in self.nom and classe.endswith("Mixin"):
            return f"{self.genre} (mixin {classe}) — automata_extensions.{self.module}"
        return f"{self.genre} — automata_extensions.{self.module}"

    @property
    def signature(self):
        if self.genre == "propriété":
            return self.nom_court
        try:
            parametres = list(inspect.signature(self.objet).parameters.values())
        except (TypeError, ValueError):
            return f"{self.nom_court}(...)"
        if self.genre != "classe" and not self.genre == "fonction":
            parametres = [p for p in parametres if p.name not in ("self", "cls")]
        morceaux, apres_etoile = [], False
        for p in parametres:
            if p.kind is p.VAR_POSITIONAL:
                morceaux.append("*" + p.name)
                apres_etoile = True
                continue
            if p.kind is p.VAR_KEYWORD:
                morceaux.append("**" + p.name)
                continue
            if p.kind is p.KEYWORD_ONLY and not apres_etoile:
                morceaux.append("*")
                apres_etoile = True
            texte = p.name
            if p.default is not p.empty:
                texte += f"={p.default!r}"
            morceaux.append(texte)
        return f"{self.nom_court}({', '.join(morceaux)})"


def _est_fonction(objet):
    # `simplify` est enveloppée par functools.lru_cache : on regarde dessous.
    return inspect.isfunction(inspect.unwrap(objet)) if callable(objet) else False


def entrees_publiques():
    """Toutes les classes, méthodes et fonctions publiques, dans l'ordre de
    SECTIONS puis dans l'ordre de définition."""
    ordre_modules = {m: i for i, (m, _) in enumerate(SECTIONS)}
    trouvees = []
    for info in pkgutil.walk_packages(
        automata_extensions.__path__, "automata_extensions."
    ):
        module = importlib.import_module(info.name)
        court = info.name.split(".", 1)[1]
        for nom, objet in vars(module).items():
            if nom.startswith("_"):
                continue
            if getattr(objet, "__module__", None) != module.__name__:
                continue
            if inspect.isclass(objet):
                if nom not in CLASSES_NON_DOCUMENTEES:
                    trouvees.append(Entree(nom, court, "classe", objet))
                for cle, valeur in vars(objet).items():
                    if cle.startswith("_"):
                        continue
                    genre = "méthode"
                    if isinstance(valeur, classmethod):
                        valeur, genre = valeur.__func__, "méthode de classe"
                    elif isinstance(valeur, staticmethod):
                        valeur, genre = valeur.__func__, "méthode statique"
                    elif isinstance(valeur, property):
                        valeur, genre = valeur.fget, "propriété"
                    if inspect.isfunction(valeur):
                        trouvees.append(
                            Entree(f"{nom}.{cle}", court, genre, valeur)
                        )
            elif _est_fonction(objet):
                trouvees.append(Entree(nom, court, "fonction", objet))
    trouvees.sort(key=lambda e: ordre_modules.get(e.module, 99))  # stable
    return trouvees


# ---------------------------------------------------------------------
# Exécution des exemples
# ---------------------------------------------------------------------

def executer(code):
    """Exécute `code` dans un espace de noms neuf ; renvoie la sortie
    standard. Lève l'exception de l'exemple s'il échoue."""
    tampon = io.StringIO()
    espace = {"__name__": "__exemple__"}
    with contextlib.redirect_stdout(tampon):
        exec(compile(code, "<exemple>", "exec"), espace)
    return tampon.getvalue()


# ---------------------------------------------------------------------
# Découpage des docstrings
# ---------------------------------------------------------------------

def decouper_doc(doc):
    """(description, complexité) à partir d'une docstring."""
    m = re.search(r"Complexité\s*:\s*(.*?)(?:\n\s*\n|\Z)", doc, re.S)
    if not m:
        return doc.strip(), ""
    complexite = " ".join(m.group(1).split())
    description = (doc[: m.start()] + doc[m.end():]).strip()
    return description, complexite


def paragraphes(texte):
    """Liste de (genre, texte) : 'texte' (à reflow), 'puces' (liste de
    textes) ou 'code' (texte à garder tel quel : indenté, ou fait de
    lignes de tableau / de flèches comme les exemples de sortie)."""
    resultat = []
    for bloc in re.split(r"\n\s*\n", texte.strip()):
        lignes = bloc.split("\n")
        if all(l.startswith("    ") or not l.strip() for l in lignes):
            resultat.append(("code", "\n".join(l[4:] for l in lignes)))
        elif all(l.lstrip().startswith("- ") or l.startswith("  ") for l in lignes) \
                and lignes[0].lstrip().startswith("- "):
            puces = []
            for l in lignes:
                if l.lstrip().startswith("- "):
                    puces.append(l.lstrip()[2:].strip())
                else:
                    puces[-1] += " " + l.strip()
            resultat.append(("puces", puces))
        elif len(lignes) > 2 and sum(
            (" -> " in l) or l.lstrip().startswith(("P0", "P1", "|")) for l in lignes
        ) >= 2:
            resultat.append(("code", "\n".join(lignes)))
        else:
            resultat.append(("texte", " ".join(l.strip() for l in lignes)))
    return [(g, t) for g, t in resultat if t]


# ---------------------------------------------------------------------
# Construction du PDF (reportlab)
# ---------------------------------------------------------------------

def _trouver_police(noms):
    candidats = []
    try:
        import matplotlib
        candidats.append(Path(matplotlib.get_data_path()) / "fonts" / "ttf")
    except Exception:
        pass
    candidats += [
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/usr/share/fonts/dejavu"),
        Path("/Library/Fonts"),
        Path("C:/Windows/Fonts"),
    ]
    for dossier in candidats:
        for nom in noms:
            if (dossier / nom).exists():
                return str(dossier / nom)
    raise FileNotFoundError(
        "Police DejaVu introuvable (installez matplotlib ou fonts-dejavu)."
    )


def construire_pdf(chemin_pdf):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (
        BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate,
        Paragraph, Preformatted, Spacer, Table, TableStyle,
    )
    from reportlab.platypus.tableofcontents import TableOfContents

    pdfmetrics.registerFont(TTFont("Texte", _trouver_police(["DejaVuSans.ttf"])))
    pdfmetrics.registerFont(
        TTFont("Texte-Gras", _trouver_police(["DejaVuSans-Bold.ttf"]))
    )
    pdfmetrics.registerFont(
        TTFont("Texte-Ital", _trouver_police(["DejaVuSans-Oblique.ttf"]))
    )
    pdfmetrics.registerFont(
        TTFont("Code", _trouver_police(["DejaVuSansMono.ttf"]))
    )
    pdfmetrics.registerFont(
        TTFont("Code-Gras", _trouver_police(["DejaVuSansMono-Bold.ttf"]))
    )
    pdfmetrics.registerFontFamily(
        "Texte", normal="Texte", bold="Texte-Gras", italic="Texte-Ital",
        boldItalic="Texte-Gras",
    )
    pdfmetrics.registerFontFamily(
        "Code", normal="Code", bold="Code-Gras", italic="Code", boldItalic="Code-Gras",
    )

    bleu = colors.HexColor("#1f3a5f")
    gris = colors.HexColor("#555555")
    fond_code = colors.HexColor("#f3f5f8")
    fond_sortie = colors.HexColor("#fff8e6")

    s_corps = ParagraphStyle("corps", fontName="Texte", fontSize=9.5, leading=13.5,
                             alignment=TA_LEFT, spaceAfter=5)
    s_titre_section = ParagraphStyle("section", fontName="Texte-Gras", fontSize=19,
                                     leading=24, textColor=bleu, spaceAfter=10)
    s_entree = ParagraphStyle("entree", fontName="Code-Gras", fontSize=12.5, leading=16,
                              textColor=bleu, spaceBefore=4, spaceAfter=2)
    s_meta = ParagraphStyle("meta", fontName="Texte-Ital", fontSize=8, leading=11,
                            textColor=gris, spaceAfter=4)
    s_sig = ParagraphStyle("sig", fontName="Code", fontSize=8.8, leading=12,
                           backColor=fond_code, borderPadding=(4, 5, 4, 5),
                           spaceAfter=8, splitLongWords=True)
    s_puce = ParagraphStyle("puce", parent=s_corps, leftIndent=14, spaceAfter=2)
    s_label = ParagraphStyle("label", fontName="Texte-Gras", fontSize=8.5, leading=11,
                             textColor=bleu, spaceBefore=3, spaceAfter=2)
    s_code = ParagraphStyle("codeblk", fontName="Code", fontSize=8, leading=10.4,
                            backColor=fond_code, borderPadding=(5, 6, 5, 6),
                            spaceAfter=6, leftIndent=2)
    s_sortie = ParagraphStyle("sortie", fontName="Code", fontSize=8, leading=10.4,
                              backColor=fond_sortie, borderPadding=(5, 6, 5, 6),
                              spaceAfter=10, leftIndent=2)
    s_titre = ParagraphStyle("titre", fontName="Texte-Gras", fontSize=30, leading=36,
                             textColor=bleu, spaceAfter=10)
    s_sous = ParagraphStyle("sous", fontName="Texte", fontSize=13, leading=18,
                            textColor=gris, spaceAfter=6)

    def esc(t):
        t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return re.sub(r"`([^`]+)`", r'<font name="Code" size="8.6">\1</font>', t)

    def brut(t):
        return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    class Doc(BaseDocTemplate):
        def __init__(self, nom, **kw):
            super().__init__(nom, **kw)
            cadre = Frame(self.leftMargin, self.bottomMargin, self.width, self.height,
                          id="c")
            self.addPageTemplates([PageTemplate(id="p", frames=[cadre],
                                                onPage=self.decor)])

        def decor(self, canvas, doc):
            if doc.page == 1:
                return
            canvas.saveState()
            canvas.setFont("Texte", 8)
            canvas.setFillColor(gris)
            canvas.drawString(2 * cm, 1.2 * cm, "automata-etendu — documentation de référence")
            canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"{doc.page}")
            canvas.restoreState()

        def afterFlowable(self, f):
            niveau = getattr(f, "_niveau_toc", None)
            if niveau is not None:
                texte = f._texte_toc
                cle = f"toc{self.page}-{abs(hash(texte)) % 10**8}"
                self.canv.bookmarkPage(cle)
                self.canv.addOutlineEntry(texte, cle, niveau, 0)
                self.notify("TOCEntry", (niveau, texte, self.page, cle))

    def titre_toc(texte, niveau, style):
        p = Paragraph(esc(texte), style)
        p._niveau_toc = niveau
        p._texte_toc = texte
        return p

    entrees = entrees_publiques()
    histoire = []

    # -- Page de titre ------------------------------------------------
    try:
        import automata
        from importlib.metadata import version
        v_lib = version("automata-lib")
    except Exception:
        v_lib = "9.2.0"
    histoire += [
        Spacer(1, 5 * cm),
        Paragraph("automata-etendu", s_titre),
        Paragraph("Documentation de référence", s_sous),
        Spacer(1, 0.6 * cm),
        Paragraph(
            "Extension pédagogique de <b>automata-lib</b> "
            f"{v_lib} (de Caleb Evans, licence MIT), inspirée d'AUDE.",
            s_corps),
        Paragraph(
            f"{len(entrees)} classes, méthodes et fonctions documentées. "
            "Chaque entrée donne la signature, la description, la complexité, "
            "puis un exemple complet à copier-coller-exécuter ; le cadre "
            "« Sortie » est ce que l'exemple affiche réellement.", s_corps),
        Spacer(1, 0.8 * cm),
        Paragraph(
            "Ce document est généré à partir du code : "
            "<font name=\"Code\" size=\"8.6\">python docs/generer_documentation.py</font>.",
            s_meta),
        Paragraph(f"Généré le {date.today().strftime('%d/%m/%Y')}.", s_meta),
        PageBreak(),
    ]

    # -- Conventions ---------------------------------------------------
    histoire += [
        Paragraph("Conventions et prise en main", s_titre_section),
        Paragraph(
            "Les classes <font name=\"Code\" size=\"8.6\">ExtendedDFA</font> et "
            "<font name=\"Code\" size=\"8.6\">ExtendedNFA</font> héritent de "
            "<font name=\"Code\" size=\"8.6\">DFA</font> et <font name=\"Code\" "
            "size=\"8.6\">NFA</font> d'automata-lib : tout ce que fait la "
            "bibliothèque d'origine reste disponible. Les méthodes ajoutées sont "
            "rangées par famille (analyse, conversions, opérations, ...) dans des "
            "classes « mixin » : c'est un détail d'organisation, vous appelez "
            "toujours la méthode directement sur l'automate "
            "(<font name=\"Code\" size=\"8.6\">a.minimize()</font>).", s_corps),
        Paragraph(
            "<b>Les automates sont immuables</b> : aucune méthode ne modifie "
            "l'automate, elle en renvoie un nouveau. <b>Les algorithmes sont "
            "pédagogiques</b> : écrits pour être lus, sans optimisation "
            "prématurée ; la complexité est indiquée dans chaque entrée. "
            "Une epsilon-transition s'écrit avec la clé "
            "<font name=\"Code\" size=\"8.6\">\"\"</font> (chaîne vide), comme "
            "dans automata-lib.", s_corps),
        Paragraph(
            "Notations de complexité : |Q| nombre d'états, |Σ| taille de "
            "l'alphabet, |E| nombre de transitions, |R| nombre de règles d'une "
            "grammaire.", s_corps),
        Paragraph(
            "Chaque exemple est un programme autonome : les imports et les "
            "automates y figurent. Pour l'essayer, copiez-le dans un fichier "
            "<font name=\"Code\" size=\"8.6\">essai.py</font> et lancez "
            "<font name=\"Code\" size=\"8.6\">python essai.py</font>, ou "
            "collez-le dans une cellule de notebook.", s_corps),
        PageBreak(),
        Paragraph("Table des matières", s_titre_section),
    ]
    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle("t0", fontName="Texte-Gras", fontSize=10.5, leading=15,
                       spaceBefore=6, leftIndent=0, textColor=bleu),
        ParagraphStyle("t1", fontName="Code", fontSize=8.2, leading=11.5,
                       leftIndent=14),
    ]
    histoire += [toc, PageBreak()]

    # -- Entrées ---------------------------------------------------------
    s_sec_h = ParagraphStyle("sec_h", parent=s_titre_section)
    titre_precedent = None
    for e in entrees:
        titre_section = dict(SECTIONS)[e.module]
        if titre_section != titre_precedent:
            if titre_precedent is not None:
                histoire.append(PageBreak())
            histoire.append(titre_toc(titre_section, 0, s_sec_h))
            titre_precedent = titre_section

        if e.nom not in EXEMPLES:
            raise KeyError(f"Pas d'exemple pour {e.nom}")
        code = EXEMPLES[e.nom].rstrip("\n")
        sortie = executer(EXEMPLES[e.nom]).rstrip("\n") or "(aucun affichage)"
        description, complexite = decouper_doc(e.doc)

        bloc = [
            titre_toc(e.titre, 1, s_entree),
            Paragraph(esc(e.origine), s_meta),
            Paragraph(brut(e.signature), s_sig),
        ]
        for genre, texte in paragraphes(description):
            if genre == "code":
                bloc.append(Preformatted(texte, s_code))
            elif genre == "puces":
                for puce in texte:
                    bloc.append(Paragraph("•&nbsp;" + esc(puce), s_puce))
            else:
                bloc.append(Paragraph(esc(texte), s_corps))
        if complexite:
            bloc.append(Paragraph(f"<b>Complexité.</b> {esc(complexite)}", s_corps))
        bloc.append(Paragraph("Exemple (à copier-coller-exécuter)", s_label))
        bloc.append(Preformatted(code, s_code))
        bloc.append(Paragraph("Sortie", s_label))
        bloc.append(Preformatted(sortie, s_sortie))
        # Le titre reste avec le début de l'entrée ; le reste peut couper.
        histoire.append(KeepTogether(bloc[:4]))
        histoire.extend(bloc[4:-4])
        histoire.append(KeepTogether(bloc[-4:]))
        histoire.append(Spacer(1, 6))

    doc = Doc(str(chemin_pdf), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
              topMargin=1.7 * cm, bottomMargin=1.9 * cm,
              title="automata-etendu — documentation de référence",
              author="automata-etendu")
    doc.multiBuild(histoire)
    return len(entrees)


def main():
    cible = RACINE / "docs" / "documentation.pdf"
    n = construire_pdf(cible)
    print(f"{cible} écrit : {n} entrées.")


if __name__ == "__main__":
    main()
