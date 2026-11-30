"""The syntax tree and the language's error (language.md, 5.2 and 5.6).

Each statement and expression kind is a class with __slots__, made by node(): it carries the line and
column where it begins, and its fields. A LanguageError names the file, the line, the column, what is
wrong and the fix, in that order, in the word style of docs/guides/project-style.md.
"""


class LanguageError(Exception):
    """A program the language refuses, at its line and column."""

    def __init__(self, path, line, col, message, fix):
        self.path, self.line, self.col, self.message, self.fix = path, line, col, message, fix
        super().__init__(f"{path}:{line}:{col}: {message}\n  {fix}")


class Node:
    """A tree node: the line and column it begins at, and its fields by name."""

    __slots__ = ("line", "col")
    fields = ()

    def __init__(self, line, col, *values):
        self.line, self.col = line, col
        for name, value in zip(self.fields, values):
            setattr(self, name, value)

    def __repr__(self):
        shown = ", ".join(f"{name}={getattr(self, name)!r}" for name in self.fields)
        return f"{type(self).__name__}({shown})"


def node(name, *fields):
    """A class of tree nodes with these fields, each stored in its own slot."""
    return type(name, (Node,), {"__slots__": fields, "fields": fields})


# Statements.
Program = node("Program", "statements")
Header = node("Header", "title")
Setting = node("Setting", "name", "value")  # tier, step, axes, integrator, planet, ...
Body = node("Body", "kind", "name", "props")  # kind: "body" or "static"
Prop = node("Prop", "name", "value")  # mass, x, v, a, radius, charge, ...; value an expression or Shape
Shape = node("Shape", "kind", "dims")  # disc R; box W by H; dumbbell L; ring R
Force = node("Force", "name", "body", "value", "start", "end")  # start, end: expressions or None
Path = node("Path", "name", "props")  # path NAME, a block of `kind` and its defining quantities (A1.20, A1.25)
Accelerate = node("Accelerate", "body", "value", "start", "end")  # a scheduled change of a body's acceleration (A0.26)
ClockRegister = node("ClockRegister", "tick", "places")  # the clock kept in a fixed-point register (A0.44, A0.46)
Watch = node("Watch", "label", "reading", "op", "value", "axis")  # op: "reaches", "max", "min", "meets"
Stop = node("Stop", "at", "watch")  # at: an expression, or None; watch: a name, or None
Ask = node("Ask", "label", "question", "moment", "as_text")
Between = node("Between", "first", "second")  # the question "angle between A and B"
Compare = node("Compare", "value", "against", "as_text")
Laws = node("Laws", "names")
Param = node("Param", "name", "value", "low", "high")
Let = node("Let", "name", "value")
Bend = node("Bend", "assumption", "value")  # a bent assumption, its id, and its value (a number, a name, on or off)
ModelError = node("ModelError", "label", "size", "basis", "source")  # carry_model_error: a truncated theory's error
Unbuilt = node("Unbuilt", "keyword")  # a statement of the grammar whose lowering is not built yet

# Expressions.
Number = node("Number", "text")  # a decimal as written, kept as text
Quantity = node("Quantity", "text", "unit", "uncertainty")  # unit: a tuple of (name, exponent, sign)
Vector = node("Vector", "items", "unit")
Reading = node("Reading", "parts")  # a body or event, then its properties: ("Ball", "v", "y")
Name = node("Name", "name")
Text = node("Text", "value")  # a quoted string, as a name of a body or a label
Call = node("Call", "name", "args")
Binary = node("Binary", "op", "left", "right")
Negate = node("Negate", "operand")
Power = node("Power", "base", "exponent")
Moment = node("Moment", "value")  # "each top" carries the name; an expression carries itself
