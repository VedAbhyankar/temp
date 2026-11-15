"""The lexer: a program's text as tokens, each with its line and column (language.md, 5.1).

A number stays text, so that decimal() reads it exactly. A unit name is a NAME token here: the parser
decides which names are units, from the unit table, and only directly after a number. Comments are
dropped. Indentation follows Python's rule: a deeper line opens a block (INDENT), a shallower one closes
blocks (DEDENT), and a line that matches no open block is refused.
"""

import re

from simulation.language.syntax import LanguageError

_TOKEN = re.compile(
    r"""
    (?P<space>[ \t]+)
    |(?P<comment>\#[^\n]*)
    |(?P<assumption>A\d+[a-z]?(?:\.\d+)+)
    |(?P<number>(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?)
    |(?P<name>[A-Za-z_][A-Za-z0-9_]*)
    |(?P<string>"[^"\n]*")
    |(?P<op>\+-|\*\*|[-+*/^()\[\],:.=<>])
    """,
    re.VERBOSE,
)


class Token:
    """One token: its kind (NUMBER, NAME, STRING, ASSUMPTION, OP, NEWLINE, INDENT, DEDENT, EOF),
    its text, and the line and column (both from 1) where it begins."""

    __slots__ = ("kind", "text", "line", "col")

    def __init__(self, kind, text, line, col):
        self.kind, self.text, self.line, self.col = kind, text, line, col

    def __repr__(self):
        return f"Token({self.kind}, {self.text!r}, {self.line}:{self.col})"


def tokenize(text, path="<program>"):
    """The program's tokens, ending with EOF. A character outside the language, a tab in the
    indentation, or an indent that matches no block raises LanguageError at its place."""
    tokens = []
    stack = [0]  # the indents of the open blocks
    for line_no, raw in enumerate(text.split("\n"), start=1):
        body = raw.rstrip()
        stripped = body.lstrip(" ")
        if not stripped or stripped.startswith("#"):
            continue  # a blank or comment-only line carries no statement
        if "\t" in body[: len(body) - len(stripped)]:
            raise LanguageError(path, line_no, 1, "a tab is not indentation in this language.",
                                "Indent the line with spaces, as the examples do.")
        indent = len(body) - len(stripped)
        if indent > stack[-1]:
            stack.append(indent)
            tokens.append(Token("INDENT", "", line_no, 1))
        while indent < stack[-1]:
            stack.pop()
            tokens.append(Token("DEDENT", "", line_no, 1))
        if indent != stack[-1]:
            raise LanguageError(path, line_no, 1, "this line's indent matches no block above it.",
                                "Indent it to the column of a block's first line.")
        pos = indent
        while pos < len(body):
            match = _TOKEN.match(body, pos)
            if match is None:
                raise LanguageError(path, line_no, pos + 1,
                                    f"the character {body[pos]!r} is not part of the language.",
                                    "Remove it, or write the quantity with its unit.")
            kind = match.lastgroup
            if kind not in ("space", "comment"):
                tokens.append(Token(_KIND.get(kind, kind.upper()), match.group(), line_no, pos + 1))
            pos = match.end()
        tokens.append(Token("NEWLINE", "", line_no, len(body) + 1))
    last = len(text.split("\n"))
    while len(stack) > 1:
        stack.pop()
        tokens.append(Token("DEDENT", "", last, 1))
    tokens.append(Token("EOF", "", last, 1))
    return tokens


_KIND = {"number": "NUMBER", "name": "NAME", "string": "STRING", "assumption": "ASSUMPTION", "op": "OP"}
