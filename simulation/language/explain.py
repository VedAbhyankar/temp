"""Sprint B27 of docs/project/plans/language_spec.md (section 12.2): `explain FILE` reads a checked program back in sentences (T4).

explain(text, file) gives an Explanation: one sentence a line, each opened by its line's number (rule 1); a construct's
sentence is its row's `say` with the slots filled from the program's values as the author wrote them (rule 2, K3), a
property's sentence is its row's `slot_say` (T4.3, I6); the language's own statements are written here, one sentence
each. After the lines come the defaults (S35), the questions the run is asked, and the tier the program stands on
(rule 4). A program with an error is not explained: explain gives None, and the caller prints the errors (rule 5).

Each value is read from the checked form (its causes and ranges, I4): a unit other than the coherent SI unit of its
dimension adds the SI value (K4), a range other than the value alone adds its radius, and the value alone and exact is
called exact. Standard library and the sibling modules of simulation/language only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from simulation.language import form as F
from simulation.language import numbers, parser, pipeline, syntax as S, tables


@dataclass(frozen=True)
class Line:
    """One line of the program that holds a statement, a property or an annotation: its number and its sentence."""

    number: int
    sentence: str


@dataclass(frozen=True)
class Explanation:
    """The explanation of a checked program: the sentences a line, the defaults, the questions and the tier."""

    file: str
    lines: tuple
    defaults: tuple  # sentences (S35), each with its assumption
    questions: tuple  # sentences, one a question the run is asked (W6 to W10)
    tier: str  # the tier paragraph (T4.4)


def explain(text: str, *, file: str, folder=None):
    """The Explanation of a checked program, or None where the program holds an error or does not lower (T4.5).

    The reason a program does not lower is the checked record's `lowering` text; the caller prints it."""
    checked = pipeline.check(text, file=file, folder=folder)
    if checked.errors or checked.form is None:
        return None, checked
    parsed = parser.parse_program(text, path=file)
    if parsed.tree is None:
        return None, checked
    return _Explainer(text, file, checked.form, tables.load_constructs()).explain(parsed.tree), checked


# ---- values as the author wrote them (K3, K4) -------------------------------------------------------------------------

_SCALAR = re.compile(r"^\s*[-+]?[0-9][0-9.eE+-]*\s*")


def _si_value(value: F.QuantityValue) -> str:
    return repr(value.value)


def _coherent(value: F.QuantityValue) -> str:
    """The coherent SI unit of a quantity's dimension (K4), read from the form's exponents (length, time, mass,
    temperature, current)."""
    length, time, mass, temperature, current = value.dimension
    dimension = _dimension(length, time, mass, temperature, current)
    return numbers.coherent_unit(dimension, angle=value.angle)


def _dimension(length, time, mass, temperature, current):
    from mathematics.quantity import Dimension

    return Dimension(length=length, time=time, mass=mass, temperature=temperature, current=current)


_UNCERTAIN = re.compile(r"\+-|\((?!exactly\))")


def _exact(cause, value: F.QuantityValue) -> bool:
    """Exact (T4.2): a written value with no uncertainty of its own (its decimal is exact, K3), or a value whose ends are
    the value alone. A written value with `+-` or a parenthesised range is not exact."""
    if cause is not None:
        return _UNCERTAIN.search(cause) is None
    return value.lower == value.value == value.upper


def _plain(token) -> str:
    """A token's text without the quotes of a string (S2)."""
    return token.text.strip('"')


def _render(arg: F.Argument) -> str:
    """A slot's value as the sentence writes it: its cause, then the SI value where the unit is not coherent, then its
    range: a radius, or `exact` for the value alone (T4.2)."""
    value = arg.value
    if isinstance(value, F.QuantityValue):
        cause = arg.cause if arg.cause is not None else _si_value(value)
        unit = _coherent(value)
        exact = _exact(arg.cause, value)
        text = cause
        if not _is_coherent(cause, unit):
            text += f", which is {_si_value(value)} {unit}"
        if not exact:
            radius = max(value.value - value.lower, value.upper - value.value)
            text += f" with radius {repr(radius)} {unit}"
        else:
            text += ", exact"
        return text
    if arg.cause is not None:
        return arg.cause
    if isinstance(value, F.Text):
        return value.text
    if isinstance(value, F.Count):
        return str(value.n)
    if isinstance(value, F.Switch):
        return "on" if value.on else "off"
    if isinstance(value, F.Word):
        return value.word
    if isinstance(value, F.Reference):
        return value.name
    return str(value)


_UNIT_OF_CAUSE = re.compile(r"^\s*[-+]?[0-9.][0-9.eE+-]*\s*([^+(]*)")


def _is_coherent(cause: str, unit: str) -> bool:
    """Whether the cause's unit, the words after its number, is the coherent unit (K4); a cause with no unit is coherent
    only where the dimension is none."""
    match = _UNIT_OF_CAUSE.match(cause)
    if match is None:
        return True  # an expression, such as -surface_pull(earth): its unit is the dimension's (K4)
    written = match.group(1).strip()
    return written == unit or (written == "" and unit in ("", "1"))


def _sentence(text: str) -> str:
    """A sentence: its first letter capital and a full stop at its end (T4.1)."""
    text = text.strip()
    if not text:
        return text
    text = text[0].upper() + text[1:]
    return text if text.endswith(".") else text + "."


def _fill(template: str, values: dict) -> Optional[str]:
    """A template with its slots filled (I6): an optional part in brackets stays only where its slots are given. A
    slot the template names and the values lack gives None."""

    def optional(match):
        inner = match.group(1)
        names = re.findall(r"\{(\w+)\}", inner)
        if all(name in values for name in names):
            return inner
        return ""

    text = re.sub(r"\[([^\[\]]*)\]", optional, template)
    missing = []

    def hole(match):
        name = match.group(1)
        if name not in values:
            missing.append(name)
            return match.group(0)
        return values[name]

    text = re.sub(r"\{(\w+)\}", hole, text)
    return None if missing else text


class _Explainer:
    def __init__(self, text: str, file: str, form: F.Form, table):
        self.lines = text.split("\n")
        self.file = file
        self.form = form
        self.table = table

    # -- source text, from the tree's spans -----------------------------------------------------------------------

    def src(self, node_span: S.Span) -> str:
        if node_span.start_line == node_span.end_line:
            return self.lines[node_span.start_line - 1][node_span.start_col - 1:node_span.end_col]
        first = self.lines[node_span.start_line - 1][node_span.start_col - 1:]
        middle = self.lines[node_span.start_line:node_span.end_line - 1]
        last = self.lines[node_span.end_line - 1][:node_span.end_col]
        return " ".join([first, *middle, last]).strip()

    # -- the program's lines ----------------------------------------------------------------------------------------

    def explain(self, tree: S.File) -> Explanation:
        body = tree.body
        out: list = []
        header = getattr(body, "header", None)
        if header is not None:
            out.append(Line(header.title.span.start_line, f'The scene is called "{_plain(header.title)}".'))
            for construct in (header.annotations.constructs if header.annotations else ()):
                out.extend(self.annotation(construct))
        for statement in body.statements:
            out.extend(self.statement(statement))
        out.sort(key=lambda line: line.number)
        return Explanation(
            file=self.file,
            lines=tuple(out),
            defaults=tuple(f"{d.sentence} ({d.assumption})" for d in self.form.defaults),
            questions=tuple(self.question_sentences(body)),
            tier=self.tier_paragraph(),
        )

    def tier_paragraph(self) -> str:
        tier = self.form.tier
        if tier.stated is not None:
            return f"The scene stands on Tier {tier.stated}, as stated; each construct it holds needs Tier {tier.needed}."
        return f"The scene stands on Tier {tier.needed}, which the constructs it holds need; the program states no tier."

    def question_sentences(self, body) -> list:
        out = []
        for statement in body.statements:
            if isinstance(statement.alternative, S.Ask):
                out.append(f"The run is asked for {self.ask_text(statement.alternative)}.")
        return out

    def statement(self, statement: S.Statement) -> list:
        node = statement.alternative
        line = node.span.start_line
        if isinstance(node, S.Construct):
            return self.construct(node)
        return [Line(line, _sentence(self.sentence(node)))]

    def sentence(self, node) -> str:
        """The sentence of a language statement (T4.3), written here."""
        if isinstance(node, S.Tier):
            return f"The scene stands on Tier {node.label.text}."
        if isinstance(node, S.Let):
            return f"{node.name.text} stands for {self.src(node.value.span)}."
        if isinstance(node, S.Param):
            label = f", labelled {node.label.text}" if node.label else ""
            return (f"{node.name.text} is a parameter, {self.src(node.value.span)}, "
                    f"from {self.src(node.low.span)} to {self.src(node.high.span)}{label}.")
        if isinstance(node, S.Sweep):
            return f"{node.name.text} is swept from {self.src(node.first.span)} over the run's members."
        if isinstance(node, S.Include):
            return f"The scene includes {node.name.text}."
        if isinstance(node, S.Bend):
            return f"The scene bends {node.assumption.text}: {self.src(node.phrase.span)}."
        if isinstance(node, S.ModelError):
            return (f"The model error of \"{_plain(node.label)}\" is {self.src(node.value.span)}, "
                    f"by \"{_plain(node.method)}\" from \"{_plain(node.source)}\".")
        if isinstance(node, S.Laws):
            return "The run checks the laws " + ", ".join(name.text for name in node.names) + "."
        if isinstance(node, S.Watch):
            return self.watch_sentence(node)
        if isinstance(node, S.Stop):
            if node.when is not None:
                return f"The run stops when {self.src(node.when.span)} fires."
            return f"The run stops at {self.src(node.at.span)}."
        if isinstance(node, S.Ask):
            return f"The run is asked for {self.ask_text(node)}."
        if isinstance(node, S.Evidence):
            return (f"The theory {node.theory.text} is set against the dataset {node.record.key.text}, "
                    f"by its prediction {self.src(node.prediction.span)}.")
        if isinstance(node, S.Compare):
            return f"The run compares {self.src(node.left.span)} with {self.src(node.right.span)}."
        if isinstance(node, S.Find):
            return (f"The run searches {node.name.text} for {self.src(node.quantity.span)} equal to "
                    f"{self.src(node.target.span)}, within {self.src(node.tolerance.span)}.")
        if isinstance(node, S.Film):
            parts = ([f"{node.fps.text} frames a second"] if node.fps else []) + (
                [f"{node.width.text} by {node.height.text} pixels"] if node.width else [])
            return "The film is made at " + " and ".join(parts) + "." if parts else "The film is made at its defaults."
        if isinstance(node, S.Shot):
            return (f"A shot of the layout {node.layout.text} runs the clock from {self.src(node.start.span)} to "
                    f"{self.src(node.end.span)} in {node.seconds.text} seconds of film.")
        if isinstance(node, S.Caption):
            return f"The film says {node.text.text} from {self.src(node.at.span)} of its time."
        if isinstance(node, S.Still):
            return f"The film saves a still at {self.src(node.at.span)} of its time."
        raise TypeError(f"no sentence for {type(node).__name__} (B27)")

    def watch_sentence(self, node: S.Watch) -> str:
        text = self.src(node.span)
        condition = text.split(":", 1)[1] if ":" in text else text.split(None, 1)[-1]
        return f"A watch named {node.head.text} fires when {condition.strip()}."

    def ask_text(self, node: S.Ask) -> str:
        """The question as the author wrote it, without its keyword (W6): `landing = w1.time`."""
        return re.sub(r"^ask\s+", "", self.src(node.span).strip())

    # -- constructs -------------------------------------------------------------------------------------------------

    def construct(self, node: S.Construct) -> list:
        word = node.word.text
        row = self.table.top.get(word)
        if row is None:
            return [Line(node.span.start_line, f"{word} is a construct of no row (B27).")]
        calls = [call for call in self.form.calls if call.word == word and _line_of(call.span) == node.span.start_line]
        values = self.values_of(row, calls, node.span.start_line)
        self.phrase_values(row, node, values)
        sentence = _fill(row.say or "", values) if row.say else None
        if sentence is None:
            sentence = f"{word} is stated, with no sentence in its row."
        out = [Line(node.span.start_line, _sentence(sentence))]
        if node.block is not None:
            for child in node.block.constructs:
                out.extend(self.property(row, child, calls, values.get("name", "")))
        return out

    def phrase_values(self, row, node: S.Construct, values: dict) -> None:
        """A slot no Scene call gives (the axes of one axis, which makes no call, W3) takes its phrase's expression as
        the author wrote it, in the order of the form's holes."""
        holes = re.findall(r"<(\w+)>", row.forms[0])
        expressions = [item.expression for item in node.phrase.items if item.expression is not None]
        free = [hole for hole in holes if hole not in values]
        for hole, expression in zip(free, expressions):
            values[hole] = self.src(expression.span)

    def property(self, row, child: S.Construct, calls, owner: str) -> list:
        """A property's sentence: a property row's `say` (a kind's word, read from its phrase), else the owner's
        `slot_say`; a property's own block is read in turn (the path's kind holds its quantities, W3)."""
        word = child.word.text
        line = child.span.start_line
        out = []
        kind_row = self.table.properties.get((row.word, word))
        values = self.values_of(row, calls, line, only_line=line)
        values["owner"] = owner
        if child.phrase is not None:  # a path's quantities are inside the built path (no call argument): the phrase
            values.setdefault(word, self.src(child.phrase.span).strip())
        if kind_row is not None and kind_row.say is not None:
            self.phrase_values(kind_row, child, values)
            sentence = _fill(kind_row.say, values)
        elif word in row.slot_say:
            sentence = _fill(row.slot_say[word], values)
        else:
            sentence = None
        if sentence is None:
            sentence = f"{word} is stated, with no sentence in its row"
        out.append(Line(line, _sentence(sentence)))
        if child.block is not None:
            for grandchild in child.block.constructs:
                out.extend(self.property(row, grandchild, calls, owner))
        return out

    def values_of(self, row, calls, line: int, only_line: Optional[int] = None) -> dict:
        """The slots' sentences: each slot's argument of the row's calls, rendered as its author wrote it (K3)."""
        slot_param = {}
        for call in row.calls:
            for param, source in call.get("args", {}).items():
                if source in row.slots:
                    slot_param.setdefault(source, param)
            for param, source in call.get("build_args", {}).items():
                if source in row.slots:
                    slot_param.setdefault(source, param)
        values = {}
        for slot, param in slot_param.items():
            for call in calls:
                arg = call.args.get(param)
                if arg is None or arg.default is not None:
                    continue
                if only_line is not None and (arg.span is None or _line_of(arg.span) != only_line):
                    continue
                values[slot] = _render(arg)
                break
        return values

    def annotation(self, construct: S.Construct) -> list:
        return [Line(construct.span.start_line, f"The scene's {construct.word.text} annotation is stated.")]


def _line_of(span: str) -> int:
    """The line of a span written FILE:LINE:FIRST-LAST (the form's text), or of a span in the text."""
    parts = span.rsplit(":", 2)
    return int(parts[-2]) if len(parts) == 3 else 0
