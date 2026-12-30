"""Export Volume I of the physics monograph from Markdown sources to a LaTeX manuscript.

Usage:
    python3 tools/book_latex.py               # write docs/book/latex/volume1.tex and volume1.bib
    python3 tools/book_latex.py --check       # exit 1 if generated TeX or BibTeX differs from disk
    python3 tools/book_latex.py --verify-tex  # validate TeX structure, environments, braces, math, and citations
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "docs" / "book" / "src"
OUT_DIR = ROOT / "docs" / "book" / "latex"
REFS_PATH = ROOT / "docs" / "book" / "references.json"

VOLUME_I_PARTS = [
    (
        "Prologue: Number and Measure",
        [
            "prologue-1-number-and-ratio.md",
            "prologue-2-measure-and-its-error.md",
        ],
    ),
    (
        "Part I: Mathematical Nature",
        [
            "03-the-heavens-before-the-telescope.md",
            "04-keplers-orbits-and-galileos-telescope.md",
            "05-falling.md",
            "interlude-a-numbers-in-a-machine.md",
            "06-space-and-projectiles.md",
            "07-collisions-and-the-quantity-of-motion.md",
            "08-circular-motion-and-the-pendulum.md",
            "09-newtons-laws.md",
            "10-universal-gravitation.md",
        ],
    ),
    (
        "Part II: Mechanics Becomes Analytical",
        [
            "11-the-calculus.md",
            "12-the-equation-of-motion.md",
            "interlude-b-stepping-a-law.md",
            "13-vis-viva-and-work.md",
            "14-rigid-bodies.md",
            "15-contact-impact-and-friction.md",
            "interlude-c-solving-many-contacts-at-once.md",
            "16-fluids.md",
        ],
    ),
]

UNICODE_MATH = {
    "α": r"\alpha",
    "β": r"\beta",
    "γ": r"\gamma",
    "δ": r"\delta",
    "ε": r"\varepsilon",
    "ζ": r"\zeta",
    "η": r"\eta",
    "θ": r"\theta",
    "ϑ": r"\vartheta",
    "ι": r"\iota",
    "κ": r"\kappa",
    "λ": r"\lambda",
    "μ": r"\mu",
    "ν": r"\nu",
    "ξ": r"\xi",
    "π": r"\pi",
    "ρ": r"\rho",
    "σ": r"\sigma",
    "τ": r"\tau",
    "υ": r"\upsilon",
    "φ": r"\varphi",
    "ϕ": r"\phi",
    "χ": r"\chi",
    "ψ": r"\psi",
    "ω": r"\omega",
    "Γ": r"\Gamma",
    "Δ": r"\Delta",
    "Θ": r"\Theta",
    "Λ": r"\Lambda",
    "Ξ": r"\Xi",
    "Π": r"\Pi",
    "Σ": r"\Sigma",
    "Φ": r"\Phi",
    "Ψ": r"\Psi",
    "Ω": r"\Omega",
    "∂": r"\partial",
    "∇": r"\nabla",
    "∞": r"\infty",
    "∫": r"\int",
    "∮": r"\oint",
    "∑": r"\sum",
    "∏": r"\prod",
    "√": r"\sqrt",
    "×": r"\times",
    "·": r"\cdot",
    "±": r"\pm",
    "∓": r"\mp",
    "≤": r"\le",
    "≥": r"\ge",
    "≠": r"\ne",
    "≈": r"\approx",
    "≡": r"\equiv",
    "∝": r"\propto",
    "≪": r"\ll",
    "≫": r"\gg",
    "→": r"\to",
    "←": r"\leftarrow",
    "⇒": r"\Rightarrow",
    "⇔": r"\Leftrightarrow",
    "↦": r"\mapsto",
    "∈": r"\in",
    "∉": r"\notin",
    "⊂": r"\subset",
    "⊆": r"\subseteq",
    "∧": r"\wedge",
    "⊥": r"\perp",
    "∥": r"\parallel",
    "⟨": r"\langle",
    "⟩": r"\rangle",
    "‖": r"\|",
    "−": "-",
    "′": "'",
    "″": "''",
    "°": r"^\circ",
    "½": r"\tfrac{1}{2}",
    "⅓": r"\tfrac{1}{3}",
    "¼": r"\tfrac{1}{4}",
    "¾": r"\tfrac{3}{4}",
    "⅔": r"\tfrac{2}{3}",
    "ℝ": r"\mathbb{R}",
    "ℂ": r"\mathbb{C}",
    "ℤ": r"\mathbb{Z}",
    "ℕ": r"\mathbb{N}",
    "ℚ": r"\mathbb{Q}",
    "𝒫": r"\mathcal{P}",
    "𝒳": r"\mathcal{X}",
    "𝓜": r"\mathcal{M}",
    "𝛚": r"\boldsymbol{\omega}",
    "𝛕": r"\boldsymbol{\tau}",
    "𝛏": r"\boldsymbol{\xi}",
}

SUP_MAP = str.maketrans(
    "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱᵏᵀᵃᵇᶜᵈᵉᶠᵍʰʲˡᵐᵒᵖʳˢᵗᵘᵛʷˣʸᶻ",
    "0123456789+-=()nikTabcdefghjlmoprstuvwxyz",
)
SUB_MAP = str.maketrans(
    "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ",
    "0123456789+-=()aeoxhklmnpstijruv",
)

BOLD_LOWER = {chr(0x1D41A + i): chr(ord("a") + i) for i in range(26)}
BOLD_UPPER = {chr(0x1D400 + i): chr(ord("A") + i) for i in range(26)}

RE_SUP_RUN = re.compile(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱᵏᵀᵃᵇᶜᵈᵉᶠᵍʰʲˡᵐᵒᵖʳˢᵗᵘᵛʷˣʸᶻ]+")
RE_SUB_RUN = re.compile(r"[₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ]+")
RE_LABEL = re.compile(r"\s*\{#(sec|eq):([A-Za-z0-9_-]+)\}\s*$")
RE_CITE = re.compile(r"\[([^\]]*@[A-Za-z0-9_-]+[^\]]*)\]")
RE_REF = re.compile(r"\{\{(ref|num):([^}]+)\}\}")
RE_DEFINE = re.compile(r"\{\{define:([^}|]+)(?:\|([^}]+))?\}\}")
RE_STRIP_DIR = re.compile(r"\{\{(?:index|chronology|experiment|eval):[^}]+\}\}")
RE_SVG = re.compile(r"\{\{svg:([^}]+)\}\}")


def tex_escape(text: str) -> str:
    """Escape LaTeX special characters in ordinary prose."""
    out = text.replace("\\", r"\textbackslash{}")
    for ch, rep in [
        ("$", r"\$"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]:
        out = out.replace(ch, rep)
    return out


def unicode_to_tex_math(expr: str) -> str:
    """Convert Unicode equation notation into standard LaTeX math mode source."""
    s = expr.strip()
    s = RE_SUP_RUN.sub(lambda m: "^{" + m.group(0).translate(SUP_MAP) + "}", s)
    s = RE_SUB_RUN.sub(lambda m: "_{" + m.group(0).translate(SUB_MAP) + "}", s)
    out = []
    for ch in s:
        if ch in BOLD_LOWER:
            out.append(r"\mathbf{" + BOLD_LOWER[ch] + "}")
        elif ch in BOLD_UPPER:
            out.append(r"\mathbf{" + BOLD_UPPER[ch] + "}")
        elif ch in UNICODE_MATH:
            tok = UNICODE_MATH[ch]
            out.append(tok + " " if tok.startswith("\\") else tok)
        elif ch == "\u0304" and out:
            prev = out.pop()
            out.append(r"\bar{" + prev.strip() + "}")
        elif ch == "\u0307" and out:
            prev = out.pop()
            out.append(r"\dot{" + prev.strip() + "}")
        elif ch == "\u0308" and out:
            prev = out.pop()
            out.append(r"\ddot{" + prev.strip() + "}")
        elif ch == "\u0302" and out:
            prev = out.pop()
            out.append(r"\hat{" + prev.strip() + "}")
        else:
            out.append(ch)
    res = "".join(out)
    res = re.sub(r"\\sqrt\s*\(([^()]+)\)", r"\\sqrt{\1}", res)
    res = re.sub(r"\\sqrt\s*([A-Za-z0-9])", r"\\sqrt{\1}", res)
    return res


def format_citations(match: re.Match[str]) -> str:
    """Turn Pandoc-style citation brackets into LaTeX \\cite commands."""
    raw = match.group(1)
    keys = re.findall(r"@([A-Za-z0-9_-]+)", raw)
    if not keys:
        return match.group(0)
    return r"\cite{" + ",".join(keys) + "}"


def normalize_slug(raw: str) -> str:
    """Normalize chapter/prologue/interlude identifiers to canonical Volume I label prefixes."""
    s = raw.strip()
    low = s.lower()
    if low in {"p1", "prologue-1"} or low.startswith("prologue-1-"):
        return "P1"
    if low in {"p2", "prologue-2"} or low.startswith("prologue-2-"):
        return "P2"
    if low in {"ia", "interlude-a"} or low.startswith("interlude-a-"):
        return "IA"
    if low in {"ib", "interlude-b"} or low.startswith("interlude-b-"):
        return "IB"
    if low in {"ic", "interlude-c"} or low.startswith("interlude-c-"):
        return "IC"
    if low in {"id", "interlude-d"} or low.startswith("interlude-d-"):
        return "ID"
    head = s.split("-", 1)[0]
    if head.isdigit():
        return f"{int(head):02d}"
    return head


VOLUME_I_SLUGS = {normalize_slug(Path(f).stem) for _, files in VOLUME_I_PARTS for f in files}


def format_ref(match: re.Match[str], slug: str) -> str:
    """Turn book cross-reference directives into LaTeX references."""
    kind, target = match.group(1), match.group(2).strip()
    if ":" in target:
        prefix, name = target.split(":", 1)
    else:
        prefix, name = "eq", target
    if prefix == "ch":
        target_slug = normalize_slug(name)
        if target_slug in VOLUME_I_SLUGS:
            return f"Chapter~\\ref{{ch:{target_slug}}}"
        return f"Chapter~{tex_escape(name)}"
    if "/" in name:
        ref_ch, ref_id = name.split("/", 1)
        label = f"{prefix}:{normalize_slug(ref_ch)}:{ref_id}"
    else:
        label = f"{prefix}:{slug}:{name}"
    if prefix == "eq":
        return f"(\\ref{{{label}}})" if kind == "num" else f"Equation~(\\ref{{{label}}})"
    if prefix == "fig":
        return f"Figure~\\ref{{{label}}}"
    if prefix == "sec":
        return f"Section~\\ref{{{label}}}"
    if prefix == "ex":
        return f"Example~\\ref{{{label}}}"
    return f"\\ref{{{label}}}"


def render_inline(text: str, slug: str) -> str:
    """Convert inline Markdown and book directives to LaTeX prose."""
    text = RE_STRIP_DIR.sub("", text)
    tokens: list[str] = []

    def stash(val: str) -> str:
        idx = len(tokens)
        tokens.append(val)
        return f"@@TEXSTASH{idx}@@"

    text = RE_CITE.sub(lambda m: stash(format_citations(m)), text)
    text = RE_REF.sub(lambda m: stash(format_ref(m, slug)), text)
    text = RE_DEFINE.sub(
        lambda m: stash(r"\emph{" + tex_escape((m.group(2) or m.group(1)).strip()) + "}"),
        text,
    )
    text = re.sub(
        r"`([^`]+)`",
        lambda m: stash(r"\texttt{" + tex_escape(m.group(1)) + "}"),
        text,
    )
    text = re.sub(
        r"\$([^$]+)\$",
        lambda m: stash("$" + unicode_to_tex_math(m.group(1)) + "$"),
        text,
    )
    text = re.sub(
        r"\*([^*]+)\*",
        lambda m: stash(r"\emph{" + tex_escape(m.group(1)) + "}"),
        text,
    )

    escaped = tex_escape(text)
    escaped = escaped.replace("—", "---").replace("–", "--")
    for ch, rep in [
        ("“", "``"),
        ("”", "''"),
        ("‘", "`"),
        ("’", "'"),
        ("…", r"\ldots{}"),
        ("°", r"$^\circ$"),
        ("½", r"$\tfrac{1}{2}$"),
        ("⅓", r"$\tfrac{1}{3}$"),
        ("¼", r"$\tfrac{1}{4}$"),
        ("×", r"$\times$"),
        ("±", r"$\pm$"),
        ("≤", r"$\le$"),
        ("≥", r"$\ge$"),
        ("≈", r"$\approx$"),
        ("≠", r"$\ne$"),
        ("→", r"$\to$"),
        ("−", r"$-$"),
        ("·", r"$\cdot$"),
    ]:
        escaped = escaped.replace(ch, rep)

    for ch in UNICODE_MATH:
        if ch in escaped and ch not in "−·°½⅓¼×±≤≥≈≠→′″":
            escaped = escaped.replace(ch, "$" + UNICODE_MATH[ch] + "$")
    for ch, letter in BOLD_LOWER.items():
        if ch in escaped:
            escaped = escaped.replace(ch, r"$\mathbf{" + letter + "}$")
    for ch, letter in BOLD_UPPER.items():
        if ch in escaped:
            escaped = escaped.replace(ch, r"$\mathbf{" + letter + "}$")

    escaped = RE_SUP_RUN.sub(
        lambda m: "$^{" + m.group(0).translate(SUP_MAP) + "}$",
        escaped,
    )
    escaped = RE_SUB_RUN.sub(
        lambda m: "$_{" + m.group(0).translate(SUB_MAP) + "}$",
        escaped,
    )

    def restore(match: re.Match[str]) -> str:
        return tokens[int(match.group(1))]

    pat = re.compile(r"@@TEXSTASH(\d+)@@")
    while "@@TEXSTASH" in escaped:
        escaped = pat.sub(restore, escaped)
    return escaped


def is_display_equation(para: str) -> tuple[str, str | None] | None:
    """Detect standalone single-line display equations using the book convention."""
    s = para.strip()
    if "\n" in s or not s:
        return None
    m = RE_LABEL.search(s)
    if m and m.group(1) == "eq":
        return s[: m.start()].strip(), m.group(2)
    if len(s) > 140 or s.endswith(":") or s.startswith(("#", "-", "*", "[", "`", "{{", "|", ">")):
        return None
    if not re.search(r"[=≤≥≈∝<>]", s) or "`" in s or "](" in s:
        return None
    words = [w for w in re.findall(r"\b[a-z]{3,}\b", s) if w not in {"sin", "cos", "tan", "exp", "log", "lim", "det", "curl", "div", "grad", "max", "min", "and", "for"}]
    if len(words) <= 1:
        return s, None
    return None


def convert_chapter(path: Path) -> str:
    """Convert one Markdown chapter file into a LaTeX chapter string."""
    slug = normalize_slug(path.stem)
    lines = path.read_text(encoding="utf-8").splitlines()
    out: list[str] = []
    i = 0
    block_stack: list[str] = []
    in_figure = False
    fig_name = ""
    fig_svg = ""
    fig_caption: list[str] = []

    def flush_paragraph(buf: list[str]) -> None:
        if not buf:
            return
        para = "\n".join(buf).strip()
        buf.clear()
        if not para:
            return
        if para.startswith("|") and "\n|" in para:
            render_table(para, slug, out)
            return
        eq = is_display_equation(para)
        if eq is not None:
            expr, label = eq
            tex_math = unicode_to_tex_math(expr)
            if label:
                out.append(r"\begin{equation}")
                out.append(f"  {tex_math}")
                out.append(f"  \\label{{eq:{slug}:{label}}}")
                out.append(r"\end{equation}")
            else:
                out.append(r"\[")
                out.append(f"  {tex_math}")
                out.append(r"\]")
            out.append("")
            return
        out.append(render_inline(para, slug))
        out.append("")

    para_buf: list[str] = []

    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        i += 1

        if in_figure:
            if stripped == ":::":
                out.append(r"\begin{figure}[htbp]")
                out.append(r"  \centering")
                if fig_svg:
                    out.append(f"  % SVG figure reference: {fig_svg}")
                    out.append(r"  \fbox{\parbox{0.85\textwidth}{\centering\small Figure asset: \texttt{" + tex_escape(fig_svg) + r"}}}")
                cap = render_inline(" ".join(fig_caption), slug)
                out.append(f"  \\caption{{{cap}}}")
                if fig_name:
                    out.append(f"  \\label{{fig:{slug}:{fig_name}}}")
                out.append(r"\end{figure}")
                out.append("")
                in_figure = False
                fig_name = ""
                fig_svg = ""
                fig_caption = []
            else:
                m_svg = RE_SVG.search(stripped)
                if m_svg:
                    fig_svg = m_svg.group(1)
                elif stripped:
                    fig_caption.append(stripped)
            continue

        if stripped.startswith(":::"):
            flush_paragraph(para_buf)
            rest = stripped[3:].strip()
            if not rest:
                if block_stack:
                    env = block_stack.pop()
                    if env:
                        out.append(f"\\end{{{env}}}")
                        out.append("")
                continue
            head = rest.split(None, 1)
            kind = head[0]
            arg = head[1] if len(head) > 1 else ""
            if kind == "figure":
                in_figure = True
                fig_name = arg.split()[0] if arg else ""
                fig_svg = ""
                fig_caption = []
            elif kind == "sim":
                block_stack.append("simnote")
                out.append(r"\begin{simnote}")
            elif kind == "forms":
                block_stack.append("sourcebox")
                out.append(r"\begin{sourcebox}{" + render_inline(arg, slug) + "}")
            elif kind == "modern":
                out.append(r"\par\medskip\noindent\textit{Modern transcription.}\quad ")
            elif kind == "proof":
                block_stack.append("proof")
                title = f"[{render_inline(arg, slug)}]" if arg else ""
                out.append(f"\\begin{{proof}}{title}")
            elif kind == "example":
                block_stack.append("workedexample")
                parts = arg.split(None, 1)
                ex_id = parts[0] if parts else ""
                title = parts[1] if len(parts) > 1 else arg
                out.append(r"\begin{workedexample}[" + render_inline(title, slug) + "]")
                if ex_id:
                    out.append(f"\\label{{ex:{slug}:{ex_id}}}")
            elif kind == "problem":
                block_stack.append("problem")
                out.append(r"\begin{problem}")
            elif kind == "shows":
                out.append(r"\par\smallskip\noindent\textit{Key check.}\quad ")
            else:
                block_stack.append("")
            continue

        if not stripped:
            flush_paragraph(para_buf)
            continue

        if stripped.startswith("#"):
            flush_paragraph(para_buf)
            level = len(stripped) - len(stripped.lstrip("#"))
            title_raw = stripped[level:].strip()
            sec_label = None
            m_sec = RE_LABEL.search(title_raw)
            if m_sec and m_sec.group(1) == "sec":
                sec_label = m_sec.group(2)
                title_raw = title_raw[: m_sec.start()].strip()
            title_tex = render_inline(title_raw, slug)
            if level == 1:
                cmd = "chapter"
                out.append(f"\\{cmd}{{{title_tex}}}")
                out.append(f"\\label{{ch:{slug}}}")
            elif level == 2:
                out.append(f"\\section{{{title_tex}}}")
            else:
                out.append(f"\\subsection{{{title_tex}}}")
            if sec_label:
                out.append(f"\\label{{sec:{slug}:{sec_label}}}")
            out.append("")
            continue

        if re.match(r"^(?:[-*]|\d+\.)\s+", stripped):
            flush_paragraph(para_buf)
            ordered = bool(re.match(r"^\d+\.\s+", stripped))
            env = "enumerate" if ordered else "itemize"
            out.append(f"\\begin{{{env}}}")
            item_text = re.sub(r"^(?:[-*]|\d+\.)\s+", "", stripped)
            out.append(f"  \\item {render_inline(item_text, slug)}")
            while i < len(lines):
                nxt = lines[i].strip()
                if not nxt:
                    break
                if ordered and re.match(r"^\d+\.\s+", nxt):
                    stripped = re.sub(r"^\d+\.\s+", "", nxt)
                    out.append(f"  \\item {render_inline(stripped, slug)}")
                    i += 1
                elif not ordered and re.match(r"^[-*]\s+", nxt):
                    stripped = re.sub(r"^[-*]\s+", "", nxt)
                    out.append(f"  \\item {render_inline(stripped, slug)}")
                    i += 1
                else:
                    break
            out.append(f"\\end{{{env}}}")
            out.append("")
            continue

        para_buf.append(raw)

    flush_paragraph(para_buf)
    while block_stack:
        env = block_stack.pop()
        if env:
            out.append(f"\\end{{{env}}}")
            out.append("")
    return "\n".join(out)


def render_table(block: str, slug: str, out: list[str]) -> None:
    """Convert a GitHub-flavored Markdown pipe table to a LaTeX tabular block."""
    rows = [line.strip().strip("|").split("|") for line in block.splitlines() if line.strip()]
    if len(rows) < 2:
        return
    header = [c.strip() for c in rows[0]]
    body = [[c.strip() for c in r] for r in rows[2:]]
    ncols = len(header)
    col_spec = "l" * ncols
    out.append(r"\begin{center}")
    out.append(f"\\begin{{tabular}}{{{col_spec}}}")
    out.append(r"\toprule")
    out.append(" & ".join(render_inline(c, slug) for c in header) + r" \\")
    out.append(r"\midrule")
    for row in body:
        padded = (row + [""] * ncols)[:ncols]
        out.append(" & ".join(render_inline(c, slug) for c in padded) + r" \\")
    out.append(r"\bottomrule")
    out.append(r"\end{tabular}")
    out.append(r"\end{center}")
    out.append("")


def _format_authors(authors: object) -> str:
    """Format CSL-JSON author lists as BibTeX author strings."""
    if isinstance(authors, str):
        return authors
    if not isinstance(authors, list):
        return "Unknown"
    names: list[str] = []
    for a in authors:
        if isinstance(a, dict):
            if "literal" in a:
                names.append(str(a["literal"]))
            else:
                fam = str(a.get("family", "")).strip()
                giv = str(a.get("given", "")).strip()
                names.append(f"{fam}, {giv}" if fam and giv else fam or giv)
        else:
            names.append(str(a))
    return " and ".join(n for n in names if n) or "Unknown"


def build_bibtex() -> str:
    """Generate a clean BibTeX file from CSL-JSON entries in docs/book/references.json."""
    entries = json.loads(REFS_PATH.read_text(encoding="utf-8"))
    blocks: list[str] = []
    for item in entries:
        key = item.get("id") or item.get("key") or "unknown"
        author = _format_authors(item.get("author"))
        title = item.get("title", "")
        issued = item.get("issued") or {}
        parts = issued.get("date-parts") if isinstance(issued, dict) else None
        year = str(parts[0][0]) if parts and parts[0] else str(item.get("year", ""))
        venue = item.get("container-title") or item.get("publisher") or item.get("venue") or ""
        ctype = item.get("type", "")
        kind = "article" if "article" in ctype else "book"
        lines = [f"@{kind}{{{key},"]
        lines.append(f"  author = {{{author}}},")
        lines.append(f"  title = {{{{{title}}}}},")
        if year:
            lines.append(f"  year = {{{year}}},")
        if venue:
            field = "journal" if kind == "article" else "publisher"
            lines.append(f"  {field} = {{{venue}}},")
        if item.get("DOI"):
            lines.append(f"  doi = {{{item['DOI']}}},")
        lines.append("}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


PREAMBLE = r"""\documentclass[11pt,openany]{book}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb,amsthm}
\usepackage{booktabs}
\usepackage{geometry}
\usepackage{hyperref}
\geometry{margin=1in}

\newtheorem{workedexample}{Example}[chapter]
\newtheorem{problem}{Problem}[chapter]
\newenvironment{simnote}{\par\medskip\noindent\rule{\linewidth}{0.4pt}\par\small\noindent\textit{Computational note.}\quad}{\par\noindent\rule{\linewidth}{0.4pt}\medskip}
\newenvironment{sourcebox}[1]{\par\medskip\begin{quote}\small\noindent\textit{Primary source: #1.}\par\smallskip}{\end{quote}\medskip}

\title{Motion, Measured\\{\large Volume I: Number, Nature, and Analytical Mechanics}}
\author{Physics Engine From Scratch Monograph}
\date{2026}

\begin{document}
\frontmatter
\maketitle
\tableofcontents
\mainmatter
"""


def build_volume1() -> tuple[str, str]:
    """Assemble Volume I LaTeX source and matching BibTeX database."""
    chunks = [PREAMBLE]
    for part_title, files in VOLUME_I_PARTS:
        chunks.append(f"\\part{{{part_title}}}\n")
        for fname in files:
            path = SRC_DIR / fname
            if path.exists():
                chunks.append(convert_chapter(path))
    chunks.append(r"\backmatter")
    chunks.append(r"\bibliographystyle{plain}")
    chunks.append(r"\bibliography{volume1}")
    chunks.append(r"\end{document}")
    chunks.append("")
    return "\n".join(chunks), build_bibtex()


def verify_tex(tex: str, bib: str) -> list[str]:
    """Run structural TeX validation: NUL/stash absence, balanced braces, matching environments, math parity, citations."""
    errors: list[str] = []
    if "\x00" in tex:
        errors.append("NUL byte found in generated TeX")
    if "@@TEXSTASH" in tex:
        errors.append("unexpanded @@TEXSTASH placeholder found in generated TeX")

    env_stack: list[tuple[str, int]] = []
    brace_depth = 0
    in_display = False
    lines = tex.splitlines()
    for lineno, line in enumerate(lines, 1):
        # Strip unescaped TeX comments
        stripped_comment = re.sub(r"(?<!\\)%.*$", "", line)
        for m in re.finditer(r"\\(begin|end)\{([A-Za-z0-9_*]+)\}", stripped_comment):
            kind, env = m.group(1), m.group(2)
            if kind == "begin":
                env_stack.append((env, lineno))
            else:
                if not env_stack:
                    errors.append(f"line {lineno}: unmatched \\end{{{env}}}")
                else:
                    top_env, start_line = env_stack.pop()
                    if top_env != env:
                        errors.append(
                            f"line {lineno}: \\end{{{env}}} closes \\begin{{{top_env}}} opened at line {start_line}"
                        )
        # Check brace balance ignoring escaped braces \{ \}
        j = 0
        dollar_count = 0
        while j < len(stripped_comment):
            ch = stripped_comment[j]
            if ch == "\\" and j + 1 < len(stripped_comment):
                nxt = stripped_comment[j + 1]
                if nxt == "[":
                    if in_display:
                        errors.append(f"line {lineno}: nested display math \\[")
                    in_display = True
                elif nxt == "]":
                    if not in_display:
                        errors.append(f"line {lineno}: unmatched display math \\]")
                    in_display = False
                j += 2
                continue
            if ch == "{":
                brace_depth += 1
            elif ch == "}":
                brace_depth -= 1
                if brace_depth < 0:
                    errors.append(f"line {lineno}: negative brace depth (extra '}}')")
                    brace_depth = 0
            elif ch == "$":
                dollar_count += 1
            j += 1
        if dollar_count % 2 != 0:
            errors.append(f"line {lineno}: odd number of inline math '$' delimiters ({dollar_count})")

    if env_stack:
        for env, start_line in env_stack:
            errors.append(f"unclosed environment \\begin{{{env}}} opened at line {start_line}")
    if brace_depth != 0:
        errors.append(f"unbalanced braces at end of document (depth {brace_depth})")
    if in_display:
        errors.append("unclosed display math \\[ at end of document")

    bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", bib))
    cited_keys: set[str] = set()
    for m in re.finditer(r"\\cite\{([^}]+)\}", tex):
        for k in m.group(1).split(","):
            key = k.strip()
            if key:
                cited_keys.add(key)
    missing_cites = sorted(cited_keys - bib_keys)
    if missing_cites:
        errors.append(f"citations missing from volume1.bib: {', '.join(missing_cites[:10])}")
    labels = set(re.findall(r"\\label\{([^}]+)\}", tex))
    refs = set(re.findall(r"\\(?:eq)?ref\{([^}]+)\}", tex))
    missing_refs = sorted(refs - labels)
    if missing_refs:
        errors.append(f"undefined LaTeX \\ref targets: {', '.join(missing_refs[:10])}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export Volume I book sources to LaTeX.")
    parser.add_argument("--check", action="store_true", help="Exit 1 if outputs are stale.")
    parser.add_argument(
        "--verify-tex",
        action="store_true",
        help="Validate structural TeX integrity (environments, braces, math parity, BibTeX keys).",
    )
    args = parser.parse_args(argv)

    tex, bib = build_volume1()
    tex_path = OUT_DIR / "volume1.tex"
    bib_path = OUT_DIR / "volume1.bib"

    if args.verify_tex:
        faults = verify_tex(tex, bib)
        if faults:
            for msg in faults[:25]:
                print(f"TeX fault: {msg}", file=sys.stderr)
            print(f"{len(faults)} structural TeX fault(s) found.", file=sys.stderr)
            return 1
        print(f"Volume I TeX structure verified: 0 faults ({len(tex) // 1024} KB TeX, {len(bib) // 1024} KB BibTeX).")
        if not args.check:
            return 0

    if args.check:
        if not tex_path.exists() or not bib_path.exists():
            print("LaTeX manuscript missing: run python3 tools/book_latex.py", file=sys.stderr)
            return 1
        if tex_path.read_text(encoding="utf-8") != tex or bib_path.read_text(encoding="utf-8") != bib:
            print("LaTeX manuscript stale: run python3 tools/book_latex.py", file=sys.stderr)
            return 1
        print("Volume I LaTeX manuscript is current.")
        return 0

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tex_path.write_text(tex, encoding="utf-8")
    bib_path.write_text(bib, encoding="utf-8")
    print(f"wrote {tex_path.relative_to(ROOT)} ({len(tex) // 1024} KB) and {bib_path.relative_to(ROOT)} ({len(bib) // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
