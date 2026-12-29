"""Run a world's emitted step in plain binary64, for worlds whose enclosed run cannot pass a stiff contact.

The emit stage (`simulation.language.codegen.emit`) turns a world's Lagrangian into one step of its method
(Stormer-Verlet, or the fourth-order Runge-Kutta rule when the world has a dissipation) and runs it in intervals with
Lohner's enclosure. Through the stiff contact of two balls of wool the enclosure widens until a square root of a range
below zero stops it, though the floats themselves stay well inside their range. This module runs the same emitted step
as pure Python on floats, with no enclosure: the step, the method and the step size are the world's own, the error is
the method's truncation error, estimated by halving the step, and the rounding of binary64.

    from book_figures.emitted_runs import run_float
    rows = run_float(Path("worlds/book/NAME.scene"))   # {"names", "observables", "t", "state", "seen"}
"""

import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.language.codegen import emit  # noqa: E402
from simulation.language import pipeline  # noqa: E402


def _compile_float_program(name, program):
    """Compile a straight-line emitted Program into a fast pure-Python binary64 callable."""
    lines = [f"def {name}(x):"]
    for i in range(len(program.inputs)):
        lines.append(f"    v{i} = x[{i}]")
    base = len(program.inputs)
    for idx, op in enumerate(program.code):
        dst = f"v{base + idx}"
        kind = op[0]
        if kind == "const":
            lo, hi = op[1], op[2]
            lines.append(f"    {dst} = {0.5 * (lo + hi)!r}")
        elif kind == "add":
            lines.append(f"    {dst} = v{op[1]} + v{op[2]}")
        elif kind == "sub":
            lines.append(f"    {dst} = v{op[1]} - v{op[2]}")
        elif kind == "mul":
            lines.append(f"    {dst} = v{op[1]} * v{op[2]}")
        elif kind == "div":
            lines.append(f"    {dst} = v{op[1]} / v{op[2]}")
        elif kind == "neg":
            lines.append(f"    {dst} = -v{op[1]}")
        elif kind == "abs":
            lines.append(f"    {dst} = abs(v{op[1]})")
        elif kind == "pow":
            lines.append(f"    {dst} = v{op[1]} ** {op[2]!r}")
        elif kind in ("sin", "cos", "tan", "exp", "log", "sqrt", "atan", "asin", "acos", "sinh", "cosh", "tanh"):
            lines.append(f"    {dst} = math.{kind}(v{op[1]})")
        elif kind == "atan2":
            lines.append(f"    {dst} = math.atan2(v{op[1]}, v{op[2]})")
        elif kind == "hypot":
            lines.append(f"    {dst} = math.hypot(v{op[1]}, v{op[2]})")
        elif kind == "min":
            lines.append(f"    {dst} = min(v{op[1]}, v{op[2]})")
        elif kind == "max":
            lines.append(f"    {dst} = max(v{op[1]}, v{op[2]})")
        elif kind == "lt":
            lines.append(f"    {dst} = 1.0 if v{op[1]} < v{op[2]} else 0.0")
        elif kind == "le":
            lines.append(f"    {dst} = 1.0 if v{op[1]} <= v{op[2]} else 0.0")
        elif kind == "gt":
            lines.append(f"    {dst} = 1.0 if v{op[1]} > v{op[2]} else 0.0")
        elif kind == "ge":
            lines.append(f"    {dst} = 1.0 if v{op[1]} >= v{op[2]} else 0.0")
        elif kind == "select":
            lines.append(f"    {dst} = v{op[2]} if v{op[1]} > 0.0 else v{op[3]}")
        else:
            raise NotImplementedError(f"unsupported float op {kind!r}")
    outs = ", ".join(f"v{o}" for o in program.outputs)
    lines.append(f"    return [{outs}]")
    ns = {"math": math}
    exec("\n".join(lines), ns)
    return ns[name]


def emitted(path, stop=None, step=None):
    """The emitted form of the world at `path`, its stop and step replaced when given."""
    text = Path(path).read_text()
    if stop is not None:
        text = re.sub(r"\nstop at .*", f"\nstop at {stop!r} s", text)
    if step is not None:
        text = re.sub(r"\nstep .*", f"\nstep {step!r} s", text)
    checked = pipeline.check(text, file=str(path), folder=Path(path).parent)
    if checked.errors:
        raise ValueError(f"{path}: {checked.errors[0]}")
    return emit.emit_form(checked.form, Path(path).stem)


def run_float(path, stop=None, step=None, every=1):
    """Every `every`-th state of the world's emitted step, run on floats from the world's start to its stop."""
    made = emitted(path, stop, step)
    init_fn = _compile_float_program("init_fn", made.init)
    step_fn = _compile_float_program("step_fn", made.step)
    obs_fn = _compile_float_program("obs_fn", made.observe)

    y = init_fn([float(v) for v in made.start])
    state = [list(y)]
    seen = [None]
    n = made.stop_steps
    for i in range(1, n + 1):
        y = step_fn(y)
        if any(not math.isfinite(val) for val in y):
            raise ArithmeticError(f"{path}: the float step {i} left the range of binary64")
        if i % every == 0:
            state.append(list(y))
            seen.append(obs_fn(y))
    return {
        "names": list(made.step.inputs),
        "observables": list(made.observables),
        "method": made.method,
        "h": made.h,
        "t": [s[-1] for s in state],
        "state": state,
        "seen": seen,
    }
