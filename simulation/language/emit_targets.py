"""The back ends of the emit stage (docs/project/plans/action_language.md, section 9).

A back end takes an Emitted world (simulation.language.emit) and provides three things:

- `source(emitted)`: the program text in its language;
- `load(emitted)`: a Runner, built once (a C build is cached by the hash of its source and flags);
- the Runner's `init(start)`, giving the state, and `steps(state, n)`, giving the states and the watched
  quantities after each of n steps, every number a pair (lo, hi) that encloses the exact value.

Two back ends:

- `python`: plain floats in pairs, each operation rounded outward by math.nextafter (simulation.language.emit_runtime);
- `c`: the same program in C99, compiled by the system's cc with -frounding-math -fno-fast-math -ffp-contract=off and
  loaded by ctypes. The step runs with the rounding mode upward (fesetround(FE_UPWARD)); a lower end is taken as
  -((-a) op b), which rounds it down. sqrt is widened by one step each way, whatever its libm does with the mode.

A third back end (WebAssembly, a GPU) provides the same three things; `BACKENDS` names them.

Standard library alone (ctypes, subprocess, hashlib, tempfile), and the sibling modules of simulation/language.
"""

from __future__ import annotations

import ctypes
import hashlib
import os
import subprocess
import tempfile
from pathlib import Path

from simulation.language import emit_runtime

FLAGS = ["-O2", "-std=c99", "-frounding-math", "-fno-fast-math", "-ffp-contract=off", "-shared", "-fPIC"]


# ---- Python ----------------------------------------------------------------------------------------------------------


def _py_ops(program, prefix):
    """The program's instructions as Python lines: value i is the pair (l{i}, h{i})."""
    lines = []
    for i, ins in enumerate(program.code):
        op, a = ins[0], ins[1:]
        lo, hi = f"l{i}", f"h{i}"
        if op == "in":
            k = program.inputs.index(a[0])
            lines.append(f"{lo} = s[{2 * k}]; {hi} = s[{2 * k + 1}]")
        elif op == "k":
            lines.append(f"{lo} = {a[0]!r}; {hi} = {a[1]!r}")
        elif op == "add":
            x, y = a
            lines.append(f"{lo} = nx(l{x} + l{y}, NI); {hi} = nx(h{x} + h{y}, PI_)")
        elif op == "sub":
            x, y = a
            lines.append(f"{lo} = nx(l{x} - h{y}, NI); {hi} = nx(h{x} - l{y}, PI_)")
        elif op == "neg":
            lines.append(f"{lo} = -h{a[0]}; {hi} = -l{a[0]}")
        elif op == "mul":
            x, y = a
            c, other = _point_side(program, x, y)
            if c is not None and c >= 0.0:
                lines.append(f"{lo} = nx({c!r} * l{other}, NI); {hi} = nx({c!r} * h{other}, PI_)")
            elif c is not None:
                lines.append(f"{lo} = nx({c!r} * h{other}, NI); {hi} = nx({c!r} * l{other}, PI_)")
            else:
                lines.append(f"a_ = l{x} * l{y}; b_ = l{x} * h{y}; c_ = h{x} * l{y}; d_ = h{x} * h{y}")
                lines.append(f"{lo} = nx(min(a_, b_, c_, d_), NI); {hi} = nx(max(a_, b_, c_, d_), PI_)")
        elif op == "div":
            x, y = a
            c = program.point(y)
            if c is not None and c > 0.0:
                lines.append(f"{lo} = nx(l{x} / {c!r}, NI); {hi} = nx(h{x} / {c!r}, PI_)")
            else:
                lines.append(f"if l{y} <= 0.0 <= h{y}: raise ZeroDivisionError('a divisor whose range holds 0')")
                lines.append(f"a_ = l{x} / l{y}; b_ = l{x} / h{y}; c_ = h{x} / l{y}; d_ = h{x} / h{y}")
                lines.append(f"{lo} = nx(min(a_, b_, c_, d_), NI); {hi} = nx(max(a_, b_, c_, d_), PI_)")
        elif op in ("sqr", "sqrt", "sin", "cos"):
            lines.append(f"{lo}, {hi} = i{op}(l{a[0]}, h{a[0]})")
        elif op == "guard":  # the step holds only where the value is surely at least 0
            lines.append(f"if l{a[0]} < 0.0: raise ArithmeticError({a[1]!r})")
            lines.append(f"{lo} = l{a[0]}; {hi} = h{a[0]}")
        else:
            raise ValueError(f"no Python for {op}")
    out = ", ".join(f"l{o}, h{o}" for o in program.outputs)
    return lines, f"return [{out}]"


def _point_side(program, x, y):
    cx, cy = program.point(x), program.point(y)
    if cx is not None:
        return cx, y
    if cy is not None:
        return cy, x
    return None, None


def _py_function(name, program):
    body, ret = _py_ops(program, name)
    head = f"def {name}(s, nx=nx, NI=NI, PI_=PI_, isqr=isqr, isqrt=isqrt, isin=isin, icos=icos):"
    return "\n".join([head] + ["    " + line for line in body] + ["    " + ret])


def python_source(emitted):
    parts = [f"# the emitted step of {emitted.name}: {emitted.method}, h = {emitted.h!r} s",
             f"# state: {', '.join(emitted.state)} (each a pair lo, hi)",
             "from simulation.language.emit_runtime import nx, NI, PI_, isqr, isqrt, isin, icos", ""]
    for name in ("init", "step", "observe"):
        parts.append(_py_function(name, getattr(emitted, name)))
        parts.append("")
    for k, (_, program) in enumerate(emitted.phases[1:], start=1):  # a later phase's step (a force begun or ended)
        parts.append(_py_function(f"step{k}", program))
        parts.append("")
    return "\n".join(parts)


class PythonRunner:
    def __init__(self, emitted):
        space = {}
        exec(compile(python_source(emitted), f"<emitted {emitted.name}>", "exec"), space)
        self._init, self._step, self._observe = space["init"], space["step"], space["observe"]
        self._phases = [(0, space["step"])] + [(first, space[f"step{k}"])
                                               for k, (first, _) in enumerate(emitted.phases[1:], start=1)]
        self.done = 0  # the steps taken since init

    def init(self, start):
        self.done = 0
        return self._init([x for v in start for x in (v, v)])

    def steps(self, state, n):
        states, seen = [], []
        observe, phases = self._observe, self._phases
        for _ in range(n):
            step = next(f for first, f in reversed(phases) if first <= self.done)
            state = step(state)
            self.done += 1
            states.append(state)
            seen.append(observe(state))
        return states, seen


# ---- C ---------------------------------------------------------------------------------------------------------------

C_PRELUDE = r"""
#include <fenv.h>
#include <math.h>
#pragma STDC FENV_ACCESS ON
/* every function below runs with the rounding mode upward: an upper end is a op b, a lower end -((-a) op b) */
static int bad;
static double mx4(double a, double b, double c, double d) { double m = a; if (b > m) m = b; if (c > m) m = c;
  if (d > m) m = d; return m; }
#define ADD(l, h, al, ah, bl, bh) { l = -((-(al)) - (bl)); h = (ah) + (bh); }
#define SUB(l, h, al, ah, bl, bh) { l = -((bh) - (al)); h = (ah) - (bl); }
#define MUL(l, h, al, ah, bl, bh) { l = -mx4((-(al)) * (bl), (-(al)) * (bh), (-(ah)) * (bl), (-(ah)) * (bh)); \
  h = mx4((al) * (bl), (al) * (bh), (ah) * (bl), (ah) * (bh)); }
#define DIV(l, h, al, ah, bl, bh) { if ((bl) <= 0.0 && (bh) >= 0.0) bad = 1; \
  l = -mx4((-(al)) / (bl), (-(al)) / (bh), (-(ah)) / (bl), (-(ah)) / (bh)); \
  h = mx4((al) / (bl), (al) / (bh), (ah) / (bl), (ah) / (bh)); }
static void isqr(double al, double ah, double *l, double *h) {
  if (al >= 0.0) { *l = -((-al) * al); *h = ah * ah; }
  else if (ah <= 0.0) { *l = -((-ah) * ah); *h = al * al; }
  else { *l = 0.0; *h = al * al > ah * ah ? al * al : ah * ah; } }
static void isqrt_(double al, double ah, double *l, double *h) {
  if (ah < 0.0) bad = 1;
  if (al < 0.0) al = 0.0;
  *l = nextafter(sqrt(al), -INFINITY); if (*l < 0.0) *l = 0.0; *h = nextafter(sqrt(ah), INFINITY); }
static const double PI2_LO = 0x1.921fb54442d18p+0, PI2_HI = 0x1.921fb54442d19p+0;
static void series(double rl, double rh, int sine, double *l, double *h) {
  double sl, sh, al = 1.0, ah = 1.0, pl, ph; int n, terms = sine ? 8 : 9, degree, k; double m, tail = 1.0;
  isqr(rl, rh, &sl, &sh);
  for (n = terms; n >= 1; n--) {
    double d = sine ? (double)((2 * n) * (2 * n + 1)) : (double)((2 * n - 1) * (2 * n));
    MUL(pl, ph, sl, sh, al, ah); pl = -((-pl) / d); ph = ph / d;
    al = -(ph - 1.0); ah = 1.0 - pl; }
  if (sine) { double xl, xh; MUL(xl, xh, rl, rh, al, ah); al = xl; ah = xh; }
  m = fabs(rl) > fabs(rh) ? fabs(rl) : fabs(rh);
  degree = sine ? 2 * terms + 3 : 2 * terms + 2;
  for (k = 1; k <= degree; k++) tail = tail * m / k;
  *l = -(tail - al); *h = ah + tail; }
static void at(double x, int sine, double *l, double *h) {
  double k = round(x / PI2_LO), kl, kh, rl, rh; long q;
  if (k >= 0) { kl = -((-k) * PI2_LO); kh = k * PI2_HI; } else { kl = -((-k) * PI2_HI); kh = k * PI2_LO; }
  rl = -(kh - x); rh = x - kl;
  if (fabs(rl) > 1.0 || fabs(rh) > 1.0 || fabs(k) > 1e15) { *l = -1.0; *h = 1.0; return; }
  q = ((long)k + (sine ? 0 : 1)) % 4; if (q < 0) q += 4;
  if (q == 0) series(rl, rh, 1, l, h);
  else if (q == 1) series(rl, rh, 0, l, h);
  else { double a, b; series(rl, rh, q == 2, &a, &b); *l = -b; *h = -a; } }
static void trig(double lo, double hi, int sine, double *l, double *h) {
  double al, ah, bl, bh, ol, oh; long m, first, last; int top = sine ? 1 : 0, bottom = sine ? 3 : 2;
  if (hi - lo >= 6.0) { *l = -1.0; *h = 1.0; return; }
  at(lo, sine, &al, &ah);
  if (lo == hi) { *l = al < -1.0 ? -1.0 : al; *h = ah > 1.0 ? 1.0 : ah; return; }
  at(hi, sine, &bl, &bh);
  ol = al < bl ? al : bl; oh = ah > bh ? ah : bh;
  first = (long)floor(fmin(lo / PI2_LO, lo / PI2_HI)) - 1; last = (long)ceil(fmax(hi / PI2_LO, hi / PI2_HI)) + 1;
  for (m = first; m <= last; m++) {
    long r = ((m % 4) + 4) % 4; double a, b, el, eh;
    if (r != top && r != bottom) continue;
    a = (double)m * PI2_LO; b = (double)m * PI2_HI;
    el = nextafter(fmin(a, b), -INFINITY); eh = nextafter(fmax(a, b), INFINITY);
    if (el <= hi && eh >= lo) { if (r == top) oh = 1.0; else ol = -1.0; } }
  *l = ol < -1.0 ? -1.0 : ol; *h = oh > 1.0 ? 1.0 : oh; }
"""


def _c_function(name, program):
    n = len(program.code)
    lines = [f"static void {name}_(const double *s, double *o) {{", f"  double l[{n}], h[{n}];"]
    for i, ins in enumerate(program.code):
        op, a = ins[0], ins[1:]
        if op == "in":
            k = program.inputs.index(a[0])
            lines.append(f"  l[{i}] = s[{2 * k}]; h[{i}] = s[{2 * k + 1}];")
        elif op == "k":
            lines.append(f"  l[{i}] = {a[0].hex()}; h[{i}] = {a[1].hex()};")
        elif op in ("add", "sub", "mul", "div"):
            x, y = a
            lines.append(f"  {op.upper()}(l[{i}], h[{i}], l[{x}], h[{x}], l[{y}], h[{y}])")
        elif op == "neg":
            lines.append(f"  l[{i}] = -h[{a[0]}]; h[{i}] = -l[{a[0]}];")
        elif op == "sqr":
            lines.append(f"  isqr(l[{a[0]}], h[{a[0]}], &l[{i}], &h[{i}]);")
        elif op == "sqrt":
            lines.append(f"  isqrt_(l[{a[0]}], h[{a[0]}], &l[{i}], &h[{i}]);")
        elif op in ("sin", "cos"):
            lines.append(f"  trig(l[{a[0]}], h[{a[0]}], {1 if op == 'sin' else 0}, &l[{i}], &h[{i}]);")
        elif op == "guard":
            lines.append(f"  if (l[{a[0]}] < 0.0) bad = 1; l[{i}] = l[{a[0]}]; h[{i}] = h[{a[0]}];")
        else:
            raise ValueError(f"no C for {op}")
    for k, o in enumerate(program.outputs):
        lines.append(f"  o[{2 * k}] = l[{o}]; o[{2 * k + 1}] = h[{o}];")
    lines.append("}")
    return "\n".join(lines)


def c_source(emitted):
    width, seen = 2 * len(emitted.state), 2 * len(emitted.observe.outputs)
    parts = [f"/* the emitted step of {emitted.name}: {emitted.method}, h = {emitted.h!r} s */", C_PRELUDE]
    for name in ("init", "step", "observe"):
        parts.append(_c_function(name, getattr(emitted, name)))
    for k, (_, program) in enumerate(emitted.phases[1:], start=1):
        parts.append(_c_function(f"step{k}", program))
    choose = "".join(f"    if (first + i >= {first}L) step{k}_(state, next); else\n"
                     for k, (first, _) in reversed(list(enumerate(emitted.phases[1:], start=1))))
    parts.append(f"""
int init(const double *start, double *state) {{
  int old = fegetround(); bad = 0; fesetround(FE_UPWARD); init_(start, state); fesetround(old); return bad; }}
int steps(double *state, int n, long first, double *states, double *seen) {{
  int old = fegetround(), i, j; double next[{width}]; bad = 0; fesetround(FE_UPWARD);
  for (i = 0; i < n; i++) {{
{choose}    step_(state, next);
    for (j = 0; j < {width}; j++) {{ state[j] = next[j]; states[i * {width} + j] = next[j]; }}
    observe_(state, seen + i * {seen});
    if (bad) break; }}
  fesetround(old); return bad ? i + 1 : 0; }}
""")
    return "\n".join(parts)


def cache_dir():
    found = Path(tempfile.gettempdir()) / "physics-engine-emit"
    found.mkdir(parents=True, exist_ok=True)
    return found


def build_c(emitted):
    """The shared library of the world's C, built once a source: cached by the hash of its source and flags."""
    text = c_source(emitted)
    digest = hashlib.sha256((text + " ".join(FLAGS)).encode()).hexdigest()[:20]
    library = cache_dir() / f"world_{digest}.so"
    if not library.exists():
        source = cache_dir() / f"world_{digest}.c"
        source.write_text(text, encoding="utf-8")
        compiler = os.environ.get("CC", "cc")
        made = subprocess.run([compiler, *FLAGS, str(source), "-o", str(library) + ".tmp", "-lm"],
                              capture_output=True, text=True)
        if made.returncode != 0:
            raise RuntimeError(f"cc failed on the emitted C: {made.stderr.strip()[:400]}")
        os.replace(str(library) + ".tmp", library)
    return library


class CRunner:
    def __init__(self, emitted):
        self.library = ctypes.CDLL(str(build_c(emitted)))
        self.width, self.seen = 2 * len(emitted.state), 2 * len(emitted.observe.outputs)
        self.start_width = 2 * len(emitted.init.inputs)
        array = ctypes.POINTER(ctypes.c_double)
        self.library.init.argtypes = [array, array]
        self.library.steps.argtypes = [array, ctypes.c_int, ctypes.c_long, array, array]
        self.done = 0  # the steps taken since init

    def init(self, start):
        self.done = 0
        values = (ctypes.c_double * self.start_width)(*[x for v in start for x in (v, v)])
        state = (ctypes.c_double * self.width)()
        if self.library.init(values, state):
            raise ArithmeticError("the emitted start divided by a range holding 0, took a root below 0, or failed a "
                                  "guard")
        return list(state)

    def steps(self, state, n):
        s = (ctypes.c_double * self.width)(*state)
        states = (ctypes.c_double * (self.width * n))()
        seen = (ctypes.c_double * (self.seen * n))()
        failed = self.library.steps(s, n, self.done, states, seen)
        self.done += n
        if failed:
            raise ArithmeticError(f"the emitted step {failed} divided by a range holding 0, took a root below 0, or "
                                  "failed a guard")
        w, k = self.width, self.seen
        flat, obs = list(states), list(seen)
        return [flat[i * w:(i + 1) * w] for i in range(n)], [obs[i * k:(i + 1) * k] for i in range(n)]


BACKENDS = {"emitted-py": (python_source, PythonRunner), "emitted-c": (c_source, CRunner)}


# ---- the run ---------------------------------------------------------------------------------------------------------


class Run:
    """An emitted run: the times, the states and the watched quantities after each step, the watches' windows."""

    def __init__(self, emitted, states, seen, windows, stopped):
        self.emitted, self.states, self.seen, self.windows, self.stopped = emitted, states, seen, windows, stopped


CHUNK = 512


def run(emitted, backend="emitted-py", limit=10_000_000):
    """Run an emitted world to its stop. A watch `X reaches v` fires in the window [t_a, t_b]: t_a the last time X - v
    is surely on its first side, t_b the first time after it is surely on the other (decision E5)."""
    runner = BACKENDS[backend][1](emitted)
    state = runner.init(emitted.start)
    states, seen = [state], [None]
    windows = {label: None for label, _, _ in emitted.watches}
    sides = {label: [0, 0.0] for label, _, _ in emitted.watches}  # (side, last time on it)
    stopped = ""
    total = emitted.stop_steps or limit
    done = 0
    while done < total and not stopped:
        n = min(CHUNK, total - done)
        more, obs = runner.steps(state, n)
        for k in range(n):
            states.append(more[k])
            seen.append(obs[k])
            t_lo, t_hi = more[k][-2], more[k][-1]
            for label, index, value in emitted.watches:
                if windows[label] is not None:
                    continue
                lo, hi = obs[k][2 * index] - value, obs[k][2 * index + 1] - value
                side = 1 if lo > 0.0 else -1 if hi < 0.0 else 0
                first = sides[label]
                if first[0] == 0 and side != 0:
                    first[0], first[1] = side, t_lo
                elif side == first[0] and side != 0:
                    first[1] = t_lo
                elif side == -first[0] and side != 0:
                    windows[label] = (first[1], t_hi)
                    if emitted.stop_watch == label:
                        stopped = label
            if stopped:
                break
        done += n
        state = more[-1]
    return Run(emitted, states, seen, windows, stopped)
