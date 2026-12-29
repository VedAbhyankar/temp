"""Shared grid geometry, B-spline interpolation, and symbolic-to-evaluator helpers for field solvers.

Extracting `Grid`, `FieldWorldError`, `spline`, derivative symbol names, and `_py` / `_to_symbolic`
into this leaf module decouples `field_world`, `field_equation`, `equation_world`, `field_ensemble`,
and `gauge_ensemble` into an acyclic dependency graph.

Standard library, `mathematics/`, `physics/`, and `simulation.numrel.emit` only.
"""

from __future__ import annotations

import math

from mathematics.analysis import kronrod, series
from mathematics.analysis import symbolic as S
from physics.analytical import field_theory as FT
from simulation.numrel.emit import c_expr

AXES = "xyz"


class FieldWorldError(ArithmeticError):
    """Refusal raised by field, PDE, or lattice solvers naming its registered assumption ID."""

    def __init__(self, code: str, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code


class Grid:
    """Uniform Cartesian domain with periodic or fixed boundary conditions (A10.30)."""

    def __init__(self, lows, highs, cells, boundary="periodic", section=1.0):
        if boundary not in ("periodic", "fixed") or min(cells) < 2:  # A10.30
            raise FieldWorldError(
                "A10.30",
                f"a grid has at least two cells an axis and a boundary periodic or fixed, "
                f"not {cells} and {boundary!r}",
            )
        self.axes = len(cells)
        self.lo = [float(v) for v in lows]
        self.hi = [float(v) for v in highs]
        self.cells = [int(c) for c in cells]
        self.boundary = boundary
        self.h = [(b - a) / n for a, b, n in zip(self.lo, self.hi, self.cells)]
        self.shape = [n if boundary == "periodic" else n + 1 for n in self.cells]
        self.count = 1
        for n in self.shape:
            self.count *= n
        self.strides = []
        stride = 1
        for n in reversed(self.shape):
            self.strides.insert(0, stride)
            stride *= n
        self.weight = section
        for h in self.h:
            self.weight *= h
        self.held = [False] * self.count
        if boundary == "fixed":
            for i in range(self.count):
                idx = self.index(i)
                self.held[i] = any(j == 0 or j == n - 1 for j, n in zip(idx, self.shape))

    def index(self, i: int) -> list[int]:
        out = []
        for stride in self.strides:
            out.append(i // stride)
            i %= stride
        return out

    def place(self, i: int) -> list[float]:
        return [self.lo[k] + j * self.h[k] for k, j in enumerate(self.index(i))]

    def node(self, idx) -> int | None:
        i = 0
        for k, j in enumerate(idx):
            if self.boundary == "periodic":
                j %= self.shape[k]
            elif not 0 <= j < self.shape[k]:
                return None
            i += j * self.strides[k]
        return i


def spline(s: float):
    """Quadratic B-spline weights and derivatives at nodes m - 1, m, m + 1 for coordinate s (A10.33)."""
    m = math.floor(s + 0.5)  # A10.33
    d = s - m
    return (
        m,
        ((0.5 - d) ** 2 / 2, 0.75 - d * d, (0.5 + d) ** 2 / 2),
        (-(0.5 - d), -2 * d, 0.5 + d),
    )


def derivative_symbol(f: str, orders) -> str:
    """Canonical symbol name for spatial derivative of field `f` of multi-index `orders`."""
    return "d_" + "_".join(f"{AXES[k]}{n}" for k, n in enumerate(orders) if n) + "_" + f


def place_symbol(body: str, i: int) -> str:
    """Canonical symbolic name `X_<body>_<i>` for position coordinate `i` of coupled particle `body`."""
    return f"X_{body}_{i}"


def velocity_symbol(body: str, i: int) -> str:
    """Canonical symbolic name `V_<body>_<i>` for velocity coordinate `i` of coupled particle `body`."""
    return f"V_{body}_{i}"


def sample_symbol(component: str, body: str) -> str:
    """Canonical symbolic name `S_<component>_<body>` for field `component` sampled at particle `body`."""
    return f"S_{component}_{body}"


def _py(e):
    """Compile a symbolic expression into a fast Python callable taking an environment dict."""
    syms = sorted(S.variables(e))
    code = c_expr(e, lambda n: f"_e[{n!r}]")
    env = {
        "pow": math.pow,
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "exp": math.exp,
        "log": math.log,
        "_integral": kronrod.value,
        "_series": series.value,
    }
    return eval("lambda _e: " + code, env), syms


def _f(v) -> float:
    return float(v.value)


def _to_symbolic(tree: dict, world, axes: int):
    """Lower an action-row expression tree into a `mathematics.symbolic` scalar or vector list."""
    if "c" in tree:
        v = world.constants[tree["c"]]
        if hasattr(v, "components"):
            return [S.number(float(c.value)) for c in v.components]
        return S.number(float(v.value))
    if "at" in tree:
        return S.variable(FT.COORDS[tree["at"]])
    if "plaquette" in tree:  # A10.44
        return S.variable("plaquette_trace")
    if "field" in tree and "dd" in tree:  # A10.37
        return S.variable(derivative_symbol(tree["field"], tree["dd"][:axes]))
    if "field" in tree:
        d = tree.get("d")
        name = tree["field"]
        return S.variable(
            name if d is None else FT.velocity(name) if d == "t" else FT.gradient(name, "xyz".index(d))
        )
    if "sample" in tree:
        return S.variable(sample_symbol(tree["sample"], tree["body"]))
    if "t" in tree:
        return S.variable(FT.TIME)
    if "place" in tree:
        name = tree["place"]
        anchor = next((a for a in world.anchors if a.name == name), None)
        if anchor is not None:
            comps = anchor.place.components if hasattr(anchor.place, "components") else (anchor.place,)
            return [S.number(float(c.value)) for c in comps]
        return [S.variable(place_symbol(name, i)) for i in range(axes)]
    if "vel" in tree:
        return [S.variable(velocity_symbol(tree["vel"], i)) for i in range(axes)]
    if "part" in tree:
        return _to_symbolic(tree["part"], world, axes)[tree["i"]]
    if "vec" in tree:
        return [_to_symbolic(x, world, axes) for x in tree["vec"]]
    if "neg" in tree:
        x = _to_symbolic(tree["neg"], world, axes)
        return [S.negate(c) for c in x] if isinstance(x, list) else S.negate(x)
    if "pow" in tree:
        return S.power(_to_symbolic(tree["pow"], world, axes), (tree["n"], tree.get("d", 1)))
    if "op" in tree:
        a, b = _to_symbolic(tree["a"], world, axes), _to_symbolic(tree["b"], world, axes)
        op = tree["op"]
        if op in "+-":
            fn = S.add if op == "+" else S.subtract
            return [fn(x, y) for x, y in zip(a, b)] if isinstance(a, list) else fn(a, b)
        if op == "*":
            if isinstance(a, list):
                return [S.multiply(x, b) for x in a]
            if isinstance(b, list):
                return [S.multiply(a, y) for y in b]
            return S.multiply(a, b)
        if isinstance(a, list):
            return [S.divide(x, b) for x in a]
        return S.divide(a, b)
    if "call" in tree:
        fn, args = tree["call"], [_to_symbolic(x, world, axes) for x in tree["args"]]
        if fn == "dot":
            return S.add(*[S.multiply(x, y) for x, y in zip(*args)])
        if fn == "norm":
            return S.sqrt(S.add(*[S.multiply(x, x) for x in args[0]]))
        if fn == "distance":
            return S.sqrt(S.add(*[S.multiply(S.subtract(x, y), S.subtract(x, y)) for x, y in zip(*args)]))
        if fn in S.FUNCTIONS:
            return S.FUNCTIONS[fn](args[0])
    raise FieldWorldError(
        "A10.32",
        f"the term {tree!r} is not built for a world of fields (a generalized coordinate, "
        "a momentum or a function the field solver does not hold)",
    )
