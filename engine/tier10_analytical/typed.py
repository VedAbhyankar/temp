"""A Lagrangian typed as text: T and U read by a parser of arithmetic, with no eval.

The grammar, by recursive descent (each rule one function below):

    sum     = product (("+" | "-") product)*
    product = power (("*" | "/") power)*
    power   = unary ("^" whole)?          a whole exponent, by repeated products
    unary   = "-" unary | atom
    atom    = number | name | function "(" sum ")" | "(" sum ")"

A name is a coordinate, a coordinate's rate written name_dot, a parameter, or t; the
functions are sin, cos, sqrt, exp and log, the engine's own (engine.tier10_analytical
.numbers), which carry dual numbers and ranges (A10.2). A number is a plain dimensionless
figure, read as written. The text becomes a tree once; evaluating the tree at a state is
the same arithmetic the catalogue's entries do, in either the proven or the float run.

Nothing is executed as Python: a character outside the grammar, an unknown name or a
function the list lacks is refused with the place it was found.

Derivation: docs/tier_notes/tier10.md, "A Lagrangian typed in the sandbox".
"""

import re

from engine.tier10_analytical import numbers
from engine.tier10_analytical.lagrangian import LagrangianSystem

FUNCTIONS = {"sin": numbers.sin, "cos": numbers.cos, "sqrt": numbers.sqrt,
             "exp": numbers.exp, "log": numbers.log}  # fmt: skip
TOKEN = re.compile(r"\s*(?:(\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+(?:[eE][-+]?\d+)?)|([A-Za-z_]\w*)|(.))")
MAX_POWER = 16  # the largest whole exponent "^" takes


class TypedError(ValueError):
    """A typed expression the grammar refuses, with where."""


def tokens(text):
    """The text as (kind, value, place) tokens: "number", "name" or "symbol"."""
    found, place, text = [], 0, text.rstrip()
    while place < len(text):
        match = TOKEN.match(text, place)
        number, name, symbol = match.groups()
        start = match.start(match.lastindex)
        if number is not None:
            found.append(("number", float(number), start))
        elif name is not None:
            found.append(("name", name, start))
        elif symbol in "+-*/^()":
            found.append(("symbol", symbol, start))
        else:
            raise TypedError(f"{symbol!r} at {start} is no part of the grammar")
        place = match.end()
    return found


class _Reader:
    def __init__(self, text, names):
        self.text, self.names = text, set(names)
        self.items, self.at = tokens(text), 0

    def peek(self, value=None):
        if self.at >= len(self.items):
            return None
        kind, found, _ = self.items[self.at]
        if value is None or (kind == "symbol" and found == value):
            return self.items[self.at]
        return None

    def take(self, value=None):
        item = self.peek(value)
        if item is None:
            where = self.items[self.at][2] if self.at < len(self.items) else len(self.text)
            raise TypedError(f"expected {value or 'more'} at {where} in {self.text!r}")
        self.at += 1
        return item

    def sum(self):
        node = self.product()
        while self.peek("+") or self.peek("-"):
            op = self.take()[1]
            node = (op, node, self.product())
        return node

    def product(self):
        node = self.power()
        while self.peek("*") or self.peek("/"):
            op = self.take()[1]
            node = (op, node, self.power())
        return node

    def power(self):
        node = self.unary()
        if self.peek("^"):
            self.take("^")
            kind, value, place = self.take()
            if kind != "number" or value != int(value) or not 0 <= value <= MAX_POWER:
                raise TypedError(f"an exponent is a whole number to {MAX_POWER}, at {place}")
            node = ("^", node, int(value))
        return node

    def unary(self):
        if self.peek("-"):
            self.take("-")
            return ("neg", self.unary())
        return self.atom()

    def atom(self):
        kind, value, place = self.take()
        if kind == "number":
            return ("number", value)
        if kind == "symbol" and value == "(":
            node = self.sum()
            self.take(")")
            return node
        if kind == "name" and value in FUNCTIONS:
            self.take("(")
            node = self.sum()
            self.take(")")
            return ("call", value, node)
        if kind == "name" and value in self.names:
            return ("name", value)
        raise TypedError(f"{value!r} at {place} is no coordinate, rate, parameter or function")


def parse(text, names):
    """The tree of a typed expression over `names`; TypedError where the grammar refuses."""
    reader = _Reader(text, names)
    tree = reader.sum()
    if reader.at != len(reader.items):
        raise TypedError(f"{reader.items[reader.at][1]!r} at {reader.items[reader.at][2]} "
                         "follows a whole expression")  # fmt: skip
    return tree


def evaluate(tree, values):
    """The tree's value with each name given in `values`, by the engine's arithmetic."""
    kind = tree[0]
    if kind == "number":
        return tree[1]
    if kind == "name":
        return values[tree[1]]
    if kind == "neg":
        return -evaluate(tree[1], values)
    if kind == "call":
        return FUNCTIONS[tree[1]](evaluate(tree[2], values))
    if kind == "^":
        base, result = evaluate(tree[1], values), None
        for _ in range(tree[2]):
            result = base if result is None else result * base
        return 1.0 if result is None else result
    left, right = evaluate(tree[1], values), evaluate(tree[2], values)
    return {"+": lambda: left + right, "-": lambda: left - right,
            "*": lambda: left * right, "/": lambda: left / right}[kind]()  # fmt: skip


def typed_system(coordinates, parameters, kinetic, potential, name="a typed system"):
    """A LagrangianSystem whose T and U are typed: T of the coordinates, their rates
    (name_dot), the parameters and t; U of the coordinates, the parameters and t alone, so
    a typed U never sees a velocity (A10.15)."""
    q_names = list(coordinates.names)
    rates = [f"{n}_dot" for n in q_names]
    shared = q_names + list(parameters) + ["t"]
    t_tree = parse(kinetic, shared + rates)
    u_tree = parse(potential, shared)  # A10.15: U of the places at one moment and of t

    def values(q, t, p, q_dot=()):
        found = {n: v for n, v in zip(q_names, q)}
        found.update({n: getattr(p, n) for n in parameters})
        found["t"] = t
        found.update({n: v for n, v in zip(rates, q_dot)})
        return found

    def kinetic_energy(q, q_dot, t, p):
        return evaluate(t_tree, values(q, t, p, q_dot))

    def potential_energy(q, t, p):
        return evaluate(u_tree, values(q, t, p))

    system = LagrangianSystem(coordinates, parameters, potential_energy, kinetic=kinetic_energy,
                              name=name)  # fmt: skip
    system.typed = (kinetic, potential)
    return system
