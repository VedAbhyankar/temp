"""Build sprint B9 of docs/project/plans/language_spec.md (section 12.2): the lexer of L1 to L11.

``lex(text, file)`` gives a program's tokens (syntax.Token, with spans of syntax.Span, E1), the trivia of each token
(the comments of L3, each attached to the token after it, or to the line before it at the end of a block) and the
lexical errors as errors.Error records (E101 to E106, E108 and E109). The lexer reads the tables of version 1
(tables.load(1)): the token classes of L7 in their order, the keywords of L9 and the units of L12.

The lexer takes the next character after an error, and the line's other tokens stand (E3). Indentation follows L5 and
counts the spaces before a line's first token; a tab is refused (E103) and not counted.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from simulation.language_next import errors, tables
from simulation.language_next import syntax
from simulation.language_next.syntax import TokenKind

OPERATOR_KINDS = {
    "+-": TokenKind.PLUS_MINUS,
    "+": TokenKind.PLUS,
    "-": TokenKind.MINUS,
    "*": TokenKind.STAR,
    "/": TokenKind.SLASH,
    "^": TokenKind.CARET,
    "(": TokenKind.LPAREN,
    ")": TokenKind.RPAREN,
    "[": TokenKind.LBRACKET,
    "]": TokenKind.RBRACKET,
    ",": TokenKind.COMMA,
    ":": TokenKind.COLON,
    ".": TokenKind.DOT,
    "=": TokenKind.EQUALS,
}

# The classes that make a token by maximal munch (L7); a class first in this order wins a tie of length. STRING is
# read by its own scanner (it must report a bad escape, E105, which its regular expression cannot match), and COMMENT
# is trivia.
MUNCH_CLASSES = ("ASSUMPTION", "NUMBER", "LABEL", "identifier", "operator")

_INTEGER = re.compile(r"[0-9]+")
_LABEL_NUMBER = re.compile(r"[0-9]+")


@dataclass(frozen=True)
class Comment:
    """A comment of L3: its text from `#` to the end of its line, as written, and its span."""

    text: str
    span: syntax.Span


@dataclass(frozen=True)
class Lexed:
    """The result of lex: the tokens (the last is EOF), the trivia of each token, and the lexical errors.

    trivia[i] holds the comments attached to tokens[i]; a comment before a DEDENT or the end of the file is attached
    to the line end before it (the NEWLINE of the line before), as L3 gives.
    """

    tokens: tuple
    trivia: tuple
    errors: tuple


def lex(text: str, file: str = "program.scene") -> Lexed:
    """The tokens, trivia and lexical errors of a program's text, reported against the file's name."""
    return _Lexer(text, file, tables.load(1)).run()


class _Lexer:
    def __init__(self, text: str, file: str, lexicon: tables.Tables):
        if text.startswith("﻿"):
            text = text[1:]
        text = text.replace("\r\n", "\n")
        self.lines = text.split("\n")
        self.file = file
        self.lexicon = lexicon
        self.classes = {cls.name: cls for cls in lexicon.tokens}
        self.comment_pattern = self.classes["COMMENT"].pattern
        self.tokens: list[syntax.Token] = []
        self.trivia: list[list[Comment]] = []
        self.pending: list[Comment] = []
        self.errors: list[errors.Error] = []
        self.stack = [0]
        self.last_newline: int | None = None
        self.version_checked = False

    # ---- the program --------------------------------------------------------------------------------------------

    def run(self) -> Lexed:
        for number, line in enumerate(self.lines, start=1):
            self._line(number, line)
        last_number = len(self.lines)
        last_column = len(self.lines[-1]) + 1
        end = syntax.Span(last_number, last_column, last_number, last_column)
        while len(self.stack) > 1:
            self.stack.pop()
            self._emit(TokenKind.DEDENT, "", end, holds_trivia=False)
        target = self.last_newline
        self._emit(TokenKind.EOF, "", end, holds_trivia=False)
        if self.pending:
            if target is not None:
                self.trivia[target].extend(self.pending)
            else:
                self.trivia[-1].extend(self.pending)
            self.pending = []
        return Lexed(
            tokens=tuple(self.tokens),
            trivia=tuple(tuple(c) for c in self.trivia),
            errors=tuple(self.errors),
        )

    def _emit(self, kind: TokenKind, text: str, span: syntax.Span, holds_trivia: bool = True) -> None:
        if kind is TokenKind.DEDENT and self.last_newline is not None and self.pending:
            # A comment before a DEDENT is attached to the line before it (L3).
            self.trivia[self.last_newline].extend(self.pending)
            self.pending = []
        self.tokens.append(syntax.Token(kind, text, span))
        self.trivia.append([])
        if kind is TokenKind.NEWLINE:
            self.last_newline = len(self.tokens) - 1
        if holds_trivia:
            self.trivia[-1].extend(self.pending)
            self.pending = []

    # ---- one line -----------------------------------------------------------------------------------------------

    def _line(self, number: int, line: str) -> None:
        indent = 0
        pos = 0
        while pos < len(line) and line[pos] in " \t":
            if line[pos] == " ":
                indent += 1
            else:
                self._tab(number, pos + 1)
            pos += 1
        items = self._scan(number, line, pos)
        tokens = [item for item in items if item[0] == "token"]
        if not tokens:
            for item in items:
                if item[0] == "comment":
                    self.pending.append(item[1])
            return
        first = tokens[0]
        first_span = syntax.Span(number, first[3], number, first[4])
        self._version(number, tokens, first_span)
        self._label_check(number, tokens)
        self._indentation(number, indent, first_span)
        for item in items:
            if item[0] == "comment":
                self.pending.append(item[1])
            else:
                _, kind, text, first_col, last_col = item
                self._emit(kind, text, syntax.Span(number, first_col, number, last_col))
        end = len(line) + 1
        self._emit(TokenKind.NEWLINE, "", syntax.Span(number, end, number, end))

    def _scan(self, number: int, line: str, pos: int) -> list:
        """The items of a line from `pos`: ("token", kind, text, first, last) and ("comment", Comment)."""
        items: list = []
        while pos < len(line):
            char = line[pos]
            column = pos + 1
            if char == " ":
                pos += 1
                continue
            if char == "\t":
                self._tab(number, column)
                pos += 1
                continue
            if char == "#":
                match = self.comment_pattern.match(line, pos)
                text = match.group(0)
                for offset, inner in enumerate(text):
                    if inner == "\r":
                        self._char(number, line, pos + offset, items)
                items.append(("comment", Comment(text, syntax.Span(number, column, number, column + len(text) - 1))))
                pos = match.end()
                continue
            if char == '"':
                pos = self._string(number, line, pos, items)
                continue
            if not (" " <= char <= "~"):
                self._char(number, line, pos, items)
                pos += 1
                continue
            end, name = self._munch(line, pos)
            if name is None:
                self._char(number, line, pos, items)
                pos += 1
                continue
            text = line[pos:end]
            items.append(("token", self._kind(name, text), text, column, end))
            pos = end
        return items

    def _munch(self, line: str, pos: int) -> tuple:
        """The longest token of the munch classes at `pos`, a class first in L7's order winning a tie."""
        best_end, best_name = pos, None
        for name in MUNCH_CLASSES:
            match = self.classes[name].pattern.match(line, pos)
            if match is not None and match.end() > best_end:
                best_end, best_name = match.end(), name
        return best_end, best_name

    def _kind(self, name: str, text: str) -> TokenKind:
        if name == "ASSUMPTION":
            return TokenKind.ASSUMPTION
        if name == "NUMBER":
            return TokenKind.NUMBER
        if name == "LABEL":
            return TokenKind.LABEL
        if name == "operator":
            return OPERATOR_KINDS[text]
        if text in self.lexicon.keywords:
            return TokenKind.KEYWORD
        if text in self.lexicon.units:
            return TokenKind.UNIT
        return TokenKind.NAME

    def _string(self, number: int, line: str, start: int, items: list) -> int:
        """A STRING of one line, read to its closing quotation mark; a bad escape is E105, no closing mark E108."""
        index = start + 1
        bad_escapes: list[int] = []
        closed = False
        while index < len(line):
            char = line[index]
            if char == '"':
                closed = True
                break
            if char == "\\":
                if index + 1 >= len(line):
                    index += 1
                    break
                if line[index + 1] in '"\\':
                    index += 2
                    continue
                bad_escapes.append(index)
                index += 2
                continue
            if char == "\r":
                self._char(number, line, index, items)
            index += 1
        if closed:
            end = index + 1
        else:
            end = len(line)
        text = line[start:end]
        items.append(("token", TokenKind.STRING, text, start + 1, end))
        for escape in bad_escapes:
            self._bad_escape(number, line, start, escape, text)
        if not closed:
            self.errors.append(
                errors.Error(
                    code="E108",
                    primary=errors.Span(self.file, number, start + 1, end),
                    message="the string has no closing quotation mark on its line.",
                    help="close it on the line.",
                )
            )
        return end if closed else len(line)

    # ---- the errors ---------------------------------------------------------------------------------------------

    def _tab(self, number: int, column: int) -> None:
        self.errors.append(
            errors.Error(
                code="E103",
                primary=errors.Span(self.file, number, column, column),
                message="a tab is not whitespace in this language.",
                help="indent with spaces; the block's lines start at one column.",
            )
        )

    def _char(self, number: int, line: str, pos: int, items: list) -> None:
        """E102: a character outside the printable ASCII, or a CR, that the language refuses (L2)."""
        char = line[pos]
        column = pos + 1
        if char == "\r":
            message = "the character '\\r' (U+000D) is not part of the language: a line ends at LF."
            fix = "remove it, or let CR LF end the line."
        else:
            message = (
                f"the character {char!r} (U+{ord(char):04X}) is not part of the language outside a string "
                "or a comment."
            )
            fix = "remove it, or write it inside a string or a comment."
            if char == "µ":
                fix = "the ASCII spelling (µ as u)."
                previous = [item for item in items if item[0] == "token"]
                follow = re.compile(r"[A-Za-z_][A-Za-z0-9_]*").match(line, pos + 1)
                if previous and previous[-1][1] is TokenKind.NUMBER and follow is not None:
                    fix = f"write the micro prefix as u: {previous[-1][2]} u{follow.group(0)}."
        self.errors.append(
            errors.Error(
                code="E102",
                primary=errors.Span(self.file, number, column, column),
                message=message,
                help=fix,
            )
        )

    def _bad_escape(self, number: int, line: str, start: int, escape: int, text: str) -> None:
        """E105: a backslash before a character a string does not know; the help writes the string as it is."""
        written = line[escape:escape + 2]
        offset = escape - start
        corrected = text[:offset] + text[offset + 1:]
        name = "apostrophe" if written[1] == "'" else "character"
        self.errors.append(
            errors.Error(
                code="E105",
                primary=errors.Span(self.file, number, escape + 1, escape + 2),
                message=f'{written} is no escape of a string; a string knows \\" and \\\\.',
                help=f'write the {name} as it is: {corrected}.',
            )
        )

    def _label_check(self, number: int, tokens: list) -> None:
        """E106: a LABEL stands in a tier line alone (G4); anywhere else it is a number joined to a letter."""
        in_tier_line = (
            len(tokens) == 2 and tokens[0][1] is TokenKind.KEYWORD and tokens[0][2] == "tier"
            and tokens[1][1] is TokenKind.LABEL
        )
        for item in tokens:
            _, kind, text, first, last = item
            if kind is not TokenKind.LABEL or in_tier_line:
                continue
            digits = _LABEL_NUMBER.match(text).group(0)
            self.errors.append(
                errors.Error(
                    code="E106",
                    primary=errors.Span(self.file, number, first, last),
                    message=f'"{text}" joins a number to a letter.',
                    help=f"put a space between the number and its unit: {digits} {text[len(digits):]}.",
                )
            )

    def _version(self, number: int, tokens: list, first_span: syntax.Span) -> None:
        """E101 on the first token-bearing line that is not `language N`; E109 when N is not 1 (L1)."""
        if self.version_checked:
            return
        self.version_checked = True
        if not (tokens[0][1] is TokenKind.KEYWORD and tokens[0][2] == "language"):
            self.errors.append(
                errors.Error(
                    code="E101",
                    primary=errors.Span(self.file, number, first_span.start_col, first_span.end_col),
                    message="the program does not state its version.",
                    help='write "language 1" as its first line.',
                )
            )
            return
        if len(tokens) >= 2 and tokens[1][1] is TokenKind.NUMBER and _INTEGER.fullmatch(tokens[1][2]):
            written = tokens[1][2]
            if int(written) != 1:
                self.errors.append(
                    errors.Error(
                        code="E109",
                        primary=errors.Span(self.file, number, tokens[1][3], tokens[1][4]),
                        message=f"this compiler reads version 1, and the program states version {written}.",
                        help='write "language 1", the version this compiler reads.',
                    )
                )

    # ---- indentation (L5) ----------------------------------------------------------------------------------------

    def _indentation(self, number: int, indent: int, first_span: syntax.Span) -> None:
        top = self.stack[-1]
        if indent > top:
            self.stack.append(indent)
            self._emit(TokenKind.INDENT, "", first_span, holds_trivia=False)
        elif indent < top:
            before = tuple(self.stack)
            while self.stack[-1] > indent:
                self.stack.pop()
                self._emit(TokenKind.DEDENT, "", first_span, holds_trivia=False)
            if self.stack[-1] != indent:
                self._mismatch(number, indent, before, first_span)

    def _mismatch(self, number: int, indent: int, before: tuple, span: syntax.Span) -> None:
        """E104: the indent matches no open block. The stack is left at the block below (the recovery of E4)."""
        opened = ", ".join(str(level) for level in before[:-1]) + " and " + str(before[-1])
        if len(before) == 1:
            opened = str(before[0])
        above = min(level for level in before if level > indent)
        below = max(level for level in before if level < indent)
        noun = "space" if indent == 1 else "spaces"
        self.errors.append(
            errors.Error(
                code="E104",
                primary=errors.Span(self.file, number, span.start_col, span.end_col),
                message=f"this line's indent, {indent} {noun}, matches no open block (the blocks open at {opened}).",
                help=(
                    f"indent it to {above} spaces, as the block's first line, or to {below} to close the block."
                ),
            )
        )
