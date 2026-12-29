"""Run a world's emitted step in plain binary64, for worlds whose enclosed run cannot pass a stiff contact.

The emit stage (`simulation.language.emit`) turns a world's Lagrangian into one step of its method (Stormer-Verlet,
or the fourth-order Runge-Kutta rule when the world has a dissipation) and runs it in intervals with Lohner's
enclosure. Through the stiff contact of two balls of wool the enclosure widens until a square root of a range below
zero stops it, though the floats themselves stay well inside their range. This module runs the same emitted step as
C on doubles, with no enclosure: the step, the method and the step size are the world's own, the error is the method's
truncation error, estimated by halving the step, and the rounding of binary64.

    from book_figures.emitted_runs import run_float
    rows = run_float(Path("worlds/book/NAME.scene"))   # {"names", "observables", "t", "state", "seen"}
"""

import ctypes
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.language.codegen import emit, emit_targets  # noqa: E402
from simulation.language import pipeline

LOOP = """
int steps(double *y, long n, long every, double *rows, double *seen) {
  double out[%(w)d]; long i, k = 0; int j;
  for (i = 1; i <= n; i++) {
    step(y, out);
    for (j = 0; j < %(w)d; j++) { y[j] = out[j]; if (!(y[j] == y[j])) return (int)i; }
    if (i %% every == 0) {
      for (j = 0; j < %(w)d; j++) rows[%(w)d * k + j] = y[j];
      observe(y, seen + %(o)d * k);
      k++;
    }
  }
  return 0;
}
"""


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
    """Every `every`-th state of the world's emitted step, run on doubles from the world's start to its stop."""
    made = emitted(path, stop, step)
    width, seen_width = len(made.step.outputs), len(made.observe.outputs)
    source = "#include <math.h>\n" + "\n".join((
        emit_targets.c_float_function("init", made.init),
        emit_targets.c_float_function("step", made.step),
        emit_targets.c_float_function("observe", made.observe),
        "void start(const double *s, double *o) { init(s, o); }",
        LOOP % {"w": width, "o": seen_width},
    ))
    library = emit_targets.build_float_library(source)
    double = ctypes.c_double
    library.start.argtypes = [ctypes.POINTER(double)] * 2
    library.steps.argtypes = [ctypes.POINTER(double), ctypes.c_long, ctypes.c_long, ctypes.POINTER(double),
                              ctypes.POINTER(double)]
    begin = (double * len(made.init.inputs))(*made.start)
    y = (double * width)()
    library.start(begin, y)
    n = made.stop_steps
    kept = n // every
    rows, seen = (double * (width * kept))(), (double * (seen_width * kept))()
    first = list(y)
    failed = library.steps(y, n, every, rows, seen)
    if failed:
        raise ArithmeticError(f"{path}: the float step {failed} left the range of binary64")
    flat, obs = list(rows), list(seen)
    state = [first] + [flat[i * width:(i + 1) * width] for i in range(kept)]
    return {
        "names": list(made.step.inputs), "observables": list(made.observables), "method": made.method,
        "h": made.h, "t": [s[-1] for s in state], "state": state,
        "seen": [None] + [obs[i * seen_width:(i + 1) * seen_width] for i in range(kept)],
    }
