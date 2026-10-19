"""LaTeX mathematics in a note, set as Unicode text for the Lessons window.

The notes are written for GitHub and VS Code: $...$ inline and $$...$$ as a display. The
window shows Markdown through viz.markdown_page, which has no LaTeX, so convert() turns each
span into the Unicode the notes used before: Greek letters, sub- and superscripts where Unicode
has them, a square root, a fraction as a/b when both parts are single terms and as (a)/(b)
otherwise, accents as combining marks. A command this table does not know keeps its bare name;
no dollar sign survives. A display becomes a paragraph of its own that opens with DISPLAY, which
markdown_page sets centred.
"""

import re

DISPLAY = "⁣"  # opens a paragraph that markdown_page sets as a centred formula

GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε",
    "zeta": "ζ", "eta": "η", "theta": "θ", "vartheta": "ϑ", "iota": "ι", "kappa": "κ",
    "lambda": "λ", "mu": "μ", "nu": "ν", "xi": "ξ", "pi": "π", "varpi": "ϖ", "rho": "ρ",
    "varrho": "ϱ", "sigma": "σ", "varsigma": "ς", "tau": "τ", "upsilon": "υ", "phi": "φ",
    "varphi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω", "Gamma": "Γ", "Delta": "Δ",
    "Theta": "Θ", "Lambda": "Λ", "Xi": "Ξ", "Pi": "Π", "Sigma": "Σ", "Upsilon": "Υ",
    "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω",
}  # fmt: skip
SPACED = {"cdot": " · ", "times": " × ", "pm": " ± ", "mp": " ∓ "}
SYMBOLS = {
    "cdot": "·", "times": "×", "pm": "±", "mp": "∓", "le": "≤", "leq": "≤", "ge": "≥",
    "geq": "≥", "ne": "≠", "neq": "≠", "approx": "≈", "sim": "∼", "simeq": "≃", "propto": "∝",
    "to": "→", "rightarrow": "→", "leftarrow": "←", "uparrow": "↑", "downarrow": "↓",
    "mapsto": "↦", "Rightarrow": "⇒", "Longrightarrow": "⟹", "implies": "⟹", "infty": "∞",
    "partial": "∂", "nabla": "∇", "int": "∫", "oint": "∮", "iint": "∬", "sum": "Σ",
    "prod": "Π", "ell": "ℓ", "hbar": "ħ", "circ": "°", "cdots": "⋯", "dots": "…",
    "ldots": "…", "langle": "⟨", "rangle": "⟩", "perp": "⊥", "parallel": "∥", "otimes": "⊗",
    "odot": "⊙", "in": "∈", "ll": "≪", "gg": "≫", "mid": "∣", "dagger": "†", "prime": "′",
    "lvert": "|", "rvert": "|", "vert": "|", "lVert": "‖", "rVert": "‖", "Vert": "‖",
    "lceil": "⌈", "rceil": "⌉", "lfloor": "⌊", "rfloor": "⌋", "ast": "∗", "div": "÷",
    "equiv": "≡", "cap": "∩", "cup": "∪", "subset": "⊂", "forall": "∀", "exists": "∃",
    "neq": "≠", "star": "⋆", "oplus": "⊕", "hat": "^",
}  # fmt: skip
SPACES = {",": " ", ";": " ", ":": " ", "!": "", " ": " ", "quad": " ",
          "qquad": "  "}  # fmt: skip
NAMES = {
    "sin", "cos", "tan", "cot", "sec", "csc", "sinh", "cosh", "tanh", "coth", "arcsin",
    "arccos", "arctan", "ln", "log", "exp", "max", "min", "lim", "sup", "inf", "det", "dim",
    "ker", "arg", "gcd", "Pr", "deg", "mod",
}  # fmt: skip
FONTS = {"mathbf", "mathrm", "mathit", "mathsf", "mathtt", "operatorname", "text", "textbf",
         "textrm", "boldsymbol", "bm", "mbox", "mathbb", "mathfrak"}  # fmt: skip
ACCENTS = {"dot": "̇", "ddot": "̈", "hat": "̂", "bar": "̄",
           "tilde": "̃", "vec": "⃗", "overline": "̄"}  # fmt: skip
DROPPED = {"left", "right", "bigl", "bigr", "Bigl", "Bigr", "biggl", "biggr", "big", "Big",
           "displaystyle", "textstyle", "limits", "nolimits", "mathopen", "mathclose"}  # fmt: skip
SUPERSCRIPT = dict(zip("0123456789+-=()abcdefghijklmnoprstuvwxyzABDEGHIJKLMNOPRTUVW",
                       "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻᴬᴮᴰᴱᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾᴿᵀᵁⱽᵂ"))  # fmt: skip
SUBSCRIPT = dict(zip("0123456789+-=()aehijklmnoprstuvx", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ"))  # fmt: skip
DELIMITERS = {"(": "(", ")": ")", "[": "[", "]": "]", "|": "|", ".": "", "/": "/", "<": "⟨",
              ">": "⟩"}  # fmt: skip

VULGAR = {"1/2": "½", "1/3": "⅓", "2/3": "⅔", "1/4": "¼", "3/4": "¾", "1/5": "⅕", "2/5": "⅖",
          "3/5": "⅗", "4/5": "⅘", "1/6": "⅙", "5/6": "⅚", "1/8": "⅛", "3/8": "⅜", "5/8": "⅝",
          "7/8": "⅞"}  # fmt: skip
OPERAND_COMMANDS = set(GREEK) | NAMES | {"sqrt", "frac", "dfrac", "tfrac", "left", "bigl", "Bigl",
                                         "mathrm", "mathbf", "operatorname", "ddot", "dot", "hat",
                                         "bar", "vec", "ell", "partial", "hbar", "nabla", "text"}
OPENERS = {"left", "bigl", "Bigl"}
_WORD = re.compile(r"[A-Za-z]+")
_MARKS = "\u0300-\u036f′″‴°\u00b2\u00b3\u00b9\u2070-\u209f"
_ATOM = re.compile(rf"\d+(?:\.\d+)?|[^\W\d_][{_MARKS}]*|[d∂][^\W\d_][{_MARKS}]*")
# A term is a run of symbols with at most a leading sign. The minus sign U+2212 lies inside the
# mathematical block, so the run skips it (− is not in the class): E−1 is not one term.
_TERM = re.compile(r"[−+]?[\w.′″‴°̀-ͯ⁰-₟∀-∑∓-⋿]+")


def _balanced(text):
    """Whether text is one parenthesised group, '(' first and its ')' last, with any exponent."""
    text = text.rstrip("\u00b2\u00b3\u00b9\u2070\u2071\u2074\u2075\u2076\u2077\u2078\u2079\u207a\u207b\u207f")
    if not (text.startswith("(") and text.endswith(")")):
        return False
    depth = 0
    for i, char in enumerate(text):
        depth += (char == "(") - (char == ")")
        if depth == 0 and i < len(text) - 1:
            return False
    return depth == 0


def _single(text):
    """Whether text reads as one term, so that a/b needs no parentheses."""
    if text.startswith("√"):
        return _single(text[1:])
    return bool(_TERM.fullmatch(text)) or _balanced(text)


def _atom(text):
    """Whether text is one symbol, number or group: what a / may divide by without parentheses."""
    text = text.removeprefix("−")
    if text.startswith("√"):
        return _atom(text[1:])
    return bool(_ATOM.fullmatch(text)) or _balanced(text)


def _wrapped(text, divisor=False):
    return text if (_atom(text) if divisor else _single(text)) else f"({text})"


class Converter:
    """One span of LaTeX, read left to right."""

    def __init__(self, source, in_table=False):
        self.source = source
        self.in_table = in_table  # a span in a Markdown table row: a pipe must be escaped
        self.at = 0
        self.before = ""  # the last character written, for the spacing a function name needs

    def done(self):
        return self.at >= len(self.source)

    def peek(self):
        return self.source[self.at] if not self.done() else ""

    def sequence(self, stop=""):
        """Text up to a closing brace (taken) or the end."""
        out = []
        outer = self.before
        while not self.done():
            char = self.peek()
            if char == "}" and stop == "}":
                self.at += 1
                self.before = outer
                return "".join(out)
            made = self.item()
            out.append(made)
            self.before = made[-1:] or self.before
        self.before = outer
        return "".join(out)

    def group(self):
        """The argument that follows: a {group}, a command or one character."""
        while self.peek() == " ":
            self.at += 1
        if self.peek() == "{":
            self.at += 1
            return self.sequence("}")
        if self.done():
            return ""
        if self.peek() == "\\":
            return self.item()
        char = self.peek()
        self.at += 1
        return self.mapped(char)

    def raw_group(self):
        """The argument that follows, as LaTeX source, left unconverted."""
        while self.peek() == " ":
            self.at += 1
        if self.peek() == "{":
            depth, start = 0, self.at
            while not self.done():
                char = self.peek()
                depth += (char == "{") - (char == "}")
                self.at += 1
                if depth == 0:
                    return self.source[start + 1 : self.at - 1]
            return self.source[start + 1 :]
        if self.peek() == "\\":
            start = self.at
            self.at += 1
            match = _WORD.match(self.source, self.at)
            self.at = match.end() if match else self.at + 1
            return self.source[start : self.at]
        char = self.peek()
        self.at += 1
        return char

    @staticmethod
    def mapped(char):
        if char == "-":
            return "−"
        if char == "'":
            return "′"
        if char == "~":
            return " "
        if char in "&":
            return " "
        return char

    def item(self):
        char = self.peek()
        if char == "\\":
            return self.command()
        if char == "{":
            self.at += 1
            return self.sequence("}")
        if char in "^_":
            self.at += 1
            return self.script(char, text_of(self.raw_group()))
        if char.isspace():
            while self.peek().isspace():
                self.at += 1
            return " "
        self.at += 1
        if self.in_table and char == "|":
            return "\\|"
        if char == "'":
            run = 1
            while self.peek() == "'" and run < 3:
                self.at += 1
                run += 1
            return "′″‴"[run - 1]
        return self.mapped(char)

    def script(self, kind, argument):
        table = SUPERSCRIPT if kind == "^" else SUBSCRIPT
        plain = argument.replace("−", "-")
        if plain and all(c in table for c in plain):
            return "".join(table[c] for c in plain)
        if argument in ("*", "∗"):
            return "∗"
        if argument == "°":
            return "°"
        if argument == "′":
            return "′"
        if kind == "_" and re.fullmatch(r"[A-Za-z0-9]{1,3}", argument):
            return "_" + argument  # markdown_page sets a letter and _x as a lowered x
        return f"{kind}{argument}" if _single(argument) else f"{kind}({argument})"

    def command(self):
        self.at += 1  # the backslash
        match = _WORD.match(self.source, self.at)
        if not match:
            if self.done():
                return ""
            char = self.peek()
            self.at += 1
            if char == "\\":
                return " "
            if char in SPACES:
                return SPACES[char]
            return {"{": "{", "}": "}", "%": "%", "$": "$", "&": "&", "#": "#", "_": "_",
                    "|": "‖"}.get(char, char)  # fmt: skip
        name = match.group(0)
        self.at = match.end()
        if name in ("frac", "dfrac", "tfrac"):
            top, bottom = self.group(), self.group()
            return self.fraction(top, bottom)
        if name == "sqrt":
            index = ""
            if self.peek() == "[":
                end = self.source.index("]", self.at)
                index = text_of(self.source[self.at + 1 : end])
                self.at = end + 1
            body = self.group()
            root = {"": "√", "3": "∛", "4": "∜"}.get(index, f"{index}√")
            return root + (body if _single(body) else f"({body})")
        if name in ACCENTS:
            body = self.group()
            if len(body) == 1:
                return body + ACCENTS[name]
            return f"{name}({body})"
        if name == "operatorname":
            return self.function(self.group())
        if name in FONTS:
            return self.group()
        if name == "mathcal":
            body = self.group()
            return "𝓜" if body == "M" else body
        if name in DROPPED:
            if name in ("left", "right", "bigl", "bigr", "Bigl", "Bigr", "biggl", "biggr", "big",
                        "Big"):
                return self.delimiter()
            return ""
        if name == "tag":
            return f" ({self.group()})"
        if name == "begin" or name == "end":
            self.group()
            return ""
        if self.in_table and name in ("lvert", "rvert", "vert"):
            return "\\|"
        if name in GREEK:
            return GREEK[name]
        if name in SPACED:
            return SPACED[name]
        if name in SYMBOLS:
            return SYMBOLS[name]
        if name in SPACES:
            return SPACES[name]
        if name in NAMES:
            return self.function(name)
        if name in ("lVert", "rVert"):
            return "‖"
        return name + (" " if self.peek().isalnum() or self.peek() == "{" else "")  # unknown: bare

    def operand_follows(self):
        """Whether a factor comes next in the source, so that a fraction before it needs
        parentheses: (a/b) x reads differently from a/b x."""
        match = re.compile(r"(?:\\[,;:! ]|\s)*").match(self.source, self.at)
        at = match.end()
        char = self.source[at : at + 1]
        if char and (char.isalnum() or char in "([{"):
            return True
        if char == "\\":
            word = _WORD.match(self.source, at + 1)
            return bool(word) and word.group(0) in OPERAND_COMMANDS
        return False

    def fraction(self, top, bottom):
        """top/bottom, as a vulgar fraction for small integers, in parentheses where a factor
        follows."""
        whole = f"{top}/{bottom}"
        if whole in VULGAR and not self.before.isdigit():
            return VULGAR[whole]
        text = f"{_wrapped(top)}/{_wrapped(bottom, divisor=True)}"
        if self.operand_follows():
            text = f"({text})"
        return f" {text}" if self.before.isalnum() else text

    def function(self, name):
        """A function name with its scripts, spaced from what it acts on; a fraction it acts
        on goes in parentheses."""
        out = (" " if self.before.isalnum() or self.before in ")" else "") + name
        while self.peek() in ("^", "_"):
            out += self.item()
        match = re.compile(r"\s*").match(self.source, self.at)
        ahead = self.source[match.end() : match.end() + 6]
        if re.match(r"\\[dt]?frac\b", ahead):
            self.at = match.end()
            self.at += len(re.match(r"\\[dt]?frac", ahead).group(0))
            top, bottom = self.group(), self.group()
            return f"{out}({_wrapped(top)}/{_wrapped(bottom, divisor=True)})"
        return out + (" " if self.operand_follows_at(match.end()) else "")

    def operand_follows_at(self, at):
        char = self.source[at : at + 1]
        if char.isalnum():
            return True
        if char == "\\":
            word = _WORD.match(self.source, at + 1)
            return bool(word) and word.group(0) in OPERAND_COMMANDS - OPENERS
        return False

    def delimiter(self):
        """The delimiter after \\left, \\right or \\big: a character or a command."""
        char = self.peek()
        if char == "\\":
            return self.command()
        self.at += 1
        if self.in_table and char == "|":
            return "\\|"
        return DELIMITERS.get(char, char)


def text_of(latex, in_table=False):
    """One span of LaTeX as Unicode text, single-spaced. In a table row a pipe comes out as
    \\| so that the row keeps its cells."""
    converter = Converter(latex.replace("\\\\", "\\\\ "), in_table)
    out = converter.sequence()
    out = re.sub(r"[ \t\n]+", " ", out).strip()
    return re.sub(r"([(\[]) ", r"\1", re.sub(r" ([,.;:)\]])", r"\1", out))


_DISPLAY = re.compile(r"(?<!\\)\$\$(.+?)(?<!\\)\$\$", re.S)
_INLINE = re.compile(r"(?<![\\$])\$(?!\s|\$)((?:[^$\n]|\n(?!\s*\n))+?)(?<![\s\\])\$(?![\d$])")
_FENCE = re.compile(r"^```.*?^```[ \t]*$", re.M | re.S)
_CODE = re.compile(r"`[^`\n]*`")


def convert(markdown):
    """Markdown with each $...$ and $$...$$ span set as Unicode text. Code fences and code spans
    stay as typed."""
    pieces, last = [], 0
    for fence in _FENCE.finditer(markdown):
        pieces.append(_prose(markdown[last : fence.start()]))
        pieces.append(fence.group(0))
        last = fence.end()
    pieces.append(_prose(markdown[last:]))
    return "".join(pieces)


def _prose_block(text, in_table=False):
    out, last = [], 0
    for code in _CODE.finditer(text):
        out.append(_spans(text[last : code.start()], in_table))
        out.append(code.group(0))
        last = code.end()
    out.append(_spans(text[last:], in_table))
    return "".join(out)


def _prose(text):
    """Prose, with each Markdown table row read whole, so that every pipe in its maths is escaped."""
    out, block, display = [], "", False
    for line in text.splitlines(keepends=True):
        if not display and line.lstrip().startswith("|"):
            out.append(_prose_block(block))
            out.append(_prose_block(line, in_table=True))
            block = ""
        else:
            block += line
        if line.count("$$") % 2:
            display = not display
    out.append(_prose_block(block))
    return "".join(out)


def _spans(text, in_table=False):
    text = _DISPLAY.sub(lambda m: f"\n\n{DISPLAY}{text_of(m.group(1))}\n\n", text)
    text = _INLINE.sub(lambda m: text_of(m.group(1), in_table), text)
    return text.replace("\\$", "$")

