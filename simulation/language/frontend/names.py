"""Sprint B16 of docs/project/plans/language_spec.md (section 12.2): the names of S2 to S8, with E301 to E310.

resolve(tree) reads a parsed program in two passes. The first declares every name the program declares (S4): a
body, a path, a let, a param, a watch's label, an ask's label, and the forces, torques and drives of one body (their
namespace is per body). A name declared twice in the one namespace is E301 at its second declaration; a bare name
that is a unit or a function is E303 or E304 (S2). The second pass checks each reference: a name must be declared
(E305, with the nearest declared name within two edits), of the kind its slot takes (E306), a reading's member must
exist (E307) and its axis must be an axis of the scene (E308). A reading in a model slot (a let, a param, a body's
property) is known only after the run and is E309 (S7); its names are not resolved, so one fault is reported once
(E5). The lets are ordered so that each comes after the lets it uses (S8); a cycle among them is E310.

The result holds the table of declarations, the lets' order and the errors, sorted by span (E3).
"""

from __future__ import annotations

import dataclasses
import functools
from dataclasses import dataclass
from typing import Optional

from simulation.language.frontend import errors, tables
from simulation.language.checker import signatures
from simulation.language.frontend import syntax as S
from simulation.language.checker.expressions import quoted_name
from simulation.language.frontend.syntax import TokenKind as K


# The members of a body (S6): its position's axes (x, y, z of the scene), the vectors x, v and a with an axis after
# them, and the scalars.
AXIS_NAMES = ("x", "y", "z")  # the axes a member may name (S6); the scene's own count is checked by axis_check


@functools.lru_cache(maxsize=1)
def _readings():
    """The readings of S6 from tables/readings.toml (B18b): the members of each owner kind are read from the table."""
    return tables.load_readings()


def _body_members():
    """The body's vector members and its scalar members, read from the table's body rows (S6)."""
    rows = _readings().members("body").values()
    return tuple(r.member for r in rows if r.shape == "vector"), tuple(r.member for r in rows if r.shape == "quantity")
PER_BODY_WORDS = ("force", "torque", "drive")  # S4: one namespace per body for these constructs
LEFT_OUT = "left out"  # the kind of a name whose statement a syntax error left out (E5); its kind is not known
NUMBER_WORDS = {1: "one", 2: "two", 3: "three"}
DEFAULT_AXES = 1  # A1.14: the scene of one axis, x, unless `axes` says otherwise (S36: axes 1)

_SKIP = (S.Token, S.Span, S.Unit, S.Uncertainty, S.Record, S.ValueNoCause)
_WATCH_REWRITE = "name a watch's label: watch landing: Ball.y reaches 0 m, then stop when landing."


@dataclass(frozen=True)
class Declaration:
    """A declared name: its kind (the construct word, or let, param, watch, ask), its span and, for a name of one
    body's namespace, the body that owns it."""

    kind: str
    name: str
    span: S.Span
    owner: Optional[str] = None


@dataclass(frozen=True)
class Resolution:
    """The table of declarations keyed by (owner, name) (owner None for the one namespace), the lets in the order
    of their uses (each after the lets it uses; a cycle's lets last, in source order), and the errors, by span."""

    declarations: dict
    lets: tuple
    errors: tuple
    axes: int = DEFAULT_AXES  # the count of the `axes` line (A1.14), the axes a reading is typed in (S6)


def _children(node):
    """The dataclass nodes under a node, in field order; tokens, spans and the unit and record subtrees are left out."""
    def under(value):
        if isinstance(value, tuple):
            for item in value:
                yield from under(item)
        elif dataclasses.is_dataclass(value) and not isinstance(value, (type, *_SKIP)):
            yield value

    for field in dataclasses.fields(node):
        yield from under(getattr(node, field.name))


def _bare(expr):
    """The name token of an expression that is a single name (no operator, unit, call or reading), else None."""
    if not isinstance(expr, S.Expr) or expr.rest or expr.first.rest:
        return None
    unary = expr.first.first
    if unary.minus is not None or not isinstance(unary.operand, S.Power) or unary.operand.exponent is not None:
        return None
    postfix = unary.operand.base
    primary = postfix.primary
    if postfix.reading.steps or postfix.sample is not None:
        return None
    if primary.name is None or primary.arguments is not None:
        return None
    return primary.name


def _is_bare(token):
    """A bare name is written as its text; a quoted name's token has the quotation marks as well."""
    span = token.span
    return span.start_line == span.end_line and span.end_col - span.start_col + 1 == len(token.text)


def _a(kind: str) -> str:
    """The kind of a declaration with its article: `a let`, `an ask`."""
    return ("an " if kind[:1] in "aeiou" else "a ") + kind


def _hint(expr):
    """The number and unit of the first value in an expression, written together (`1m` for `reaches 1 m`)."""
    if expr is None:
        return "2"
    for node in S.walk(expr, _SKIP):
        if isinstance(node, S.Primary) and node.number is not None:
            text = node.number.text
            if node.unit is not None and node.unit.product is not None:
                text += "".join(power.symbol.text for power in node.unit.product.powers)
            return text
    return "2"


def _text_of(expr, lines):
    """The text of an expression as written, cut from its span in the source lines; None when no source is given."""
    if lines is None or expr is None:
        return None
    span = expr.span
    if span.start_line == span.end_line:
        return lines[span.start_line - 1][span.start_col - 1:span.end_col]
    parts = [lines[span.start_line - 1][span.start_col - 1:]]
    parts.extend(lines[line - 1] for line in range(span.start_line + 1, span.end_line))
    parts.append(lines[span.end_line - 1][:span.end_col])
    return "\n".join(parts)


def _item_name(item) -> Optional[S.Token]:
    """The name an item of a phrase gives: a word, or an expression that is a single name or a quoted name."""
    if item.word is not None:
        return item.word
    if item.expression is None:
        return None
    expr = item.expression
    if not isinstance(expr, S.Expr) or expr.rest or expr.first.rest:
        return None
    unary = expr.first.first
    if unary.minus is not None or not isinstance(unary.operand, S.Power) or unary.operand.exponent is not None:
        return None
    postfix = unary.operand.base
    if postfix.reading.steps or postfix.sample is not None:
        return None
    primary = postfix.primary
    if primary.string is not None and primary.number is None:
        return quoted_name(primary.string)
    return _bare(expr)


def _axes_text(count):
    names = AXIS_NAMES[:count]
    listing = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]
    return f"{NUMBER_WORDS.get(count, str(count))} axes, {listing}"


class _Names:
    """The two passes over one program. A pass is `self.phase`: 1 declares, 2 checks the references."""

    def __init__(self, file, lines, lexicon, constructs):
        self.file = file
        self.lines = lines
        self.lexicon = lexicon
        self.constructs = constructs
        self.phase = 1
        self.axes = DEFAULT_AXES
        self.decls: dict = {}
        self.found: list = []
        self.let_names: list = []  # the lets in source order
        self.edges: dict = {}  # a let -> {the let it uses: the span of that use}, in order
        self.current_let: Optional[str] = None
        self.reported_models: set = set()

    # ---- errors ------------------------------------------------------------------------------------------------

    def report(self, code, span, message, help_text=None, secondary=()):
        if help_text is None:
            help_text = errors.CODES[code]["help"]
        self.found.append(errors.Error(code, span, message, help_text, tuple(secondary)))

    def _nearest(self, name):
        candidates = [n for (owner, n) in self.decls if owner is None]
        close = [(errors.edit_distance(name, c), c) for c in candidates]
        close = [(d, c) for d, c in close if d <= 2]
        return min(close)[1] if close else None

    def undeclared(self, token, kind="body"):
        near = self._nearest(token.text)
        if near is None:
            help_text = f"declare a {kind} {token.text}."
        else:
            help_text = f"declare a {kind} {token.text}, or name one the program declares: {near}."
        if token.text in self.lexicon.units:
            help_text += (f" As a unit, {token.text} ({self.lexicon.units[token.text].name_text}) follows a number: "
                          f"2 {token.text}.")
        self.report("E305", errors.Span.of(self.file, token.span), f"{token.text} is no name this program declares.", help_text)

    def wrong_kind(self, token, decl, expected, message, help_text):
        span = errors.Span.of(self.file, token.span)
        self.report("E306", span, message.format(name=token.text, kind=decl.kind), help_text)

    # ---- declarations (S2, S4) ---------------------------------------------------------------------------------

    def declare(self, kind, token, *, owner=None, hint=None):
        if self.phase != 1:
            return
        self.bare_check(kind, token)
        key = (owner, token.text)
        previous = self.decls.get(key)
        if previous is not None:
            if owner is None:  # a force of one body may repeat (S56); the names of one namespace may not
                help_text = f"give the second {kind} its own label, such as {token.text}_{hint or 2}."
                self.report(
                    "E301", errors.Span.of(self.file, token.span),
                    f"{token.text} is declared twice, as a {previous.kind} at line {previous.span.start_line} and as "
                    f"a {kind} at line {token.span.start_line}.",
                    help_text,
                    [errors.Span.of(self.file, previous.span, "first declared here")],
                )
            return
        self.decls[key] = Declaration(kind, token.text, token.span, owner)
        if owner is None and kind == "let":
            self.let_names.append(token.text)

    def bare_check(self, kind, token):
        if not _is_bare(token):
            return
        name = token.text
        if name in self.lexicon.keywords:
            self.report("E302", errors.Span.of(self.file, token.span),
                        f"{name} is a keyword and cannot name {_a(kind)}.", None)
        elif name in self.lexicon.units and kind in ("let", "param", "watch", "ask"):
            # a system's or a term's name may be a unit's symbol: a unit stands only after a number (rule 3.6)
            self.report("E303", errors.Span.of(self.file, token.span),
                        f"{name} is the symbol of {self.lexicon.units[name].name_text}, a unit, and cannot name "
                        f"a {kind}.",
                        f"choose another name, such as {name}0 or pull; a unit's symbol is reserved in the language.")
        elif name in self.lexicon.functions:
            self.report("E304", errors.Span.of(self.file, token.span),
                        f"{name} is a function and cannot name {_a(kind)}.", None)

    # ---- references (S3, S5, S6) -------------------------------------------------------------------------------

    def lookup(self, token):
        return self.decls.get((None, token.text))

    def ref(self, token, kinds=(), *, message=None, help_text=None):
        """A reference to a declared name of one of the kinds given (S5); any kind when none is given."""
        decl = self.lookup(token)
        if decl is None:
            if self.phase == 2:
                self.undeclared(token, kinds[0] if kinds else "body")
            return None
        if decl.kind == LEFT_OUT:  # its statement's fault is reported already; its kind is not known (E5)
            return decl
        if kinds and decl.kind not in kinds and self.phase == 2:
            wanted = " or ".join(kinds)
            text = message or f"{{name}} is a {{kind}}, and a {wanted} is wanted here."
            self.wrong_kind(token, decl, wanted, text, help_text or f"name a {wanted} the program declares.")
        return decl

    def name_use(self, token):
        """A name in an expression (S3): it may be used above its declaration; a let it uses is an edge (S8)."""
        if token.text in getattr(self, "bound_names", ()):  # A10.45: an integral's variable, inside its integrand
            return
        decl = self.ref(token)
        if decl is not None and decl.kind == "let" and self.current_let is not None and self.phase == 2:
            self.edges.setdefault(self.current_let, {}).setdefault(token.text, token.span)

    def reading(self, head, steps):
        """A reading `head.member...` or `head[k].member` (S6), outside a model slot."""
        if self.phase != 2 or not steps:  # a bare name (a body in `meets`) reads nothing (B23's corpus run found the crash)
            return
        decl = self.lookup(head)
        if decl is None:
            self.undeclared(head)
            return
        if decl.kind == LEFT_OUT:
            return
        if decl.kind == self.body_kind():
            self.body_members(head, steps)
        elif decl.kind == "watch":
            self.event_members(head, steps)
        elif decl.kind == "field":  # annex C: a field's readings of the run
            if steps[0].text not in _readings().members("field") or len(steps) > 1:
                self.report("E307", errors.Span.of(self.file, steps[0].span),
                            f"{head.text} is a field, and a field has no member {steps[0].text}.",
                            "the members of a field: " + ", ".join(_readings().members("field")) + ".")
        elif decl.kind == "variable":  # annex C: a variable's readings of the run
            if steps[0].text not in _readings().members("variable") or len(steps) > 1:
                self.report("E307", errors.Span.of(self.file, steps[0].span),
                            f"{head.text} is a variable, and a variable has no member {steps[0].text} in a question.",
                            "the members of a variable: " + ", ".join(_readings().members("variable")) + ".")
        else:
            self.wrong_kind(head, decl, "body", "{name} is a {kind}, and a reading begins at a body or a watch's label.",
                            "read a body, such as Ball.y, or a watch's label, such as swing[2].time.")

    def body_kind(self):
        return "body"

    def axis_check(self, head, token):
        if token.text in AXIS_NAMES[:self.axes]:
            return
        span = errors.Span.of(self.file, token.span)
        last = AXIS_NAMES[self.axes - 1]
        self.report(
            "E308", span,
            f"{token.text} is no axis of this scene, which has {_axes_text(self.axes)} (A1.14).",
            f"watch {head.text}.{last}, or give the scene {NUMBER_WORDS.get(self.axes + 1, self.axes + 1)} axes.",
        )

    def body_members(self, head, steps):
        vector_members, scalar_members = _body_members()
        first = steps[0]
        if first.kind is K.NUMBER:
            self.report("E307", errors.Span.of(self.file, first.span),
                        f"{head.text} is a body, and a body has no index [{first.text}].", self.body_help())
            return
        name = first.text
        if name in vector_members and len(steps) > 1:
            if steps[1].kind is K.NAME:
                self.axis_check(head, steps[1])
            return
        if name in AXIS_NAMES:
            self.axis_check(head, first)
            return
        if name in scalar_members or name in vector_members:
            return
        if name == "theta" and len(steps) == 1:  # A1: the angle of an action world's particle held by a rod
            return  # (Bob.theta); on a Scene body the run refuses it, E801, as a coordinate it does not hold
        self.report("E307", errors.Span.of(self.file, first.span),
                    f"{head.text} is a body, and a body has no member {name}.", self.body_help())

    def body_help(self):
        return "the members of a body: x, y, z, v and a (each with an axis), mass, charge, proper_time, lifetime."

    def event_members(self, head, steps):
        first = steps[0]
        if first.kind is K.NUMBER or first.text in _readings().members("event"):
            return
        self.report("E307", errors.Span.of(self.file, first.span),
                    f"{head.text} is a watch's event, and an event has no member {first.text}.",
                    "the members of an event: time, and an index [k].")

    # ---- expressions (S3, S7) ----------------------------------------------------------------------------------

    def expr(self, node, model=None):
        """Walks an expression. `model` is None outside a model slot, else (the slot's word, the declared name, the
        value's expression), and a reading in it is E309 (S7)."""
        if node is None:
            return
        if isinstance(node, S.Postfix):
            self.postfix(node, model)
        elif isinstance(node, S.Primary):
            self.primary(node, model)
        else:
            for child in _children(node):
                self.expr(child, model)

    def postfix(self, node, model):
        head = node.primary.name if (node.primary.name is not None and node.primary.arguments is None) else None
        if node.reading.steps and head is not None:
            if model is not None:
                self.model_reading(node, head, model)
                return
            self.reading(head, node.reading.steps)
        else:
            self.expr(node.primary, model)
        if node.sample is not None and node.sample.moment is not None:
            moment = node.sample.moment
            if moment.event is not None:
                self.ref(moment.event, ("watch",), message="{name} is a {kind}, and a moment names a watch's label.",
                         help_text="name a watch's label, such as landing.")
            self.expr(moment.primary, model)

    def model_reading(self, node, head, model):
        if self.phase != 2:
            return
        steps = node.reading.steps
        text = head.text + "".join(f"[{s.text}]" if s.kind is K.NUMBER else f".{s.text}" for s in steps)
        if id(model) in self.reported_models:  # one fault per model value (E5): its first reading is reported
            return
        self.reported_models.add(id(model))
        slot, name, value = model
        help_text = "ask for it in an ask statement."
        value_text = _text_of(value, self.lines)
        if name is not None and value_text is not None:
            help_text = f"ask for it: ask {name} = {value_text}."
        self.report("E309", errors.Span.of(self.file, node.span),
                    f"{text} is known after the run, and a {slot} holds a value fixed before it.", help_text)

    def primary(self, node, model):
        if node.name is not None and node.arguments is None:
            self.name_use(node.name)
            return
        if node.name is not None:
            self.call(node, model)
            return
        for item in node.items:
            self.expr(item, model)

    def call(self, node, model):
        items = node.arguments.items
        bound = (node.name.text == "integral" and len(items) == 4) or \
            (node.name.text == "sum" and len(items) in (3, 4))
        if bound and items[1].expression is not None \
                and _bare(items[1].expression) is not None:  # A10.45, A10.46: F, x, A[, B], x bound inside F
            for index in range(2, len(items)):
                if items[index].expression is not None:
                    self.expr(items[index].expression, model)
            self.bound = getattr(self, "bound_names", ()) + (_bare(items[1].expression).text,)
            try:
                if items[0].expression is not None:
                    self.expr(items[0].expression, model)
            finally:
                self.bound_names = self.bound_names[:-1]
            return
        fn = self.lexicon.functions.get(node.name.text)
        if fn is None:
            decl = self.lookup(node.name)
            if decl is None:
                if self.phase == 2:
                    self.undeclared(node.name, "body")
            else:
                self.ref(node.name, ("function",), message="{name} is a {kind}, and a call takes a function.",
                         help_text="call a function of the language, such as sqrt.")
        for index, arg in enumerate(node.arguments.items):
            wanted = fn.args[index].type if fn is not None and index < len(fn.args) else ""
            if arg.expression is not None:
                if wanted.startswith("word") and _bare(arg.expression) is not None:
                    continue  # a word of the function's list, checked by B18a
                self.expr(arg.expression, model)
            if arg.assigned is not None:
                self.expr(arg.assigned, model)

    # ---- the statements (S4 to S8) -----------------------------------------------------------------------------

    def items(self, tree):
        body = tree.body
        header = getattr(body, "header", None)
        if header is not None and header.annotations is not None:
            yield from header.annotations.constructs
        yield from body.statements

    def axes_count(self, tree):
        for item in self.items(tree):
            if isinstance(item, S.Statement):
                item = item.alternative
            if isinstance(item, S.Construct) and item.word.text == "axes" and item.phrase.items:
                value = item.phrase.items[0].expression
                for node in S.walk(value, _SKIP) if value is not None else ():
                    if isinstance(node, S.Primary) and node.number is not None:
                        if node.number.text.isdigit():
                            self.axes = int(node.number.text)
                        break

    def item(self, node):
        if isinstance(node, S.Construct):
            self.construct(node)
            return
        alt = node.alternative
        if isinstance(alt, S.Construct):
            self.construct(alt)
        elif isinstance(alt, S.Let):
            self.let(alt)
        elif isinstance(alt, S.Param):
            self.param(alt)
        elif isinstance(alt, S.Include):
            for binding in alt.bindings:
                self.expr(binding.value, ("param", None, None))
        elif isinstance(alt, S.Bend):
            for phrase_item in alt.phrase.items:
                self.expr(phrase_item.expression)
        elif isinstance(alt, S.Watch):
            self.watch(alt)
        elif isinstance(alt, S.Stop):
            self.stop(alt)
        elif isinstance(alt, S.Ask):
            self.ask(alt)
        elif isinstance(alt, S.Evidence):
            self.expr(alt.prediction)
        elif isinstance(alt, S.Compare):
            self.expr(alt.left)
            self.expr(alt.right)
        elif isinstance(alt, S.ModelError):
            self.expr(alt.value)
        elif isinstance(alt, S.Shot):
            self.expr(alt.start)
            self.expr(alt.end)
        elif isinstance(alt, (S.Caption, S.Still)):
            self.expr(alt.at)

    def let(self, alt):
        if self.phase == 1:
            self.declare("let", alt.name)
            return
        name = alt.name.text
        if name in getattr(self, "action_lets", {}):  # A6.8: a term of the action; action.py resolves its names
            return
        self.current_let = name
        self.expr(alt.value, ("let", name, alt.value))
        self.current_let = None

    def param(self, alt):
        self.declare("param", alt.name)
        if self.phase == 2:
            for value in (alt.value, alt.low, alt.high):
                self.expr(value, ("param", alt.name.text, alt.value))

    def watch(self, alt):
        if alt.rest is not None and alt.rest.target is not None:
            self.declare("watch", alt.head, hint=_hint(alt.rest.condition.expr if alt.rest.condition else None))
        if self.phase != 2:
            return
        if alt.rest is None:
            head, steps, condition = alt.head, alt.reading.steps, alt.condition
        elif alt.rest.target is None:
            head, steps, condition = alt.head, alt.rest.reading.steps, alt.rest.condition
        else:
            head, steps, condition = alt.rest.target.name, alt.rest.reading.steps, alt.rest.condition
        self.reading(head, steps)
        if condition is None:
            return
        self.expr(condition.expr)
        if condition.target is not None:
            self.ref(condition.target.name, ("body",))
        if condition.on is not None and condition.on.text not in AXIS_NAMES[:self.axes]:
            self.axis_check(condition.target.name if condition.target else head, condition.on)

    def stop(self, alt):
        if alt.when is not None and self.phase == 2:
            self.ref(alt.when, ("watch",), message="stop when waits for a watch, and {name} is a {kind}.",
                     help_text=_WATCH_REWRITE)
        self.expr(alt.at)

    def ask(self, alt):
        body = alt.body
        if body.assigned is not None and body.name is not None:
            self.declare("ask", body.name)
        if self.phase != 2:
            return
        if body.assigned is None and body.name is not None:
            self.ref(body.name)
        self.expr(body.assigned)
        self.expr(body.expression)

    def construct(self, node, owner_row=None):
        word = node.word.text
        row = self.constructs.top.get(word)
        if word in ("zoom", "link") and owner_row is None:  # the header's view lines (rule 6.7.2): bodies
            self.view_line(node, word)
            return
        if row is None:
            if word in PER_BODY_WORDS:
                self.per_body(node)
            return
        match = signatures._match_forms(row, node.phrase.items)
        if match is not None:
            body = self.body_of(row, match[1])
            for bound in match[1]:
                self.bound(row, bound.name, bound.items, row.word, body=body)
        if node.block is not None:
            for child in node.block.constructs:
                self.property(row, child)

    def view_line(self, node, word):
        """`zoom A B ...` and `link A B [C D ...]` (rule 6.7.2): each name a declared body; a link's names in pairs."""
        if self.phase != 2:
            return
        tokens = [_item_name(item) for item in node.phrase.items]
        if not tokens or any(token is None for token in tokens) or (word == "link" and len(tokens) % 2):
            self.report("E413", errors.Span.of(self.file, node.word.span),
                        f"{word} takes the names of bodies" + (", two to a line" if word == "link" else "") + ".",
                        "zoom Earth Mars" if word == "zoom" else "link Earth Mars")
            return
        for token in tokens:
            self.ref(token, ("body",))

    @staticmethod
    def body_of(row, bounds):
        """The names of the bodies a construct's `ref body` slots name (K4: a force's name is per body; a pair's is in the
        namespace of each of its two bodies, as the Scene keeps it, A2.18), as a tuple of tokens."""
        found = []
        per_owner = str(row.slots.get("name", {}).get("type", "")).endswith(" per owner")  # decision A11.2
        for bound in bounds:
            kind = row.slots.get(bound.name, {}).get("type", "")
            if (kind == "ref body" or (per_owner and kind.startswith("ref "))) and bound.items:
                token = _item_name(bound.items[0])
                if token is not None:
                    found.append(token)
        return tuple(found)

    def bound(self, row, name, items, kind_word, body=None):
        slot = row.slots.get(name, {})
        slot_type = slot.get("type", "")
        for item in items:
            if item.connective is not None:
                continue
            if name == "name" and (slot_type in ("text", "name") or slot_type.startswith("name ")):
                token = _item_name(item)
                if token is not None:  # S4, D10: a name "per body" (a force's) is in its body's namespace
                    per_body = slot_type.endswith((" per body", " per owner")) and bool(body)
                    # K9: a static body is a body where one is wanted (row.declares)
                    for owner in (body if per_body else (None,)):
                        self.declare(row.declares or row.word, token, owner=owner.text if owner is not None else None)
                continue
            if slot_type.startswith(("word:", "word pair:")):  # K13: a word pair's words are words and declare no name
                continue
            if slot_type == "text":  # A8.5: a text slot other than the name (a surface) is a word, and names nothing
                continue
            if slot_type == "expression":  # the action's rows: their names are resolved by action.py (E230 to E237)
                continue
            if slot_type.startswith("ref "):
                token = _item_name(item)
                if token is not None:
                    self.ref(token, (slot_type[4:],))
                continue
            if item.expression is not None:
                self.expr(item.expression, (kind_word, None, None))
            elif item.word is not None and self.phase == 2:
                self.ref(item.word)

    def property(self, owner_row, child):
        word = child.word.text
        prop = self.constructs.properties.get((owner_row.word, word))
        if prop is not None:
            match = signatures._match_forms(prop, child.phrase.items)
            if match is not None:
                for bound in match[1]:
                    self.bound(prop, bound.name, bound.items, owner_row.word)
            if child.block is not None:
                for grandchild in child.block.constructs:
                    self.property(prop, grandchild)
            return
        if word in owner_row.slots:
            self.bound(owner_row, word, child.phrase.items, owner_row.word)

    def per_body(self, node):
        items = node.phrase.items
        if len(items) < 3 or items[0].word is None or signatures._text_of(items[1]) != "on":
            return
        name = items[0].word
        owner = _item_name(items[2])
        if owner is None:
            return
        self.declare(node.word.text, name, owner=owner.text, hint=None)
        if self.phase == 2:
            self.ref(owner, ("body",))
            for item in items[3:]:
                if item.expression is not None:
                    self.expr(item.expression)

    # ---- the order of the lets (S8, E310) -----------------------------------------------------------------------

    def order_lets(self):
        order: list = []
        cyclic: list = []
        state: dict = {}
        stack: list = []

        def report_cycle(cycle):
            members = list(cycle)
            if len(members) == 1:
                message = f"the let {members[0]} is defined through itself: {members[0]} uses {members[0]}."
                help_text = f"give {members[0]} a value that uses no let of its own name."
            else:
                pairs = ", ".join(f"{a} uses {b}" for a, b in zip(members, members[1:] + members[:1]))
                listing = ", ".join(members[:-1]) + " and " + members[-1] if len(members) > 2 \
                    else " and ".join(members)
                message = f"the lets {listing} are defined through each other: {pairs}."
                help_text = "give one of them a value that uses " + ("neither." if len(members) == 2 else "none of them.")
            span = self.edges[members[0]][members[1] if len(members) > 1 else members[0]]
            self.report("E310", errors.Span.of(self.file, span), message, help_text)

        def visit(name):
            state[name] = 1
            stack.append(name)
            for target in list(self.edges.get(name, {})):
                if state.get(target) == 1:
                    cycle = stack[stack.index(target):]
                    if not any(member in cyclic for member in cycle):
                        report_cycle(cycle)
                        cyclic.extend(cycle)
                elif state.get(target) is None:
                    visit(target)
            stack.pop()
            state[name] = 2
            if name not in cyclic:
                order.append(name)

        for name in self.let_names:
            if state.get(name) is None:
                visit(name)
        ordered = [n for n in order if n not in cyclic]
        ordered.extend(n for n in self.let_names if n in cyclic)
        return tuple(ordered)


ACTION_ROW_WORDS = ("theory", "particle", "anchor", "coordinate", "constraint", "potential", "lagrangian",
                    "hamiltonian", "dissipation", "subsystem", "grid", "field", "density", "variable", "equation",
                    "euclidean", "gauge")  # the action's own rows (action.ACTION_WORDS)
_WORLD_NAMES = ("particle", "anchor", "coordinate", "field", "variable", "gauge")


def action_lets(tree) -> dict:
    """{name: its Let}: the lets of a world of the action's rows whose value names t, a particle, an anchor or a
    coordinate, at once or through another such let. Each is a term of the action and holds no number: the checker leaves
    its names and its value to action.py, which compiles it where a row names it (decision A6.8)."""
    statements = tree.body.statements if tree is not None and tree.body is not None else ()
    constructs = [s.alternative for s in statements if isinstance(s.alternative, S.Construct)]
    if not any(c.word.text in ACTION_ROW_WORDS for c in constructs):
        return {}
    world = {"t"}
    for c in constructs:
        if c.word.text in _WORLD_NAMES and c.phrase is not None:
            first = next((i for i in c.phrase.items if i.word is not None or i.expression is not None), None)
            if first is not None and first.word is not None:
                world.add(first.word.text)
    lets = {s.alternative.name.text: s.alternative for s in statements if isinstance(s.alternative, S.Let)}
    found = {}
    changed = True
    while changed:
        changed = False
        for name, let in lets.items():
            if name in found:
                continue
            used = {p.name.text for p in S.walk(let.value)
                    if isinstance(p, S.Primary) and p.name is not None and p.arguments is None}
            if used & (world | set(found)):
                found[name] = let
                changed = True
    return found


def resolve(tree, *, file="program.scene", source=None, lexicon=None, constructs=None, declared=()):
    """The names of a parsed program (the tree of parser.parse_program): the declarations, the lets' order and the
    errors. `source` is the program's text, read for the value a let's E309 help quotes; the tables are read from
    simulation/language/tables by default. `declared` is ParsedProgram.declared: the name tokens of the
    statements a syntax error left out (E5), which count as declared, so a later use of them is no E305."""
    lexicon = lexicon if lexicon is not None else tables.load()
    constructs = constructs if constructs is not None else tables.load_constructs()
    lines = source.split("\n") if source is not None else None
    names = _Names(file, lines, lexicon, constructs)
    names.axes_count(tree)
    names.phase = 1
    for node in names.items(tree):
        names.item(node)
    for token in declared:
        if (None, token.text) not in names.decls:
            names.decls[(None, token.text)] = Declaration(LEFT_OUT, token.text, token.span)
    names.phase = 2
    names.action_lets = action_lets(tree)
    for node in names.items(tree):
        names.item(node)
    lets = names.order_lets()
    return Resolution(
        declarations=dict(names.decls),
        lets=lets,
        errors=tuple(sorted(names.found, key=errors.sort_key)),
        axes=names.axes,
    )
