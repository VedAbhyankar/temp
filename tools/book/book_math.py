"""The book's mathematics: an equation written in Unicode, as the tier notes write it,
laid out as MathML, which browsers render natively.

    x(t) = x₀ + v₀t + ½at²       →  <math display="block">…</math>

What it reads:

- letters are variables, set in italic; sin, cos, lim and the other names in FUNCTIONS
  are upright; a word of three letters or more, or one of WORDS between spaces, is
  text ("for", "on");
- a number, or a power of ten, followed by a space and a unit (m, cm, s, m/s², kg, km/h, MeV) sets the
  unit upright, prefix and symbol alike, and so does a bracket of numbers, (3, 4) m/s;
- subscripts and superscripts in Unicode (x₀, t², 2⁻¹⁰²²), or written x_n, x_{n+1},
  2^−50, 2^{k+1}; a prime, x′ or x', is a superscript, and so is the star of t* or R*;
- a fraction written tight, dx/dt or (u + v)/(1 + uv/c²), takes the run of symbols
  touching the stroke on each side; written loose, v² sin 2θ / g, it takes everything
  back to the last +, − or = and on to the next; parentheses around a whole numerator
  or denominator are dropped, as a fraction bar shows the grouping;
- √ takes the symbol or the bracket after it; ½, ⅓, ¼ are small fractions;
- a letter with a combining macron, q̄, is set with the bar over it;
- |x| is a pair of bars, set a little apart from an italic capital that leans over them;
  a − or + that opens a term (−x, (−1), = −g) is a sign, set close to its term;
- two spaces in a row set two equations apart.

Nothing here computes: the equation is shown as written.
"""

import html
import re

FUNCTIONS = {
    "sin", "cos", "tan", "cot", "sec", "csc", "exp", "ln", "log", "lim", "max", "min",
    "sup", "inf", "tr", "diag", "atanh", "arcosh",
    "sgn", "sign", "curl", "div", "grad", "arg", "det", "erf", "arcsin", "arccos",
    "arctan", "sinh", "cosh", "tanh", "fl", "ulp", "Re", "Fr",
}  # fmt: skip
WORDS = {"if", "or", "in", "to", "as", "at", "on", "by", "of", "is", "so", "an", "and"}
_POWER = r"(?:⁻?[¹²³⁴⁵⁶⁷⁸⁹])?"
# SI units with their prefixes (km, mm, μs, MeV), and the few others the notes use (ft, km/h, yr); a bare g or h is
# left out of the first place, as 2 g h is a product of variables, and allowed after a stroke (km/h, m/yr)
_SI = r"(?:[kMGTmμnpf]?(?:m|s|N|J|W|Hz|Pa|eV|V|A|K|C|T|rad|L|mol|Ω)|cm|kg|ft|au|ly|pc|°C|°)"
_AFTER = r"(?:" + _SI[3:-1] + r"|g|h|min|d|yr)"
UNITS = re.compile(_SI + _POWER + r"(?:[ /·]" + _AFTER + _POWER + r")*")
SUBSCRIPTS = dict(zip("₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ", "0123456789+−=()aeoxhklmnpstijruv"))
SUPERSCRIPTS = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱᵏᵀᵃᵇᶜᵈᵉᶠᵍʰʲˡᵐᵒᵖʳˢᵗᵘᵛʷˣʸᶻ",
                        "0123456789+−=()nikTabcdefghjlmoprstuvwxyz"))  # fmt: skip
VULGAR = {"½": ("1", "2"), "⅓": ("1", "3"), "¼": ("1", "4"), "¾": ("3", "4"), "⅔": ("2", "3")}
RELATIONS = set("=≤≥<>≈≠∝≡→←⇒⇔∈∉⊂≪≫~↦")
ADDITIVE = set("+−±∓")
OPEN, CLOSE = "([{⟨", ")]}⟩"
LARGE = set("ΣΠ∫∮∬∑∏")
BAR = "\u0304"  # the combining macron of a mean, q̄
GREEK = "αβγδεζηθικλμνξοπρστυφχψωϕϑΓΔΘΛΞΠΣΦΨΩ"


class Node:
    """One piece of an equation. kind is "mi", "mn", "mo", "mtext", "space", "row",
    "group" (a bracket and what it holds), "frac", "sqrt", "sub", "sup", "subsup", "unit",
    "prime", or
    "script" (a script not yet set on its base, text "sub" or "sup")."""

    __slots__ = ("kind", "text", "children", "spaced", "upright", "fence")

    def __init__(self, kind, text="", children=None, spaced=False):
        self.kind, self.text, self.children = kind, text, children or []
        self.spaced = spaced  # a space stood before it in the source
        self.upright = False
        self.fence = None  # a group's brackets, ("(", ")")

    def is_operator(self):
        return self.kind == "mo" and self.text not in ("!", "…")

    def __repr__(self):
        return f"Node({self.kind!r}, {self.text!r}, {self.children!r})"


# --- reading the text ---------------------------------------------------------------------


def _tokens(text):
    """The equation as a flat list of Nodes, scripts and brackets still loose."""
    out, i, spaced = [], 0, False
    while i < len(text):
        if text[i] == " ":
            j = i
            while j < len(text) and text[j] == " ":
                j += 1
            if j - i >= 2 and out:
                out.append(Node("space"))
                spaced = False
            else:
                spaced = True
            i = j
            continue
        unit = _unit_at(text, i, out) if spaced else None
        if unit:
            out.append(Node("unit", unit, spaced=True))
            i, spaced = i + len(unit), False
            continue
        made, i = _token_at(text, i)
        made = made if isinstance(made, list) else [made]
        made[0].spaced, spaced = spaced, False
        out.extend(made)
    return out


def _unit_at(text, i, out):
    """The unit written at text[i], one space after a number ("9.8 m/s²"), or None."""
    powered = len(out) >= 2 and out[-1].kind == "script" and out[-1].text == "sup" and out[-2].kind == "mn"
    closed = bool(out) and out[-1].text in (")", "]") and _numbers_in_bracket(out)  # (12.99, 7.5) m/s, √(3² + 4²) m
    if not out or (out[-1].kind != "mn" and not powered and not closed) or text[i - 2 : i - 1] == " ":  # 9.8 m, 10⁻¹¹ m³
        return None
    match = UNITS.match(text, i)
    if not match:
        return None
    after = text[match.end() : match.end() + 1]
    return match.group(0) if after in ("", " ", ",", ".", ";", ":", ")", "]", "×", "·") else None


def _numbers_in_bracket(out):
    """Whether the bracket that out closes holds a number: (3, 4) m and (4t, 4.91t²) m take a unit, (a + b) m does not."""
    depth = 0
    for node in reversed(out):
        depth += (node.text in (")", "]")) - (node.text in ("(", "["))
        if node.kind == "mn" and node.text not in ("2", "3"):
            return True
        if depth == 0:
            return False
    return False


def _run(text, i, alphabet):
    return re.match(f"[{re.escape(''.join(alphabet))}]+", text[i:]).group(0)


def _token_at(text, i):
    """The Node that starts at text[i], and the index after it."""
    char = text[i]
    if char in "0123456789" or (char == "." and text[i + 1 : i + 2] in tuple("0123456789")):
        number = re.match(r"\d*\.?\d+(?:\.\d+)?", text[i:]).group(0)
        return Node("mn", number), i + len(number)
    if char in "_^":
        return _explicit_script(text, i)
    if char in SUBSCRIPTS:
        run = _run(text, i, SUBSCRIPTS)
        return _script("sub", _script_tokens("".join(SUBSCRIPTS[c] for c in run))), i + len(run)
    if char in SUPERSCRIPTS:
        run = _run(text, i, SUPERSCRIPTS)
        return _script("sup", _script_tokens("".join(SUPERSCRIPTS[c] for c in run))), i + len(run)
    if char in "′'″":  # a prime follows its symbol at the height its glyph sets
        return Node("prime", "″" if char == "″" else "′"), i + 1
    if char.isascii() and char.isalpha():
        word = re.match(r"[A-Za-z]+", text[i:]).group(0)
        end = i + len(word)
        if text[end : end + 1] == BAR:  # a mean, q̄: the bar set over the last letter
            made = [Node("mi", letter) for letter in word]
            made[-1] = Node("mi", word[-1] + BAR)
            return made, end + 1
        return _word(word, text, i), end
    if char in VULGAR:
        top, bottom = VULGAR[char]
        node = Node("frac", children=[Node("mn", top), Node("mn", bottom)])
        node.upright = True  # a small fraction, set in text size
        return node, i + 1
    if char in "-−":
        return Node("mo", "−"), i + 1
    if char == "*" and i > 0 and text[i - 1].isalpha():  # a starred symbol, t* or R*: the star set as a superscript
        return _script("sup", [Node("mo", "∗")]), i + 1
    if char == "*":
        return Node("mo", "·"), i + 1
    if char in LARGE:
        return Node("mo", {"Σ": "∑", "Π": "∏"}.get(char, char)), i + 1
    if char in GREEK or char in "∂∇ℏ∞":
        return Node("mi", char), i + 1
    return Node("mo", char), i + 1


def _word(word, text, i):
    """A run of Latin letters: a function's name, a word of text, or one variable per
    letter, so that a power set after the run sets on its last letter (½at²)."""
    before = text[i - 1] if i > 0 else " "
    after = text[i + len(word)] if i + len(word) < len(text) else " "
    if word in FUNCTIONS:
        return Node("mi", word)
    alone = before == " " and after in " ,.;:"
    if (len(word) >= 3 and word.islower()) or (alone and word in WORDS):
        return Node("mtext", word)
    return [Node("mi", letter) for letter in word]


def _explicit_script(text, i):
    """x_n, x_{n+1}, 2^−50, 2^{k+1}: the script after _ or ^, before it is set on its base."""
    which = "sub" if text[i] == "_" else "sup"
    j = i + 1
    if text[j : j + 1] == "{":
        depth, k = 1, j + 1
        while k < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[k], 0)
            k += 1
        inner, end = text[j + 1 : k - 1], k
    elif which == "sub":
        match = re.match(r"[−-]?(?:\d+(?:\.\d+)?|[A-Za-z0-9∞" + GREEK + r"]{1,3})", text[j:])
        inner = match.group(0) if match else ""
        end = j + len(inner)
    else:
        match = re.match(r"[−-]?(?:\d+(?:\.\d+)?|[A-Za-z0-9∞" + GREEK + r"])", text[j:])
        inner = match.group(0) if match else ""
        end = j + len(inner)
    return _script(which, _parse(inner)), end


def _script(which, children):
    return Node("script", which, children)


def _script_tokens(text):
    """A Unicode script's characters, "2k+1", as Nodes: numbers, letters, signs."""
    out = []
    for match in re.finditer(r"\d+|[A-Za-z]|.", text):
        piece = match.group(0)
        if piece[0] in "0123456789":
            out.append(Node("mn", piece))
        elif piece.isalpha():
            out.append(Node("mi", piece))
        else:
            out.append(Node("mo", piece))
    return out


# --- building the tree -----------------------------------------------------------------------


def _parse(text):
    """The equation as a list of Nodes: brackets grouped, scripts set on their bases,
    roots and fractions laid out."""
    return _layout(_group(_tokens(text)))


def _group(tokens):
    """Brackets and bars made into "group" Nodes holding what lies between."""
    stack, fences = [[]], []
    for token in tokens:
        bracket = token.kind == "mo" and token.text
        if bracket and (
            bracket in OPEN or (bracket == "|" and not (fences and fences[-1][0] == "|"))
        ):
            fences.append((bracket, token.spaced))
            stack.append([])
        elif bracket and (bracket in CLOSE or bracket == "|") and fences:
            opened, spaced = fences.pop()
            group = Node("group", children=stack.pop(), spaced=spaced)
            group.fence = (opened, bracket)
            stack[-1].append(group)
        else:
            stack[-1].append(token)
    while fences:  # an unclosed bracket shows as written
        opened, spaced = fences.pop()
        inner = stack.pop()
        stack[-1].append(Node("mo", opened, spaced=spaced))
        stack[-1].extend(inner)
    return stack[0]


def _layout(nodes):
    for node in nodes:
        if node.kind == "group":
            node.children = _layout(node.children)
    nodes = _attach_scripts(nodes)
    nodes = _roots(nodes)
    if _SLASHED[0]:  # in running text a fraction keeps its stroke, d/s, and the line its height
        return nodes
    nodes = _tight_fractions(nodes)
    return _loose_fractions(nodes)


_SLASHED = [False]


def _attach_scripts(nodes):
    """Each script set on the symbol before it: x₀ a "sub", t² a "sup", v₀² a "subsup"."""
    out = []
    for node in nodes:
        if node.kind != "script" or not out or out[-1].kind == "space":
            out.append(node)
            continue
        base, script = out.pop(), Node("row", children=node.children)
        if base.kind == "sub" and node.text == "sup":
            out.append(Node("subsup", children=base.children + [script], spaced=base.spaced))
        else:
            out.append(Node(node.text, children=[base, script], spaced=base.spaced))
    return out


def _roots(nodes):
    out, i = [], 0
    while i < len(nodes):
        node = nodes[i]
        if node.kind == "mo" and node.text == "√" and i + 1 < len(nodes):
            radicand = nodes[i + 1]
            inner = _unwrapped([radicand])
            out.append(Node("sqrt", children=inner, spaced=node.spaced))
            i += 2
            continue
        out.append(node)
        i += 1
    return out


def _is_atom(node):
    return node.kind not in ("space", "mtext") and not node.is_operator()


def _unwrapped(nodes):
    """A numerator, denominator or radicand: one pair of parentheses round it is dropped."""
    if len(nodes) == 1 and nodes[0].kind == "group" and nodes[0].fence == ("(", ")"):
        return nodes[0].children
    return nodes


def _fraction(top, bottom):
    spaced = top[0].spaced
    top[0].spaced = False
    rows = [Node("row", children=_unwrapped(top)), Node("row", children=_unwrapped(bottom))]
    return Node("frac", children=rows, spaced=spaced)


def _tight_fractions(nodes):
    """a/b with no space either side: the runs of touching symbols on each side."""
    out, i = [], 0
    while i < len(nodes):
        node = nodes[i]
        tight = node.kind == "mo" and node.text == "/" and not node.spaced
        if tight and i + 1 < len(nodes) and not nodes[i + 1].spaced and _is_atom(nodes[i + 1]):
            top = []
            while out and _is_atom(out[-1]) and out[-1].kind != "unit":
                top.insert(0, out.pop())
                if top[0].spaced:
                    break
            j, bottom = i + 2, [nodes[i + 1]]
            while (
                j < len(nodes)
                and not nodes[j].spaced
                and (_is_atom(nodes[j]) or (nodes[j].kind == "mo" and nodes[j].text == "!"))
            ):
                bottom.append(nodes[j])
                j += 1
            if top:
                out.append(_fraction(top, bottom))
                i = j
                continue
        out.append(node)
        i += 1
    return out


def _breaks(node):
    """Whether a loose fraction's numerator or denominator stops at this node."""
    return node.kind in ("space", "mtext") or (
        node.kind == "mo"
        and (node.text in RELATIONS or node.text in ADDITIVE or node.text in ",;.")
    )


def _loose_fractions(nodes):
    """a b / c d with spaces round the stroke: back to the last +, − or = and on to the next."""
    out, i = [], 0
    while i < len(nodes):
        node = nodes[i]
        if node.kind == "mo" and node.text == "/" and out:
            top = []
            while out and not _breaks(out[-1]):
                top.insert(0, out.pop())
            j, bottom = i + 1, []
            while j < len(nodes) and not _breaks(nodes[j]) and nodes[j].text != "/":
                bottom.append(nodes[j])
                j += 1
            if top and bottom:
                out.append(_fraction(top, bottom))
                i = j
                continue
            out.extend(top)
        out.append(node)
        i += 1
    return out


# --- writing MathML ----------------------------------------------------------------------------


THIN = '<mspace width="0.17em"></mspace>'
BAR_GAP = '<mspace width="0.15em"></mspace>'  # between a bar of |E| and the italic capital that leans over it
SIGN = '<mo form="prefix" lspace="0" rspace="0">{}</mo>'  # a sign that opens a term: −x, (−1), = −g


def _italic_capital(node, ends=False):
    """Whether `node` shows an italic Latin capital at its edge: its first glyph, or with
    `ends` its last (a script after the capital, E_k, ends the node in the script)."""
    if node.kind in ("sub", "sup", "subsup") and not ends:
        node = node.children[0]
    return node.kind == "mi" and len(node.text) == 1 and "A" <= node.text <= "Z"


def _opens_term(previous):
    """Whether a + or − after `previous` is a prefix sign, outside a binary operation between two
    terms: at the start of a row or a bracket, or after a relation, an operation or a comma."""
    return previous is None or previous.kind == "space" or previous.is_operator()


def _ml(node, base=False):
    """The MathML of one Node; base: it carries a script, and takes no space after it."""
    kind, text = node.kind, html.escape(node.text, quote=False)
    inner = _join(node.children)
    if kind == "prime":
        return f'<mo lspace="0" rspace="0">{text}</mo>'
    if kind == "mi" and text.endswith(BAR):
        return f'<mover accent="true"><mi>{text[:-1]}</mi><mo stretchy="false">¯</mo></mover>'
    if kind == "mi":
        return f"<mi>{text}</mi>" + (THIN if node.text in FUNCTIONS and not base else "")
    if kind == "mn":
        return f"<mn>{text}</mn>"
    if kind == "mtext":
        return f"<mtext> {text} </mtext>"
    if kind == "space":
        return '<mspace width="2em"></mspace>'
    if kind == "mo":
        if text == "…":
            return "<mi>…</mi>"
        if text == "/":
            return '<mo lspace="0" rspace="0">/</mo>'
        if text == ":":  # the colon of a ratio, a : b, spaced as a relation on both sides
            return '<mo lspace="0.28em" rspace="0.28em">:</mo>'
        return f"<mo>{text}</mo>"
    if kind == "unit":
        return f'<mspace width="0.2em"></mspace><mrow>{_unit_ml(node.text)}</mrow>'
    if kind in ("row", "script"):
        return f"<mrow>{inner}</mrow>"
    if kind == "group":
        opened, closer = (html.escape(part, quote=False) for part in node.fence)
        if node.fence == ("|", "|") and node.children:  # an italic capital leans over a bar it touches
            before = BAR_GAP if _italic_capital(node.children[0]) else ""
            after = BAR_GAP if _italic_capital(node.children[-1], ends=True) else ""
            return f"<mrow><mo>{opened}</mo>{before}{inner}{after}<mo>{closer}</mo></mrow>"
        return f"<mrow><mo>{opened}</mo>{inner}<mo>{closer}</mo></mrow>"
    if kind == "frac":
        made = f"<mfrac>{inner}</mfrac>"
        return f'<mstyle displaystyle="false">{made}</mstyle>' if node.upright else made
    if kind == "sqrt":
        return f"<msqrt>{inner}</msqrt>"
    if kind in ("sub", "sup", "subsup"):
        tag = {"sub": "msub", "sup": "msup", "subsup": "msubsup"}[kind]
        first, *scripts = node.children
        after = THIN if first.text in FUNCTIONS else ""
        if first.text in ("∑", "∏", "lim", "max", "min"):  # limits set below and above
            tag = {"msub": "munder", "msup": "mover", "msubsup": "munderover"}[tag]
        parts = _ml(first, base=True) + "".join(_ml(script) for script in scripts)
        return f"<{tag}>{parts}</{tag}>{after}"
    raise ValueError(f"no MathML for {node!r}")


def _join(nodes):
    """The MathML of a run of Nodes. Where the source set a space between two symbols
    ("a k dt"), a thin space keeps them apart; symbols written together stay together. A +
    or − that opens a term is a sign, set close to what it signs, as TeX sets it."""
    out, previous = [], None
    for node in nodes:
        apart = previous is not None and node.spaced and _is_atom(previous) and _is_atom(node)
        if apart and node.kind != "unit" and previous.text not in FUNCTIONS:
            out.append(THIN)
        if node.kind == "mo" and node.text in ADDITIVE and _opens_term(previous):
            out.append(SIGN.format(html.escape(node.text, quote=False)))
        else:
            out.append(_ml(node))
        previous = node
    return "".join(out)


def _unit_ml(unit):
    """A unit, "kg m/s²", upright: each symbol, its power, the strokes and spaces between."""
    out = []
    for match in re.finditer(r"([A-Za-zμΩ°]+)(⁻?[¹²³⁴⁵⁶⁷⁸⁹])?|(/)|( )|(·)", unit):
        symbol, power, stroke, space, dot = match.groups()
        if symbol:
            mi = f'<mi mathvariant="normal">{symbol}</mi>'
            if power:
                digits = "".join(SUPERSCRIPTS[c] for c in power).replace("−", "&#x2212;")
                mi = f"<msup>{mi}<mn>{digits}</mn></msup>"
            out.append(mi)
        elif stroke:
            out.append('<mo lspace="0" rspace="0">/</mo>')
        elif space:
            out.append('<mspace width="0.17em"></mspace>')
        else:
            out.append("<mo>·</mo>")
    return "".join(out)


def mathml(text, display=True):
    """The equation `text`, written in Unicode, as one <math> element."""
    _SLASHED[0] = not display
    try:
        body = _join(_parse(text.strip()))
    finally:
        _SLASHED[0] = False
    mode = ' display="block"' if display else ""
    label = html.escape(text.strip(), quote=True)
    return f'<math{mode} aria-label="{label}"><mrow>{body}</mrow></math>'


# --- which paragraphs are equations --------------------------------------------------------------

LABEL = re.compile(r"\s*\{#eq:([A-Za-z0-9_-]+)\}\s*$")


def display_equation(paragraph):
    """(the equation, its label or None) if a paragraph of one line is a display
    equation, set apart from the prose; None if it is prose.

    A paragraph ending in {#eq:NAME} is one. So is a short line holding a relation
    (=, ≤, ≈, ∝, …) and at most one word of text."""
    text = paragraph.strip()
    if "\n" in text:
        return None
    labelled = LABEL.search(text)
    if labelled:
        return text[: labelled.start()].strip(), labelled.group(1)
    if len(text) > 140 or text.endswith(":") or text.startswith(("**", "*", "[", "`", "{{")):
        return None
    if not re.search(r"[=≤≥≈∝<>]", text) or "`" in text or "](" in text:
        return None
    words = [w for w in re.findall(r"\b[a-z]{3,}\b", text) if w not in FUNCTIONS]
    return None if len(words) > 1 else (text, None)


# --- variables in running prose ------------------------------------------------------------------
#
# A variable is italic wherever it stands, in a sentence as in a display: "the remainder s − (d − s)" sets
# s and d in italic, as a display would. prose_math() finds the stretches of a line of prose that are
# mathematics, so that the build sets each as an inline <math> (and a figure's label as italic tspans):
#
# - a run of symbols that holds a variable and an operator: s − (d − s) = 2s − d, p² = 2q², a ≤ x ≤ b;
# - a bracket of variables and commas: [a, b], (x, y);
# - one variable alone: a Latin or Greek letter standing as a word (s, d, θ), or a letter with a script (q₁, λᵏ).
#
# Left as words: the articles a, A and the pronoun I alone; a capital alone (Book V, point O), which a source
# marks with $…$ where it names a point; a unit after a number (4 s, 9.8 m/s²); an abbreviation (p. 3, v.g.);
# a folio (107v); a letter inside a quotation unless it carries an operator or a script.

_SCRIPT_CHARS = "".join(SUBSCRIPTS) + "".join(SUPERSCRIPTS) + "′″" + BAR
_BOLD_VECTORS = "𝐚-𝐳𝐀-𝐙\U0001d6a8-\U0001d71b"
_SPECIAL_LETTERS = "ℝℂℤℕℚ𝒫𝒳𝓜∂∇"
_NON_ASCII_LETTER = "αβγδεζηθικλμνξπρστυφχψωϕϑ" + "ΓΔΘΛΞΠΣΦΨΩ" + _BOLD_VECTORS + _SPECIAL_LETTERS
_PROSE_LETTER = "A-Za-z" + _NON_ASCII_LETTER
_PROSE_OPERATORS = set("=≠<>≤≥≈∝≡+−×·/÷±√∑Σ∏") | set(VULGAR)
_PROSE_UNIT = re.compile(
    r"(?<![\w.])\d[\d.  ]*\s(" + UNITS.pattern + r")(?![\w]| [b-zB-HJ-Z](?![A-Za-z'’]))"
)
_PROSE_FUNCTIONS = sorted(FUNCTIONS, key=len, reverse=True)
_SUB_ATOM = r"[A-Za-z0-9∞𝐚-𝐳𝐀-𝐙α-ωϕϑ*]"
_EXPLICIT = (
    r"(?:_\{[^{}]*\}|_[A-Za-z0-9α-ωϕϑ]{1,3}(?![A-Za-z])|_"
    + _SUB_ATOM
    + r"|\^\{[^{}]*\}|\^[−-]?"
    + _SUB_ATOM
    + r"+)*"
)
_REQ_SCRIPT = (
    r"(?:["
    + re.escape(_SCRIPT_CHARS)
    + r"]+|_\{[^{}]*\}|_[A-Za-z0-9α-ωϕϑ]{1,3}(?![A-Za-z])|_"
    + _SUB_ATOM
    + r"|\^\{[^{}]*\}|\^[−-]?"
    + _SUB_ATOM
    + r"+)["
    + re.escape(_SCRIPT_CHARS)
    + r"]*"
    + _EXPLICIT
)
_PROSE_TOKEN = re.compile(
    r"(?P<func>(?:"
    + "|".join(_PROSE_FUNCTIONS)
    + r")(?![A-Za-z])["
    + re.escape(_SCRIPT_CHARS)
    + r"]*"
    + _EXPLICIT
    + r")"
    r"|(?P<var>[A-Z]{2,3}(?![A-Za-z'’])["
    + re.escape(_SCRIPT_CHARS)
    + r"]*"
    + _EXPLICIT
    + r"|["
    + _NON_ASCII_LETTER
    + r"]["
    + re.escape(_SCRIPT_CHARS)
    + r"]*"
    + _EXPLICIT
    + r"|d["
    + _PROSE_LETTER
    + r"](?![A-Za-z'’])["
    + re.escape(_SCRIPT_CHARS)
    + r"]*"
    + _EXPLICIT
    + r"|\d*[A-Za-z]"
    + _REQ_SCRIPT
    + r"|\d*[A-Za-z](?![A-Za-z'’])"
    + r"|[a-z](?=[A-Z](?![a-z])))"
    r"|(?P<num>\d+(?:[.,]\d+)*["
    + re.escape(_SCRIPT_CHARS)
    + r"]*"
    + _EXPLICIT
    + r")"
    r"|(?P<op>[∑Σ∏∫∮∬]["
    + re.escape(_SCRIPT_CHARS)
    + r"]*"
    + _EXPLICIT
    + r"|[=≠<>≤≥≈∝≡+−×·/÷±√½⅓¼¾⅔…⊥∥∠△∈∉⊂→←⇒⇔↦∼∧∞])"
    r"|(?P<bar>[|‖](?:[" + re.escape(_SCRIPT_CHARS) + r"]*" + _EXPLICIT + r")?)"
    r"|(?P<open>[(\[])|(?P<close>[)\]]" + r"[" + re.escape(_SCRIPT_CHARS) + r"]*" + _EXPLICIT + r")"
    r"|(?P<colon> : )|(?P<comma>, )|(?P<space> )"
)


def _quoted(text):
    """The stretches of `text` inside double quotation marks."""
    spans = [m.span() for m in re.finditer(r'"[^"]*"|“[^”]*”', text)]
    return lambda i: any(a < i < b for a, b in spans)


def prose_math(text):
    """The (start, end) stretches of a line of prose that are mathematics, by the rules above."""
    masked = set()
    for m in _PROSE_UNIT.finditer(text):  # 4 s, 9.8 m/s²: a quantity, its unit upright
        masked.update(range(m.start(1), m.end(1)))
    for m in re.finditer(r"(?<![\w/])(?:" + UNITS.pattern + r")(?![\w])", text):  # m/s², kg m²: a unit named alone
        if (
            re.search(r"[/·⁻ ]", m.group(0))
            and not re.search(r"[+−=×·]\s*$", text[: m.start()])
            and not text[m.end() :].startswith("/(")
        ):
            masked.update(range(m.start(), m.end()))
    quoted = _quoted(text)
    spans, i = [], 0
    while i < len(text):
        boundary = i == 0 or not (text[i - 1].isalnum() or text[i - 1] in "'’_^.*"
                                  or re.search(r"[_^]\{[^{}]*$", text[:i]))  # inside a script's braces
        if not boundary or i in masked or text[i] == " ":
            i += 1
            continue
        tokens, j, stack = [], i, []
        while j < len(text) and j not in masked:
            m = _PROSE_TOKEN.match(text, j)
            if not m:
                break
            kind, mark = m.lastgroup, m.group(0)
            if kind == "bar":  # a bar closes an open bar (with any trailing script), else opens a bare bar
                if stack and stack[-1] == mark[0] and tokens and tokens[-1][0] != "open":
                    kind = "close"
                else:
                    kind, mark = "open", mark[0]
                    j = m.start() + 1
                    stack.append(mark)
                    tokens.append((kind, mark, m.start()))
                    continue
            if kind == "open":
                stack.append(mark[0])
            elif kind == "close":
                if not stack or stack[-1] != {")": "(", "]": "[", "|": "|", "‖": "‖"}[mark[0]]:
                    break
                stack.pop()
            if kind == "comma" and not stack:
                break
            if kind == "space" and tokens and tokens[-1][0] == "space":
                break
            tokens.append((kind, mark, j))
            j = m.end()
        while tokens and (tokens[-1][0] in ("space", "colon", "comma", "op", "open") and tokens[-1][1] not in "½⅓¼¾⅔…"):
            if tokens[-1][0] == "open":
                stack.pop()
            tokens.pop()
        while tokens and stack:  # an unclosed bracket: cut back to before it
            kind, mark, _ = tokens.pop()
            if kind == "open":
                stack.pop()
            elif kind == "close":
                stack.append({")": "(", "]": "[", "|": "|", "‖": "‖"}[mark[0]])
        while tokens and tokens[0][0] in ("space", "op") and tokens[0][1][0] not in "−√±∑Σ∏∫∮":
            tokens.pop(0)
        if not tokens:
            i += 1
            continue
        start, end = tokens[0][2], tokens[-1][2] + len(tokens[-1][1])
        if _is_math(text, tokens, start, end, quoted(start)):
            spans.append((start, end))
            i = end
        else:
            i = max(i + 1, tokens[0][2] + 1) if tokens[0][2] > i else i + 1
    return spans


def _is_math(text, tokens, start, end, quoted):
    if any("^{" in s or "_{" in s for _, s, _ in tokens):
        return not quoted
    variables = [t for t in tokens if t[0] == "var"]
    if not variables:  # 60ᵏ, 2ⁿ: a number raised to a letter
        return any(k == "num" and re.search("[ᵃ-ᶻⁱⁿᵏ]", s) for k, s, _ in tokens)
    operators = [t for t in tokens if t[0] in ("op", "colon", "func") or (t[0] == "close" and len(t[1]) > 1)]
    brackets = any(t[0] == "open" for t in tokens)
    if len(tokens) > 1 and UNITS.fullmatch(text[start:end]):  # m/s² named alone, a unit
        return False
    if operators:
        return True
    if brackets and any(t[0] == "comma" for t in tokens):
        return not quoted
    if len(tokens) == 3 and brackets:  # (s): a unit or a variable in a bracket
        word = variables[0][1]
        return not quoted and not UNITS.fullmatch(word)
    if all(t[0] in ("var", "space") for t in tokens) and len(variables) > 1:  # x y, a product
        return not quoted and not any(t[1].isupper() for t in variables)
    if (
        all(t[0] in ("num", "var", "space") for t in tokens)
        and any(t[0] == "num" for t in tokens)
        and any(
            any(c in _SCRIPT_CHARS + "_^" or c in _NON_ASCII_LETTER for c in t[1])
            for t in variables
        )
    ):  # 4πx^{3/2}, 2πr: a coefficient times a Greek or scripted variable
        return not quoted
    if len(variables) != 1 or len(tokens) != 1:
        return False
    word = variables[0][1]
    scripted = len(word) > 1 and any(c in _SCRIPT_CHARS + "_^" for c in word)
    if scripted:
        return True
    if quoted or word[0].isdigit():
        return False
    if word == "a":  # the article, unless it stands in a list of variables: a and b, a, b
        letter = "[b-zα-ω]"
        listed = re.match(r" (?:and|or) " + letter + r"(?![\w'’])|, " + letter + r"(?![\w'’])", text[end : end + 8])
        return bool(listed or re.search(r"(?<![\w'’])" + letter + r"(?: and| or|,) $", text[max(0, start - 8) : start]))
    if word in ("A", "I") or word.isupper():
        return False
    after = text[end : end + 3]
    if re.match(r"\.[A-Za-z]|\. \d", after):  # v.g., p. 3
        return False
    if re.search(r"\d[rv]$", text[max(0, start - 4) : end]):  # a folio, 107v
        return False
    return True


def svg_text_math(svg):
    """An SVG drawing with the variables of its words set in italic, by prose_math's rules: each
    letter of a stretch of mathematics in a <text> mark becomes an italic <tspan>; words, digits,
    operators and units stay upright."""

    points = set()
    for label in re.findall(r"<text\b[^>]*>([A-Z][′'₀-₉]*)</text>", svg):
        points.add(label[0])

    def words(match):
        opening, body = match.group(1), match.group(2)
        if "font-style:italic" in opening or "<" in body:
            return match.group(0)
        plain = html.unescape(body)
        if re.fullmatch(r"[A-Z]{1,3}[′'₀-₉]*", plain.strip()):  # a point's name, A or AB, set as the text sets it
            return opening + _italic_letters(plain) + "</text>"
        spans = prose_math(plain)
        if points:  # the drawing names its points with labels: AC and EC in its words are those points
            for m in re.finditer(r"(?<![\w])[A-Z]{1,4}(?![\w'’])", plain):
                if set(m.group(0)) <= points and not any(a <= m.start() < b for a, b in spans):
                    spans.append(m.span())
            spans.sort()
        out, last = [], 0
        for start, end in spans:
            out.append(html.escape(plain[last:start], quote=False))
            out.append(_italic_letters(plain[start:end]))
            last = end
        out.append(html.escape(plain[last:], quote=False))
        return opening + "".join(out) + "</text>"

    return re.sub(r"(<text\b[^>]*>)(.*?)</text>", words, svg, flags=re.S)


def _italic_letters(stretch):
    """A stretch of mathematics for an SVG label: its letters in italic tspans, the rest as written
    (a function's name upright)."""
    out, i = [], 0
    for match in re.finditer(r"[" + _PROSE_LETTER + r"]+", stretch):
        out.append(html.escape(stretch[i : match.start()], quote=False))
        word = match.group(0)
        if word in FUNCTIONS:
            out.append(word)
        else:
            out.append(f'<tspan font-style="italic">{html.escape(word, quote=False)}</tspan>')
        i = match.end()
    out.append(html.escape(stretch[i:], quote=False))
    return "".join(out)
