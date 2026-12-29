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
import tempfile
from pathlib import Path

from simulation.solvers import codegen
from simulation.language.codegen import emit_runtime

FLAGS = list(codegen.INTERVAL_FLAGS)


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
        elif op in ("sqr", "sqrt", "sin", "cos", "tan", "atan", "sinh", "cosh", "tanh", "exp", "log"):
            lines.append(f"{lo}, {hi} = i{op}(l{a[0]}, h{a[0]})")
        elif op == "atan2":
            y_i, x_i = a
            lines.append(f"{lo}, {hi} = iatan2(l{y_i}, h{y_i}, l{x_i}, h{x_i})")
        elif op == "lsolve":
            n = a[0]
            m_idx = a[1 : 1 + n * n]
            r_idx = a[1 + n * n : 1 + n * n + n]
            a_list = ", ".join(f"l{k}, h{k}" for k in m_idx)
            b_list = ", ".join(f"l{k}, h{k}" for k in r_idx)
            lines.append(f"ls_{i} = ilsolve({n}, [{a_list}], [{b_list}])")
            lines.append(f"{lo} = ls_{i}[0]; {hi} = ls_{i}[1]")
        elif op == "lget":
            src, k = a
            lines.append(f"{lo} = ls_{src}[{2 * k}]; {hi} = ls_{src}[{2 * k + 1}]")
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
    head = (
        f"def {name}(s, nx=nx, NI=NI, PI_=PI_, isqr=isqr, isqrt=isqrt, isin=isin, icos=icos, "
        f"itan=itan, iatan=iatan, iatan2=iatan2, isinh=isinh, icosh=icosh, itanh=itanh, "
        f"iexp=iexp, ilog=ilog, ilsolve=ilsolve):"
    )
    return "\n".join([head] + ["    " + line for line in body] + ["    " + ret])


def python_source(emitted):
    parts = [f"# the emitted step of {emitted.name}: {emitted.method}, h = {emitted.h!r} s",
             f"# state: {', '.join(emitted.state)} (each a pair lo, hi)",
             "from simulation.language.codegen.emit_runtime import ("
             "nx, NI, PI_, isqr, isqrt, isin, icos, itan, iatan, iatan2, isinh, icosh, itanh, iexp, ilog, ilsolve)", ""]
    for name, program in _programs(emitted):
        parts.append(_py_function(name, program))
        parts.append("")
    for k, (_, program) in enumerate(emitted.phases[1:], start=1):  # a later phase's step (a force begun or ended)
        parts.append(_py_function(f"step{k}", program))
        parts.append("")
    return "\n".join(parts)


def _programs(emitted):
    """(name, program) of each program the back end prints. The implicit midpoint rule has no straight-line step:
    its `field` and `fjac` feed the run-time's Newton and Krawczyk steps (decision E10)."""
    if emitted.field is not None:
        return [("init", emitted.init), ("observe", emitted.observe), ("field", emitted.field),
                ("fjac", emitted.jacobian)]
    found = [("init", emitted.init), ("step", emitted.step), ("observe", emitted.observe)]
    return found + ([("jacobian", emitted.jacobian)] if emitted.jacobian is not None else [])


class PythonRunner:
    """`enclosure` "lohner": the state carried as a box in turning axes (decision E9); "box": one interval a
    coordinate (decision E4)."""

    def __init__(self, emitted, enclosure="lohner"):
        space = {}
        exec(compile(python_source(emitted), f"<emitted {emitted.name}>", "exec"), space)
        self._init, self._observe = space["init"], space["observe"]
        if emitted.field is not None:
            field, fjac, h = space["field"], space["fjac"], emitted.h
            self._step = lambda s: emit_runtime.implicit_step(field, fjac, s, h)
            self._jacobian = lambda box: emit_runtime.implicit_jacobian(field, fjac, box, h)
        else:
            self._step, self._jacobian = space["step"], space.get("jacobian")
        self._phases = [(0, self._step)] + [(first, space[f"step{k}"])
                                            for k, (first, _) in enumerate(emitted.phases[1:], start=1)]
        self.done = 0  # the steps taken since init
        # Lohner's frame holds one step program's Jacobian: a world of several phases carries the plain box
        self.lohner = enclosure == "lohner" and self._jacobian is not None and len(self._phases) == 1
        self.nc = len(emitted.state) - 1
        self.blocks = emitted.blocks()
        self.carry = None

    def init(self, start):
        self.done = 0
        state = self._init([x for v in start for x in (v, v)])
        if self.lohner:
            self.carry = [emit_runtime.Lohner([state[2 * g + e] for g in b for e in (0, 1)], len(b))
                          for b in self.blocks]
        return state

    def growth(self):
        return [(c.growth, c.lost) for c in self.carry] if self.carry is not None else None

    def steps(self, state, n):
        states, seen = [], []
        step, observe = self._step, self._observe
        if not self.lohner:
            phases = self._phases
            for _ in range(n):
                step = next(f for first, f in reversed(phases) if first <= self.done)
                state = step(state)
                self.done += 1
                states.append(state)
                seen.append(observe(state))
            return states, seen
        carry, jacobian, nc, blocks = self.carry, self._jacobian, self.nc, self.blocks
        t = state[2 * nc:]
        point, hull = [0.0] * (2 * nc), [0.0] * (2 * nc)
        for c, b in zip(carry, blocks):
            for k, g in enumerate(b):
                point[2 * g] = point[2 * g + 1] = c.x[k]
        for _ in range(n):
            for c, b in zip(carry, blocks):
                h = c.hull()
                for k, g in enumerate(b):
                    hull[2 * g], hull[2 * g + 1] = h[2 * k], h[2 * k + 1]
            m = step(point + t)
            jac = jacobian(hull + t)
            naive = step(state)  # the plain box step of the last enclosure, the frame's check
            out = [0.0] * (2 * nc)
            for c, b in zip(carry, blocks):
                c.advance([m[2 * g + e] for g in b for e in (0, 1)],
                          [jac[2 * (g * nc + f) + e] for g in b for f in b for e in (0, 1)])
                h = c.hull()
                if not all(h[2 * k + 1] - h[2 * k] <= emit_runtime.lost_bound(naive[2 * g], naive[2 * g + 1])
                           for k, g in enumerate(b)):
                    c.restart([naive[2 * g + e] for g in b for e in (0, 1)])
                    if c.lost == 0.0:
                        c.lost = m[2 * nc]
                    h = c.hull()
                for k, g in enumerate(b):
                    out[2 * g], out[2 * g + 1] = max(h[2 * k], naive[2 * g]), min(h[2 * k + 1], naive[2 * g + 1])
                    point[2 * g] = point[2 * g + 1] = c.x[k]
            t = m[2 * nc:]
            state = out + t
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
static void iexp_(double al, double ah, double *l, double *h) {
  double lo = nextafter(nextafter(exp(al), -INFINITY), -INFINITY);
  *l = lo < 0.0 ? 0.0 : lo;
  *h = nextafter(nextafter(exp(ah), INFINITY), INFINITY); }
static void ilog_(double al, double ah, double *l, double *h) {
  if (al <= 0.0) { bad = 1; *l = -INFINITY; *h = INFINITY; return; }
  *l = nextafter(nextafter(log(al), -INFINITY), -INFINITY);
  *h = nextafter(nextafter(log(ah), INFINITY), INFINITY); }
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
static void itan_(double al, double ah, double *l, double *h) {
  double sl, sh, cl, ch;
  trig(al, ah, 1, &sl, &sh); trig(al, ah, 0, &cl, &ch);
  DIV(*l, *h, sl, sh, cl, ch) }
static void iatan_(double al, double ah, double *l, double *h) {
  *l = nextafter(nextafter(atan(al), -INFINITY), -INFINITY);
  *h = nextafter(nextafter(atan(ah), INFINITY), INFINITY); }
static void iatan2_(double yl, double yh, double xl, double xh, double *l, double *h) {
  if (xl <= 0.0 && xh >= 0.0 && yl <= 0.0 && yh >= 0.0) { bad = 1; *l = -4.0; *h = 4.0; return; }
  if (xl > 0.0 || yl > 0.0 || yh < 0.0) {
    double c1 = atan2(yl, xl), c2 = atan2(yl, xh), c3 = atan2(yh, xl), c4 = atan2(yh, xh);
    double mn = fmin(fmin(c1, c2), fmin(c3, c4)), mx = fmax(fmax(c1, c2), fmax(c3, c4));
    *l = nextafter(nextafter(mn, -INFINITY), -INFINITY);
    *h = nextafter(nextafter(mx, INFINITY), INFINITY);
    return; }
  double pi_hi = nextafter(nextafter(3.14159265358979323846, INFINITY), INFINITY);
  *l = -pi_hi; *h = pi_hi; }
static void isinh_(double al, double ah, double *l, double *h) {
  *l = nextafter(nextafter(sinh(al), -INFINITY), -INFINITY);
  *h = nextafter(nextafter(sinh(ah), INFINITY), INFINITY); }
static void icosh_(double al, double ah, double *l, double *h) {
  if (al >= 0.0) {
    double lo = nextafter(nextafter(cosh(al), -INFINITY), -INFINITY);
    *l = lo < 1.0 ? 1.0 : lo; *h = nextafter(nextafter(cosh(ah), INFINITY), INFINITY); }
  else if (ah <= 0.0) {
    double lo = nextafter(nextafter(cosh(ah), -INFINITY), -INFINITY);
    *l = lo < 1.0 ? 1.0 : lo; *h = nextafter(nextafter(cosh(al), INFINITY), INFINITY); }
  else {
    double top = -al > ah ? -al : ah;
    *l = 1.0; *h = nextafter(nextafter(cosh(top), INFINITY), INFINITY); } }
static void itanh_(double al, double ah, double *l, double *h) {
  double lo = nextafter(nextafter(tanh(al), -INFINITY), -INFINITY);
  double hi = nextafter(nextafter(tanh(ah), INFINITY), INFINITY);
  *l = lo < -1.0 ? -1.0 : lo; *h = hi > 1.0 ? 1.0 : hi; }
static double lmid_(double l, double h) { double m = 0.5 * l + 0.5 * h; return m < l ? l : m > h ? h : m; }
static int lfinv_(int n, const double *a, double *y) {
  double m[n][2 * n]; int i, j, k;
  for (i = 0; i < n; i++) for (j = 0; j < 2 * n; j++) m[i][j] = j < n ? a[i * n + j] : (j - n == i ? 1.0 : 0.0);
  for (k = 0; k < n; k++) { int p = k; double inv;
    for (i = k + 1; i < n; i++) if (fabs(m[i][k]) > fabs(m[p][k])) p = i;
    if (m[p][k] == 0.0) return 1;
    for (j = 0; j < 2 * n; j++) { double x = m[k][j]; m[k][j] = m[p][j]; m[p][j] = x; }
    inv = 1.0 / m[k][k]; for (j = 0; j < 2 * n; j++) m[k][j] *= inv;
    for (i = 0; i < n; i++) if (i != k && m[i][k] != 0.0) { double f = m[i][k];
      for (j = 0; j < 2 * n; j++) m[i][j] -= f * m[k][j]; } }
  for (i = 0; i < n; i++) for (j = 0; j < n; j++) y[i * n + j] = m[i][n + j];
  return 0; }
static void ilsolve_(int n, const double *al, const double *ah, const double *bl, const double *bh,
                     double *xl, double *xh) {
  double am[n * n], rm[n * n], bm[n], xt[n], rl[n], rh[n], zl[n], zh[n];
  double znorm = 0.0, e = 0.0, denom, delta; int i, j, k;
  for (i = 0; i < n * n; i++) am[i] = lmid_(al[i], ah[i]);
  for (i = 0; i < n; i++) bm[i] = lmid_(bl[i], bh[i]);
  if (lfinv_(n, am, rm)) { bad = 4; for (i = 0; i < n; i++) { xl[i] = -INFINITY; xh[i] = INFINITY; } return; }
  for (i = 0; i < n; i++) { double s = 0.0; for (j = 0; j < n; j++) s += rm[i * n + j] * bm[j]; xt[i] = s; }
  for (i = 0; i < n; i++) { double lo = bl[i], hi = bh[i], pl, ph;
    for (j = 0; j < n; j++) { double c = xt[j];
      if (c >= 0.0) { pl = -((-al[i * n + j]) * c); ph = ah[i * n + j] * c; }
      else { pl = -((-ah[i * n + j]) * c); ph = al[i * n + j] * c; }
      SUB(lo, hi, lo, hi, pl, ph) }
    rl[i] = lo; rh[i] = hi; }
  for (i = 0; i < n; i++) { double lo = 0.0, hi = 0.0, pl, ph;
    for (j = 0; j < n; j++) { double c = rm[i * n + j];
      if (c >= 0.0) { pl = -((-rl[j]) * c); ph = rh[j] * c; }
      else { pl = -((-rh[j]) * c); ph = rl[j] * c; }
      ADD(lo, hi, lo, hi, pl, ph) }
    zl[i] = lo; zh[i] = hi;
    znorm = fmax(znorm, fmax(fabs(lo), fabs(hi))); }
  for (i = 0; i < n; i++) { double row = 0.0;
    for (j = 0; j < n; j++) { double el = i == j ? 1.0 : 0.0, eh = el, pl, ph;
      for (k = 0; k < n; k++) { double c = rm[i * n + k];
        if (c >= 0.0) { pl = -((-al[k * n + j]) * c); ph = ah[k * n + j] * c; }
        else { pl = -((-ah[k * n + j]) * c); ph = al[k * n + j] * c; }
        SUB(el, eh, el, eh, pl, ph) }
      row += fmax(fabs(el), fabs(eh)); }
    if (row > e) e = row; }
  denom = -(e - 1.0);
  if (!(e < 1.0) || denom <= 0.0) { bad = 4; for (i = 0; i < n; i++) { xl[i] = -INFINITY; xh[i] = INFINITY; } return; }
  delta = (e / denom) * znorm;
  for (i = 0; i < n; i++) {
    double lo = -((-xt[i]) - zl[i]), hi = xt[i] + zh[i];
    xl[i] = -(delta - lo); xh[i] = hi + delta; } }
"""

C_IMPLICIT = r"""
/* the implicit midpoint rule (decision E10): z1 = z0 + h X((z0 + z1) / 2, tm), by Newton's method in floats, then
   Krawczyk's operator K = z - Y g(z) + (I - Y g'(Z)) (Z - z) inside Z proves one solution for each z0 of the box.
   Under the rounding mode upward. field_ and fjac_ are the world's programs. */
#define PMUL(l, h, al, ah, c) { if ((c) >= 0.0) { l = -((-(al)) * (c)); h = (ah) * (c); } \
  else { l = -((-(ah)) * (c)); h = (al) * (c); } }
static double cmid(double l, double h) { double m = 0.5 * l + 0.5 * h; return m < l ? l : m > h ? h : m; }
static int finv(int n, const double *a, double *y) {
  double m[n][2 * n]; int i, j, k;
  for (i = 0; i < n; i++) for (j = 0; j < 2 * n; j++) m[i][j] = j < n ? a[i * n + j] : (j - n == i ? 1.0 : 0.0);
  for (k = 0; k < n; k++) { int p = k; double inv;
    for (i = k + 1; i < n; i++) if (fabs(m[i][k]) > fabs(m[p][k])) p = i;
    if (m[p][k] == 0.0) return 1;
    for (j = 0; j < 2 * n; j++) { double x = m[k][j]; m[k][j] = m[p][j]; m[p][j] = x; }
    inv = 1.0 / m[k][k]; for (j = 0; j < 2 * n; j++) m[k][j] *= inv;
    for (i = 0; i < n; i++) if (i != k && m[i][k] != 0.0) { double f = m[i][k];
      for (j = 0; j < 2 * n; j++) m[i][j] -= f * m[k][j]; } }
  for (i = 0; i < n; i++) for (j = 0; j < n; j++) y[i * n + j] = m[i][n + j];
  return 0; }
static void newton_matrix(int n, double half, const double *box, double *lo, double *hi, double *jac) {
  int i, j; fjac_(box, jac);
  for (i = 0; i < n; i++) for (j = 0; j < n; j++) { double pl, ph, one = i == j ? 1.0 : 0.0;
    PMUL(pl, ph, jac[2 * (i * n + j)], jac[2 * (i * n + j) + 1], half);
    lo[i * n + j] = -(ph - one); hi[i * n + j] = one - pl; } }
static void implicit_step(int n, double h, const double *s, double *o) {
  double half = 0.5 * h, tm[2], t1[2], c0[n], z[n], at[2 * n + 2], xs[2 * n], r[n], lo[n * n], hi[n * n],
    jac[2 * n * n], g[n * n], y[n * n], c[n], gz[2 * n], kc[2 * n], box[2 * n], out[2 * n], tc, size, last = 1.0;
  int i, j, k, it, inside = 0;
  tm[0] = -((-s[2 * n]) - half); tm[1] = s[2 * n + 1] + half;
  t1[0] = -((-s[2 * n]) - h); t1[1] = s[2 * n + 1] + h;
  for (i = 0; i < n; i++) c0[i] = cmid(s[2 * i], s[2 * i + 1]);
  tc = cmid(tm[0], tm[1]);
  for (i = 0; i < n; i++) at[2 * i] = at[2 * i + 1] = c0[i];
  at[2 * n] = at[2 * n + 1] = tc;
  field_(at, xs);
  for (i = 0; i < n; i++) z[i] = c0[i] + h * cmid(xs[2 * i], xs[2 * i + 1]);
  for (it = 0; it < 60; it++) {
    for (i = 0; i < n; i++) at[2 * i] = at[2 * i + 1] = 0.5 * (c0[i] + z[i]);
    field_(at, xs);
    for (i = 0; i < n; i++) r[i] = z[i] - c0[i] - h * cmid(xs[2 * i], xs[2 * i + 1]);
    newton_matrix(n, half, at, lo, hi, jac);
    for (i = 0; i < n * n; i++) g[i] = cmid(lo[i], hi[i]);
    if (finv(n, g, y)) { bad = 3; return; }
    for (i = 0; i < n; i++) { c[i] = 0.0; for (j = 0; j < n; j++) c[i] += y[i * n + j] * r[j]; }
    size = 0.0;
    for (i = 0; i < n; i++) { z[i] -= c[i]; size = fmax(size, fabs(c[i]) / fmax(fmax(fabs(z[i]), fabs(c0[i])), 1e-300)); }
    if (size <= 4e-16 || (size >= last && size < 1e-10)) break;
    last = size; }
  for (i = 0; i < n; i++) { at[2 * i] = -(0.5 * ((-s[2 * i]) + (-z[i]))); at[2 * i + 1] = 0.5 * (s[2 * i + 1] + z[i]); }
  at[2 * n] = tm[0]; at[2 * n + 1] = tm[1];
  field_(at, xs);
  for (i = 0; i < n; i++) { double pl, ph, l1 = -(s[2 * i + 1] - z[i]);
    PMUL(pl, ph, xs[2 * i], xs[2 * i + 1], h);
    gz[2 * i] = -(ph - l1); gz[2 * i + 1] = (z[i] - s[2 * i]) - pl; }
  for (i = 0; i < n; i++) { double l = z[i], u = z[i], pl, ph, w, tiny;
    for (j = 0; j < n; j++) { PMUL(pl, ph, gz[2 * j], gz[2 * j + 1], y[i * n + j]); l = -(ph - l); u = u - pl; }
    kc[2 * i] = l; kc[2 * i + 1] = u;
    l = fmin(l, z[i]); u = fmax(u, z[i]); w = u - l; tiny = 1e-300 + 0x1p-50 * fabs(z[i]);
    box[2 * i] = -((-l) + w + tiny); box[2 * i + 1] = u + w + tiny; }
  for (it = 0; it < 30 && !inside; it++) {
    for (i = 0; i < n; i++) { at[2 * i] = -(0.5 * ((-s[2 * i]) + (-box[2 * i])));
      at[2 * i + 1] = 0.5 * (s[2 * i + 1] + box[2 * i + 1]); }
    newton_matrix(n, half, at, lo, hi, jac);
    inside = 1;
    for (i = 0; i < n; i++) { double ol = kc[2 * i], oh = kc[2 * i + 1];
      for (j = 0; j < n; j++) { double cl = i == j ? 1.0 : 0.0, ch = cl, pl, ph, dl, dh;
        for (k = 0; k < n; k++) { PMUL(pl, ph, lo[k * n + j], hi[k * n + j], y[i * n + k]); cl = -(ph - cl);
          ch = ch - pl; }
        dl = -(z[j] - box[2 * j]); dh = box[2 * j + 1] - z[j];
        MUL(pl, ph, cl, ch, dl, dh); ADD(ol, oh, ol, oh, pl, ph); }
      out[2 * i] = ol; out[2 * i + 1] = oh;
      if (!(box[2 * i] < ol && oh < box[2 * i + 1])) inside = 0; }
    if (!inside) for (i = 0; i < n; i++) { double l = fmin(box[2 * i], out[2 * i]), u = fmax(box[2 * i + 1],
        out[2 * i + 1]), w = u - l; box[2 * i] = -((-l) + 0.5 * w); box[2 * i + 1] = u + 0.5 * w; } }
  if (!inside) bad = 3;
  for (i = 0; i < 2 * n; i++) o[i] = out[i];
  o[2 * n] = t1[0]; o[2 * n + 1] = t1[1]; }
static void implicit_jacobian(int n, double h, const double *s, double *o) {
  double half = 0.5 * h, z1[2 * n + 2], at[2 * n + 2], lo[n * n], hi[n * n], jac[2 * n * n], g[n * n], y[n * n],
    il[n * n], ih[n * n], top[n], e = 0.0, d;
  int i, j, k;
  implicit_step(n, h, s, z1);
  for (i = 0; i < n; i++) { at[2 * i] = -(0.5 * ((-s[2 * i]) + (-z1[2 * i])));
    at[2 * i + 1] = 0.5 * (s[2 * i + 1] + z1[2 * i + 1]); }
  at[2 * n] = -((-s[2 * n]) - half); at[2 * n + 1] = s[2 * n + 1] + half;
  newton_matrix(n, half, at, lo, hi, jac);
  for (i = 0; i < n * n; i++) g[i] = cmid(lo[i], hi[i]);
  if (finv(n, g, y)) { bad = 3; return; }
  for (i = 0; i < n; i++) { double row = 0.0;
    for (j = 0; j < n; j++) { double el = i == j ? 1.0 : 0.0, eh = el, pl, ph;
      for (k = 0; k < n; k++) { PMUL(pl, ph, lo[k * n + j], hi[k * n + j], y[i * n + k]); el = -(ph - el);
        eh = eh - pl; }
      row += fmax(fabs(el), fabs(eh)); }
    if (row > e) e = row; }
  if (!(e < 0.5)) bad = 3;
  d = e / (-(e - 1.0));
  for (j = 0; j < n; j++) { top[j] = 0.0; for (k = 0; k < n; k++) top[j] = fmax(top[j], fabs(y[k * n + j])); }
  for (i = 0; i < n * n; i++) { double dt = d * top[i % n]; il[i] = -(dt - y[i]); ih[i] = y[i] + dt; }
  for (i = 0; i < n; i++) for (j = 0; j < n; j++) { double al = 0.0, ah = 0.0, pl, ph, ql, qh;
    for (k = 0; k < n; k++) { PMUL(pl, ph, jac[2 * (k * n + j)], jac[2 * (k * n + j) + 1], half);
      if (k == j) { pl = -((-pl) - 1.0); ph = ph + 1.0; }
      MUL(ql, qh, il[i * n + k], ih[i * n + k], pl, ph); ADD(al, ah, al, ah, ql, qh); }
    o[2 * (i * n + j)] = al; o[2 * (i * n + j) + 1] = ah; } }
"""

C_LOHNER = r"""
/* Lohner's method (decision E9): the set {x + A r : r in the box}; x' = mid(m), A' = Q of mid(J A), its columns by
   their reach, r' = [A'^-1] (J A) r + [A'^-1] (m - x'), [A'^-1] = C + F C with C = Q^T, ||F|| <= e / (1 - e),
   e = ||I - C Q||. Under the rounding mode upward. */
#define LOST 1000.0
#define FLOOR 0x1p-40
static double midp(double l, double h) { double m = 0.5 * l + 0.5 * h; return m < l ? l : m > h ? h : m; }
static void hull(int n, const double *x, const double *A, const double *r, double *out) {
  int i, j; for (i = 0; i < n; i++) { double lo = x[i], hi = x[i];
    for (j = 0; j < n; j++) { double pl, ph, a = A[i * n + j];
      MUL(pl, ph, r[2 * j], r[2 * j + 1], a, a); ADD(lo, hi, lo, hi, pl, ph); }
    out[2 * i] = lo; out[2 * i + 1] = hi; } }
static void householder(int n, double *R, double *Q) {
  int i, j, k; double v[n];
  for (i = 0; i < n * n; i++) Q[i] = (i / n == i % n) ? 1.0 : 0.0;
  for (k = 0; k < n - 1; k++) { double norm = 0.0, vn = 0.0;
    for (i = k; i < n; i++) norm += R[i * n + k] * R[i * n + k];
    norm = sqrt(norm); if (norm == 0.0) continue;
    for (i = k; i < n; i++) v[i - k] = R[i * n + k];
    v[0] += v[0] >= 0.0 ? norm : -norm;
    for (i = 0; i < n - k; i++) vn += v[i] * v[i];
    vn = sqrt(vn); if (vn == 0.0) continue;
    for (i = 0; i < n - k; i++) v[i] /= vn;
    for (j = 0; j < n; j++) { double d = 0.0; for (i = 0; i < n - k; i++) d += v[i] * R[(k + i) * n + j];
      for (i = 0; i < n - k; i++) R[(k + i) * n + j] -= 2.0 * v[i] * d; }
    for (i = 0; i < n; i++) { double d = 0.0; for (j = 0; j < n - k; j++) d += Q[i * n + k + j] * v[j];
      for (j = 0; j < n - k; j++) Q[i * n + k + j] -= 2.0 * d * v[j]; } } }
static void advance(int n, double *x, double *A, double *r, const double *m, const double *J, double *u,
                    double *growth) {
  double B[2 * n * n], M[n * n], Q[n * n], Ci[2 * n * n], z[2 * n], xn[n], reach[n], top[n], rn[2 * n], w[n];
  double e = 0.0, d, size = 0.0; int i, j, k, order[n];
  for (i = 0; i < n; i++) { xn[i] = midp(m[2 * i], m[2 * i + 1]);
    z[2 * i] = -(xn[i] - m[2 * i]); z[2 * i + 1] = m[2 * i + 1] - xn[i]; }
  for (i = 0; i < n; i++) for (j = 0; j < n; j++) { double lo = 0.0, hi = 0.0, pl, ph;
    for (k = 0; k < n; k++) { double a = A[k * n + j];
      MUL(pl, ph, J[2 * (i * n + k)], J[2 * (i * n + k) + 1], a, a); ADD(lo, hi, lo, hi, pl, ph); }
    B[2 * (i * n + j)] = lo; B[2 * (i * n + j) + 1] = hi; }
  for (j = 0; j < n; j++) { double s = 0.0; for (i = 0; i < n; i++) { double b = midp(B[2 * (i * n + j)],
      B[2 * (i * n + j) + 1]); s += b * b; }
    reach[j] = sqrt(s) * fmax(fabs(r[2 * j]), fabs(r[2 * j + 1])); order[j] = j; }
  for (i = 1; i < n; i++) for (j = i; j > 0 && reach[order[j]] > reach[order[j - 1]]; j--) {
    int o = order[j]; order[j] = order[j - 1]; order[j - 1] = o; }
  for (i = 0; i < n; i++) for (j = 0; j < n; j++)
    M[i * n + j] = midp(B[2 * (i * n + order[j])], B[2 * (i * n + order[j]) + 1]);
  householder(n, M, Q);
  for (i = 0; i < n; i++) { double row = 0.0;
    for (j = 0; j < n; j++) { double lo = i == j ? 1.0 : 0.0, hi = lo;
      for (k = 0; k < n; k++) { double c = Q[k * n + i], q = Q[k * n + j]; lo = -((-lo) + c * q);
        hi = hi - (-((-c) * q)); }
      row += fmax(fabs(lo), fabs(hi)); }
    if (row > e) e = row; }
  if (e >= 0.5) bad = 2;
  d = e / (-(e - 1.0));
  for (j = 0; j < n; j++) { top[j] = 0.0; for (k = 0; k < n; k++) top[j] = fmax(top[j], fabs(Q[j * n + k])); }
  for (i = 0; i < n; i++) for (j = 0; j < n; j++) { double c = Q[j * n + i], dc = d * top[j];
    Ci[2 * (i * n + j)] = -(dc - c); Ci[2 * (i * n + j) + 1] = c + dc; }
  for (i = 0; i < n; i++) { double lo = 0.0, hi = 0.0, pl, ph;
    for (j = 0; j < n; j++) { double cl = 0.0, ch = 0.0;
      for (k = 0; k < n; k++) { MUL(pl, ph, Ci[2 * (i * n + k)], Ci[2 * (i * n + k) + 1], B[2 * (k * n + j)],
          B[2 * (k * n + j) + 1]); ADD(cl, ch, cl, ch, pl, ph); }
      MUL(pl, ph, cl, ch, r[2 * j], r[2 * j + 1]); ADD(lo, hi, lo, hi, pl, ph);
      MUL(pl, ph, Ci[2 * (i * n + j)], Ci[2 * (i * n + j) + 1], z[2 * j], z[2 * j + 1]); ADD(lo, hi, lo, hi, pl, ph); }
    rn[2 * i] = lo; rn[2 * i + 1] = hi; }
  for (i = 0; i < n; i++) { w[i] = 0.0;
    for (k = 0; k < n; k++) w[i] += midp(J[2 * (i * n + k)], J[2 * (i * n + k) + 1]) * u[k];
    size += w[i] * w[i]; }
  size = sqrt(size);
  if (size > 0.0) { *growth += log(size); for (i = 0; i < n; i++) u[i] = w[i] / size; }
  for (i = 0; i < n; i++) { x[i] = xn[i]; r[2 * i] = rn[2 * i]; r[2 * i + 1] = rn[2 * i + 1]; }
  for (i = 0; i < n * n; i++) A[i] = Q[i]; }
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
        elif op == "exp":
            lines.append(f"  iexp_(l[{a[0]}], h[{a[0]}], &l[{i}], &h[{i}]);")
        elif op == "log":
            lines.append(f"  ilog_(l[{a[0]}], h[{a[0]}], &l[{i}], &h[{i}]);")
        elif op in ("sin", "cos"):
            lines.append(f"  trig(l[{a[0]}], h[{a[0]}], {1 if op == 'sin' else 0}, &l[{i}], &h[{i}]);")
        elif op in ("tan", "atan", "sinh", "cosh", "tanh"):
            lines.append(f"  i{op}_(l[{a[0]}], h[{a[0]}], &l[{i}], &h[{i}]);")
        elif op == "atan2":
            lines.append(f"  iatan2_(l[{a[0]}], h[{a[0]}], l[{a[1]}], h[{a[1]}], &l[{i}], &h[{i}]);")
        elif op == "lsolve":
            n = a[0]
            m_idx = a[1 : 1 + n * n]
            r_idx = a[1 + n * n : 1 + n * n + n]
            al_s = ", ".join(f"l[{k}]" for k in m_idx)
            ah_s = ", ".join(f"h[{k}]" for k in m_idx)
            bl_s = ", ".join(f"l[{k}]" for k in r_idx)
            bh_s = ", ".join(f"h[{k}]" for k in r_idx)
            lines.append(
                f"  double ls_xl_{i}[{n}], ls_xh_{i}[{n}]; "
                f"{{ const double al_[] = {{{al_s}}}; const double ah_[] = {{{ah_s}}}; "
                f"const double bl_[] = {{{bl_s}}}; const double bh_[] = {{{bh_s}}}; "
                f"ilsolve_({n}, al_, ah_, bl_, bh_, ls_xl_{i}, ls_xh_{i}); }} "
                f"l[{i}] = ls_xl_{i}[0]; h[{i}] = ls_xh_{i}[0];"
            )
        elif op == "lget":
            src, k = a
            lines.append(f"  l[{i}] = ls_xl_{src}[{k}]; h[{i}] = ls_xh_{src}[{k}];")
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
    for name, program in _programs(emitted):
        parts.append(_c_function(name, program))
    if emitted.field is not None:
        parts.append(C_IMPLICIT)
        parts.append(f"static void step_(const double *s, double *o) {{ implicit_step({len(emitted.state) - 1}, "
                     f"{emitted.h.hex()}, s, o); }}")
        parts.append(f"static void jacobian_(const double *s, double *o) {{ implicit_jacobian("
                     f"{len(emitted.state) - 1}, {emitted.h.hex()}, s, o); }}")
    for k, (_, program) in enumerate(emitted.phases[1:], start=1):  # a later phase's step (a force begun or ended)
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
    if emitted.jacobian is not None:
        nc, blocks = len(emitted.state) - 1, emitted.blocks()
        parts.append(C_LOHNER)
        parts.append(f"""
static const int BI[] = {{{", ".join(str(g) for b in blocks for g in b)}}};
static const int BN[] = {{{", ".join(str(len(b)) for b in blocks)}}};
int lsteps(double *x, double *A, double *r, double *t, double *u, double *growth, const double *start, int n,
           double *states, double *seen) {{
  int old = fegetround(), i, j, b, k, l, off, offa; double spare = 0.0;
  double point[{width}], box[{width}], next[{width}], naive[{width}], jac[{2 * nc * nc}], mb[{2 * nc}],
    jb[{2 * nc * nc}], hb[{2 * nc}], *out;
  bad = 0; fesetround(FE_UPWARD);
  for (i = 0; i < n; i++) {{
    out = states + i * {width};
    for (b = 0, off = 0, offa = 0; b < {len(blocks)}; off += BN[b], offa += BN[b] * BN[b], b++) {{
      hull(BN[b], x + off, A + offa, r + 2 * off, hb);
      for (k = 0; k < BN[b]; k++) {{ j = BI[off + k]; point[2 * j] = point[2 * j + 1] = x[off + k];
        box[2 * j] = hb[2 * k]; box[2 * j + 1] = hb[2 * k + 1]; }} }}
    point[{2 * nc}] = box[{2 * nc}] = t[0]; point[{2 * nc + 1}] = box[{2 * nc + 1}] = t[1];
    step_(point, next); jacobian_(box, jac); step_(i ? states + (i - 1) * {width} : start, naive);
    if (bad) break;
    for (b = 0, off = 0, offa = 0; b < {len(blocks)}; off += BN[b], offa += BN[b] * BN[b], b++) {{
      int nb = BN[b], restart = 0;
      for (k = 0; k < nb; k++) {{ j = BI[off + k]; mb[2 * k] = next[2 * j]; mb[2 * k + 1] = next[2 * j + 1];
        for (l = 0; l < nb; l++) {{ int g = BI[off + l];
          jb[2 * (k * nb + l)] = jac[2 * (j * {nc} + g)]; jb[2 * (k * nb + l) + 1] = jac[2 * (j * {nc} + g) + 1]; }} }}
      advance(nb, x + off, A + offa, r + 2 * off, mb, jb, u + off, growth[2 * b + 1] == 0.0 ? growth + 2 * b : &spare);
      hull(nb, x + off, A + offa, r + 2 * off, hb);
      for (k = 0; k < nb; k++) {{ j = BI[off + k];
        if (!(hb[2 * k + 1] - hb[2 * k] <= LOST * (naive[2 * j + 1] - naive[2 * j])
              + FLOOR * (fabs(naive[2 * j]) + fabs(naive[2 * j + 1])))) restart = 1; }}
      if (restart) for (k = 0; k < nb; k++) {{ j = BI[off + k]; x[off + k] = midp(naive[2 * j], naive[2 * j + 1]);
        r[2 * (off + k)] = -(x[off + k] - naive[2 * j]); r[2 * (off + k) + 1] = naive[2 * j + 1] - x[off + k];
        for (l = 0; l < nb; l++) A[offa + k * nb + l] = k == l ? 1.0 : 0.0;
        hb[2 * k] = naive[2 * j]; hb[2 * k + 1] = naive[2 * j + 1]; }}
      if (restart && growth[2 * b + 1] == 0.0) growth[2 * b + 1] = next[{2 * nc}];
      for (k = 0; k < nb; k++) {{ j = BI[off + k]; out[2 * j] = fmax(hb[2 * k], naive[2 * j]);
        out[2 * j + 1] = fmin(hb[2 * k + 1], naive[2 * j + 1]); }} }}
    t[0] = next[{2 * nc}]; t[1] = next[{2 * nc + 1}];
    out[{2 * nc}] = t[0]; out[{2 * nc + 1}] = t[1];
    observe_(out, seen + i * {seen});
    if (bad) break; }}
  fesetround(old); return bad ? i + 1 : 0; }}
""")
    return "\n".join(parts)


def cache_dir():
    found = Path(tempfile.gettempdir()) / "physics-engine-emit"
    found.mkdir(parents=True, exist_ok=True)
    return found


def c_flags(emitted):
    """FLAGS, with -O1 for a program of more than 8000 operations and -O0 above 30000: cc's -O2 takes minutes on one
    function of 70000 lines (the triple pendulum's adjugate), and its gain there is small (decision E11)."""
    size = sum(len(p.code) for _, p in _programs(emitted))
    level = "-O2" if size <= 8000 else "-O1" if size <= 30000 else "-O0"
    return [level if f == "-O2" else f for f in FLAGS]


def build_c(emitted):
    """The shared library of the world's C, built once a source: cached by the hash of its source and flags."""
    return codegen.compile_shared(
        c_source(emitted),
        flags=c_flags(emitted),
        cache_dir=cache_dir(),
        prefix="world",
    )


class CRunner:
    def __init__(self, emitted, enclosure="lohner"):
        self.library = codegen.load_shared(build_c(emitted))
        self.width, self.seen = 2 * len(emitted.state), 2 * len(emitted.observe.outputs)
        self.start_width = 2 * len(emitted.init.inputs)
        self.nc = len(emitted.state) - 1
        array = ctypes.POINTER(ctypes.c_double)
        self.library.init.argtypes = [array, array]
        self.library.steps.argtypes = [array, ctypes.c_int, ctypes.c_long, array, array]
        self.done = 0  # the steps taken since init
        self.lohner = enclosure == "lohner" and emitted.jacobian is not None and len(emitted.phases) == 1
        self.blocks = emitted.blocks()
        if self.lohner:
            self.library.lsteps.argtypes = [array] * 7 + [ctypes.c_int, array, array]
        self.carry = None

    def init(self, start):
        self.done = 0
        values = (ctypes.c_double * self.start_width)(*[x for v in start for x in (v, v)])
        state = (ctypes.c_double * self.width)()
        if self.library.init(values, state):
            raise ArithmeticError("the emitted start divided by a range holding 0, took a root below 0, or failed a "
                                  "guard")
        state = list(state)
        if self.lohner:
            starts = [emit_runtime.Lohner([state[2 * g + e] for g in b for e in (0, 1)], len(b))
                      for b in self.blocks]
            nc, d = self.nc, ctypes.c_double
            size = sum(len(b) ** 2 for b in self.blocks)
            self.carry = ((d * nc)(*[v for c in starts for v in c.x]),
                          (d * size)(*[v for c in starts for row in c.a for v in row]),
                          (d * (2 * nc))(*[v for c in starts for pair in c.r for v in pair]), (d * 2)(*state[-2:]),
                          (d * nc)(*[v for c in starts for v in c.u]), (d * (2 * len(self.blocks)))())
        return state

    def growth(self):
        g = list(self.carry[5]) if self.carry is not None else None
        return None if g is None else [(g[2 * b], g[2 * b + 1]) for b in range(len(self.blocks))]

    def steps(self, state, n):
        s = (ctypes.c_double * self.width)(*state)
        states = (ctypes.c_double * (self.width * n))()
        seen = (ctypes.c_double * (self.seen * n))()
        if self.lohner:
            failed = self.library.lsteps(*self.carry, s, n, states, seen)
        else:
            failed = self.library.steps(s, n, self.done, states, seen)
        self.done += n
        if failed:
            raise ArithmeticError(f"the emitted step {failed} divided by a range holding 0, took a root below 0, "
                                  "failed a guard, or failed Krawczyk's test (an implicit step not proven unique)")
        w, k = self.width, self.seen
        flat, obs = list(states), list(seen)
        return [flat[i * w:(i + 1) * w] for i in range(n)], [obs[i * k:(i + 1) * k] for i in range(n)]


BACKENDS = {"emitted-py": (python_source, PythonRunner), "emitted-c": (c_source, CRunner)}


# ---- the run ---------------------------------------------------------------------------------------------------------


class Run:
    """An emitted run: the times, the states and the watched quantities after each step, the watches' windows."""

    def __init__(self, emitted, states, seen, windows, stopped, growth=None):
        self.emitted, self.states, self.seen, self.windows, self.stopped = emitted, states, seen, windows, stopped
        self.growth = growth  # each block's (ln of its tangent's growth, the time its frame was lost or 0)

    def lyapunov(self):
        """[(the block's coordinates, its largest Lyapunov exponent per second, the time T_lost its frame was
        lost or None)]. The exponent is ln |u(T)| / T for a tangent u carried by mid(J), the step's Jacobian over the
        frame's hull, up to T_lost (after it the hull is the plain box and mid(J) no longer follows one motion)."""
        end = self.states[-1][-1]
        if self.growth is None or end <= 0.0:
            return []
        state, out = self.emitted.state, []
        for b, (g, lost) in zip(self.emitted.blocks(), self.growth):
            span = lost or end
            out.append(([state[k] for k in b], g / span if span > 0.0 else 0.0, lost or None))
        return out


CHUNK = 512


def run(emitted, backend="emitted-py", limit=10_000_000, enclosure="lohner"):
    """Run an emitted world to its stop. A watch `X reaches v` fires in the window [t_a, t_b]: t_a the last time X - v
    is surely on its first side, t_b the first time after it is surely on the other (decision E5)."""
    runner = BACKENDS[backend][1](emitted, enclosure)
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
    return Run(emitted, states, seen, windows, stopped, runner.growth())


# ---- float kernels: one Program as plain C doubles (many rays, no enclosure) -----------------------------------------


def c_float_function(name, program):
    """The program as a C function of doubles, `static inline void name(const double *s, double *o)`. No enclosure:
    for kernels whose error is estimated apart (the ray tracer's step-size test). A constant that is not a float
    takes the float nearest it (its pair's lower end and upper end are one step apart)."""
    lines = [f"static inline void {name}(const double *s, double *o) {{"]
    for i, ins in enumerate(program.code):
        op, a = ins[0], ins[1:]
        v = f"  const double v{i} ="
        if op == "in":
            lines.append(f"{v} s[{program.inputs.index(a[0])}];")
        elif op == "k":
            lines.append(f"{v} {(a[0] if a[0] == a[1] else 0.5 * (a[0] + a[1])).hex()};")
        elif op in ("add", "sub", "mul", "div"):
            sym = {"add": "+", "sub": "-", "mul": "*", "div": "/"}[op]
            lines.append(f"{v} v{a[0]} {sym} v{a[1]};")
        elif op == "neg":
            lines.append(f"{v} -v{a[0]};")
        elif op == "sqr":
            lines.append(f"{v} v{a[0]} * v{a[0]};")
        elif op in ("sqrt", "sin", "cos", "tan", "atan", "sinh", "cosh", "tanh", "exp", "log"):
            lines.append(f"{v} {op}(v{a[0]});")
        elif op == "atan2":
            lines.append(f"{v} atan2(v{a[0]}, v{a[1]});")
        elif op == "guard":
            lines.append(f"{v} v{a[0]};")
        else:
            raise ValueError(f"no C for {op}")
    for k, o in enumerate(program.outputs):
        lines.append(f"  o[{k}] = v{o};")
    lines.append("}")
    return "\n".join(lines)


def _openmp_flags(flags):
    """-fopenmp as this compiler takes it: Apple's clang has no -fopenmp of its own and takes Homebrew's libomp
    through the preprocessor; with no OpenMP at all the flag is dropped and the kernels run on one core (the
    pragmas are then ignored, the results the same)."""
    return codegen.resolve_openmp_flags(flags)


def build_float_library(text, flags=tuple(codegen.FLOAT_FLAGS)):
    """A shared library of float-kernel C (plain doubles), cached by the hash of its source."""
    return codegen.build_float_library(text, flags=flags, cache_dir=cache_dir())


RK4_FLOAT = """
/* classical RK4 of y' = F(y), y = (q0..q3, v0..v3), n steps of h, every state written to out (8 doubles a step) */
int rk4(double *y, double h, long n, double *out) {
  double k1[8], k2[8], k3[8], k4[8], t[8]; long i; int j;
  for (i = 0; i < n; i++) {
    rates(y, k1); for (j = 0; j < 8; j++) t[j] = y[j] + 0.5 * h * k1[j];
    rates(t, k2); for (j = 0; j < 8; j++) t[j] = y[j] + 0.5 * h * k2[j];
    rates(t, k3); for (j = 0; j < 8; j++) t[j] = y[j] + h * k3[j];
    rates(t, k4);
    for (j = 0; j < 8; j++) { y[j] += h / 6.0 * (k1[j] + 2.0 * k2[j] + 2.0 * k3[j] + k4[j]); out[8 * i + j] = y[j]; }
    for (j = 0; j < 8; j++) if (!(y[j] == y[j])) return (int)(i + 1);
  }
  return 0; }
"""

DOPRI_FLOAT = """
/* Dormand-Prince 5(4) of y' = F(y) with the step chosen by the embedded error (Hairer, Norsett and Wanner, Solving
   ODEs I, section II.5): rows (lambda, y0..y7) of each accepted step written to out; returns the rows written */
static const double DA[7][6] = {{0}, {1.0/5}, {3.0/40, 9.0/40}, {44.0/45, -56.0/15, 32.0/9},
  {19372.0/6561, -25360.0/2187, 64448.0/6561, -212.0/729},
  {9017.0/3168, -355.0/33, 46732.0/5247, 49.0/176, -5103.0/18656},
  {35.0/384, 0.0, 500.0/1113, 125.0/192, -2187.0/6784, 11.0/84}};
static const double DE[7] = {71.0/57600, 0.0, -71.0/16695, 71.0/1920, -17253.0/339200, 22.0/525, -1.0/40};
long dopri(double *y, double h, double lam_end, double rtol, double atol, long cap, double *out) {
  double k[7][8], t[8], yn[8], lam = 0.0, err, s, fac; long rows = 0; int i, j, st;
  rates(y, k[0]);
  while (lam < lam_end && rows < cap) {
    if (lam + h > lam_end) h = lam_end - lam;
    for (st = 1; st < 7; st++) {
      for (j = 0; j < 8; j++) { s = y[j]; for (i = 0; i < st; i++) s += h * DA[st][i] * k[i][j]; t[j] = s; }
      rates(t, k[st]); }
    for (j = 0; j < 8; j++) yn[j] = t[j];  /* stage 7 is the 5th-order solution (FSAL) */
    err = 0.0;
    for (j = 0; j < 8; j++) { double e = 0.0, sc;
      for (i = 0; i < 7; i++) e += DE[i] * k[i][j];
      e *= h; sc = atol + rtol * fmax(fabs(y[j]), fabs(yn[j])); if (fabs(e) / sc > err) err = fabs(e) / sc; }
    if (!(err == err)) return -rows - 1;
    if (err <= 1.0) {
      lam += h; for (j = 0; j < 8; j++) { y[j] = yn[j]; k[0][j] = k[6][j]; }
      out[9 * rows] = lam; for (j = 0; j < 8; j++) out[9 * rows + 1 + j] = y[j]; rows++; }
    fac = err > 0.0 ? 0.9 * pow(err, -0.2) : 5.0; if (fac > 5.0) fac = 5.0; if (fac < 0.2) fac = 0.2;
    h *= fac; }
  return rows; }
"""

WASM_PRELUDE = r"""
#include <math.h>
/* Portable IEEE 754 binary64 outward-rounded interval prelude for wasm32 (no <fenv.h> required). */
#if defined(__wasm__)
#define WASM_EXPORT(name) __attribute__((export_name(#name)))
#else
#define WASM_EXPORT(name)
#endif
static int bad;
static double mn4(double a, double b, double c, double d) {
  double m = a; if (b < m) m = b; if (c < m) m = c; if (d < m) m = d; return m; }
static double mx4(double a, double b, double c, double d) {
  double m = a; if (b > m) m = b; if (c > m) m = c; if (d > m) m = d; return m; }
#define ADD(l, h, al, ah, bl, bh) { l = nextafter((al) + (bl), -INFINITY); h = nextafter((ah) + (bh), INFINITY); }
#define SUB(l, h, al, ah, bl, bh) { l = nextafter((al) - (bh), -INFINITY); h = nextafter((ah) - (bl), INFINITY); }
#define MUL(l, h, al, ah, bl, bh) { \
  double p1 = (al) * (bl), p2 = (al) * (bh), p3 = (ah) * (bl), p4 = (ah) * (bh); \
  l = nextafter(mn4(p1, p2, p3, p4), -INFINITY); h = nextafter(mx4(p1, p2, p3, p4), INFINITY); }
#define DIV(l, h, al, ah, bl, bh) { if ((bl) <= 0.0 && (bh) >= 0.0) bad = 1; \
  double p1 = (al) / (bl), p2 = (al) / (bh), p3 = (ah) / (bl), p4 = (ah) / (bh); \
  l = nextafter(mn4(p1, p2, p3, p4), -INFINITY); h = nextafter(mx4(p1, p2, p3, p4), INFINITY); }
static void isqr(double al, double ah, double *l, double *h) {
  if (al >= 0.0) { *l = nextafter(al * al, -INFINITY); if (*l < 0.0) *l = 0.0; *h = nextafter(ah * ah, INFINITY); }
  else if (ah <= 0.0) { *l = nextafter(ah * ah, -INFINITY); if (*l < 0.0) *l = 0.0; *h = nextafter(al * al, INFINITY); }
  else { double m = al * al > ah * ah ? al * al : ah * ah; *l = 0.0; *h = nextafter(m, INFINITY); } }
static void isqrt_(double al, double ah, double *l, double *h) {
  if (ah < 0.0) bad = 1;
  if (al < 0.0) al = 0.0;
  *l = nextafter(sqrt(al), -INFINITY); if (*l < 0.0) *l = 0.0; *h = nextafter(sqrt(ah), INFINITY); }
static void iexp_(double al, double ah, double *l, double *h) {
  double lo = nextafter(nextafter(exp(al), -INFINITY), -INFINITY);
  *l = lo < 0.0 ? 0.0 : lo; *h = nextafter(nextafter(exp(ah), INFINITY), INFINITY); }
static void ilog_(double al, double ah, double *l, double *h) {
  if (al <= 0.0) { bad = 1; *l = -INFINITY; *h = INFINITY; return; }
  *l = nextafter(nextafter(log(al), -INFINITY), -INFINITY); *h = nextafter(nextafter(log(ah), INFINITY), INFINITY); }
static const double PI2_LO = 0x1.921fb54442d18p+0, PI2_HI = 0x1.921fb54442d19p+0;
static void series(double rl, double rh, int sine, double *l, double *h) {
  double sl, sh, al = 1.0, ah = 1.0, pl, ph; int n, terms = sine ? 8 : 9, degree, k; double m, tail = 1.0;
  isqr(rl, rh, &sl, &sh);
  for (n = terms; n >= 1; n--) {
    double d = sine ? (double)((2 * n) * (2 * n + 1)) : (double)((2 * n - 1) * (2 * n));
    MUL(pl, ph, sl, sh, al, ah);
    pl = nextafter(pl / d, -INFINITY); ph = nextafter(ph / d, INFINITY);
    al = nextafter(1.0 - ph, -INFINITY); ah = nextafter(1.0 - pl, INFINITY); }
  if (sine) { double xl, xh; MUL(xl, xh, rl, rh, al, ah); al = xl; ah = xh; }
  m = fabs(rl) > fabs(rh) ? fabs(rl) : fabs(rh);
  degree = sine ? 2 * terms + 3 : 2 * terms + 2;
  for (k = 1; k <= degree; k++) tail = nextafter(nextafter(tail * m, INFINITY) / (double)k, INFINITY);
  *l = nextafter(al - tail, -INFINITY); *h = nextafter(ah + tail, INFINITY); }
static void at(double x, int sine, double *l, double *h) {
  double k = round(x / PI2_LO), kl, kh, rl, rh; long q;
  if (k >= 0) { kl = nextafter(k * PI2_LO, -INFINITY); kh = nextafter(k * PI2_HI, INFINITY); }
  else { kl = nextafter(k * PI2_HI, -INFINITY); kh = nextafter(k * PI2_LO, INFINITY); }
  rl = nextafter(x - kh, -INFINITY); rh = nextafter(x - kl, INFINITY);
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
static void itan_(double al, double ah, double *l, double *h) {
  double sl, sh, cl, ch;
  trig(al, ah, 1, &sl, &sh); trig(al, ah, 0, &cl, &ch);
  DIV(*l, *h, sl, sh, cl, ch) }
static void iatan_(double al, double ah, double *l, double *h) {
  *l = nextafter(nextafter(atan(al), -INFINITY), -INFINITY);
  *h = nextafter(nextafter(atan(ah), INFINITY), INFINITY); }
static void iatan2_(double yl, double yh, double xl, double xh, double *l, double *h) {
  if (xl <= 0.0 && xh >= 0.0 && yl <= 0.0 && yh >= 0.0) { bad = 1; *l = -4.0; *h = 4.0; return; }
  if (xl > 0.0 || yl > 0.0 || yh < 0.0) {
    double c1 = atan2(yl, xl), c2 = atan2(yl, xh), c3 = atan2(yh, xl), c4 = atan2(yh, xh);
    double mn = fmin(fmin(c1, c2), fmin(c3, c4)), mx = fmax(fmax(c1, c2), fmax(c3, c4));
    *l = nextafter(nextafter(mn, -INFINITY), -INFINITY);
    *h = nextafter(nextafter(mx, INFINITY), INFINITY);
    return; }
  double pi_hi = nextafter(nextafter(3.14159265358979323846, INFINITY), INFINITY);
  *l = -pi_hi; *h = pi_hi; }
static void isinh_(double al, double ah, double *l, double *h) {
  *l = nextafter(nextafter(sinh(al), -INFINITY), -INFINITY);
  *h = nextafter(nextafter(sinh(ah), INFINITY), INFINITY); }
static void icosh_(double al, double ah, double *l, double *h) {
  if (al >= 0.0) {
    double lo = nextafter(nextafter(cosh(al), -INFINITY), -INFINITY);
    *l = lo < 1.0 ? 1.0 : lo; *h = nextafter(nextafter(cosh(ah), INFINITY), INFINITY); }
  else if (ah <= 0.0) {
    double lo = nextafter(nextafter(cosh(ah), -INFINITY), -INFINITY);
    *l = lo < 1.0 ? 1.0 : lo; *h = nextafter(nextafter(cosh(al), INFINITY), INFINITY); }
  else {
    double top = -al > ah ? -al : ah;
    *l = 1.0; *h = nextafter(nextafter(cosh(top), INFINITY), INFINITY); } }
static void itanh_(double al, double ah, double *l, double *h) {
  double lo = nextafter(nextafter(tanh(al), -INFINITY), -INFINITY);
  double hi = nextafter(nextafter(tanh(ah), INFINITY), INFINITY);
  *l = lo < -1.0 ? -1.0 : lo; *h = hi > 1.0 ? 1.0 : hi; }
static double lmid_(double l, double h) { double m = 0.5 * l + 0.5 * h; return m < l ? l : m > h ? h : m; }
static int lfinv_(int n, const double *a, double *y) {
  double m[n][2 * n]; int i, j, k;
  for (i = 0; i < n; i++) for (j = 0; j < 2 * n; j++) m[i][j] = j < n ? a[i * n + j] : (j - n == i ? 1.0 : 0.0);
  for (k = 0; k < n; k++) { int p = k; double inv;
    for (i = k + 1; i < n; i++) if (fabs(m[i][k]) > fabs(m[p][k])) p = i;
    if (m[p][k] == 0.0) return 1;
    for (j = 0; j < 2 * n; j++) { double x = m[k][j]; m[k][j] = m[p][j]; m[p][j] = x; }
    inv = 1.0 / m[k][k]; for (j = 0; j < 2 * n; j++) m[k][j] *= inv;
    for (i = 0; i < n; i++) if (i != k && m[i][k] != 0.0) { double f = m[i][k];
      for (j = 0; j < 2 * n; j++) m[i][j] -= f * m[k][j]; } }
  for (i = 0; i < n; i++) for (j = 0; j < n; j++) y[i * n + j] = m[i][n + j];
  return 0; }
static void ilsolve_(int n, const double *al, const double *ah, const double *bl, const double *bh,
                     double *xl, double *xh) {
  double am[n * n], rm[n * n], bm[n], xt[n], rl[n], rh[n], zl[n], zh[n];
  double znorm = 0.0, e = 0.0, denom, delta; int i, j, k;
  for (i = 0; i < n * n; i++) am[i] = lmid_(al[i], ah[i]);
  for (i = 0; i < n; i++) bm[i] = lmid_(bl[i], bh[i]);
  if (lfinv_(n, am, rm)) { bad = 4; for (i = 0; i < n; i++) { xl[i] = -INFINITY; xh[i] = INFINITY; } return; }
  for (i = 0; i < n; i++) { double s = 0.0; for (j = 0; j < n; j++) s += rm[i * n + j] * bm[j]; xt[i] = s; }
  for (i = 0; i < n; i++) { double lo = bl[i], hi = bh[i], pl, ph;
    for (j = 0; j < n; j++) { double c = xt[j];
      if (c >= 0.0) { pl = nextafter(al[i * n + j] * c, -INFINITY); ph = nextafter(ah[i * n + j] * c, INFINITY); }
      else { pl = nextafter(ah[i * n + j] * c, -INFINITY); ph = nextafter(al[i * n + j] * c, INFINITY); }
      SUB(lo, hi, lo, hi, pl, ph) }
    rl[i] = lo; rh[i] = hi; }
  for (i = 0; i < n; i++) { double lo = 0.0, hi = 0.0, pl, ph;
    for (j = 0; j < n; j++) { double c = rm[i * n + j];
      if (c >= 0.0) { pl = nextafter(rl[j] * c, -INFINITY); ph = nextafter(rh[j] * c, INFINITY); }
      else { pl = nextafter(rh[j] * c, -INFINITY); ph = nextafter(rl[j] * c, INFINITY); }
      ADD(lo, hi, lo, hi, pl, ph) }
    zl[i] = lo; zh[i] = hi;
    znorm = fmax(znorm, fmax(fabs(lo), fabs(hi))); }
  for (i = 0; i < n; i++) { double row = 0.0;
    for (j = 0; j < n; j++) { double el = i == j ? 1.0 : 0.0, eh = el, pl, ph;
      for (k = 0; k < n; k++) { double c = rm[i * n + k];
        if (c >= 0.0) { pl = nextafter(al[k * n + j] * c, -INFINITY); ph = nextafter(ah[k * n + j] * c, INFINITY); }
        else { pl = nextafter(ah[k * n + j] * c, -INFINITY); ph = nextafter(al[k * n + j] * c, INFINITY); }
        SUB(el, eh, el, eh, pl, ph) }
      row = nextafter(row + fmax(fabs(el), fabs(eh)), INFINITY); }
    if (row > e) e = row; }
  denom = nextafter(1.0 - e, -INFINITY);
  if (!(e < 1.0) || denom <= 0.0) { bad = 4; for (i = 0; i < n; i++) { xl[i] = -INFINITY; xh[i] = INFINITY; } return; }
  delta = nextafter(nextafter(e / denom, INFINITY) * znorm, INFINITY);
  for (i = 0; i < n; i++) {
    xl[i] = nextafter(nextafter(xt[i] + zl[i], -INFINITY) - delta, -INFINITY);
    xh[i] = nextafter(nextafter(xt[i] + zh[i], INFINITY) + delta, INFINITY); } }
"""


def wasm_source(emitted):
    """Portable C99/WebAssembly source with nextafter outward-rounded interval arithmetic."""
    width, seen = 2 * len(emitted.state), 2 * len(emitted.observe.outputs)
    parts = [f"/* wasm32 interval kernel for {emitted.name}: {emitted.method}, h = {emitted.h!r} s */", WASM_PRELUDE]
    for name, program in _programs(emitted):
        parts.append(_c_function(name, program))
    if emitted.field is not None:
        parts.append(C_IMPLICIT)
        parts.append(f"static void step_(const double *s, double *o) {{ implicit_step({len(emitted.state) - 1}, "
                     f"{emitted.h.hex()}, s, o); }}")
    for k, (_, program) in enumerate(emitted.phases[1:], start=1):
        parts.append(_c_function(f"step{k}", program))
    choose = "".join(f"    if (first + i >= {first}L) step{k}_(state, next); else\n"
                     for k, (first, _) in reversed(list(enumerate(emitted.phases[1:], start=1))))
    parts.append(f"""
WASM_EXPORT(state_width) int state_width(void) {{ return {width}; }}
WASM_EXPORT(seen_width) int seen_width(void) {{ return {seen}; }}
WASM_EXPORT(init) int init(const double *start, double *state) {{
  bad = 0; init_(start, state); return bad; }}
WASM_EXPORT(steps) int steps(double *state, int n, long first, double *states, double *seen) {{
  int i, j; double next[{width}]; bad = 0;
  for (i = 0; i < n; i++) {{
{choose}    step_(state, next);
    for (j = 0; j < {width}; j++) {{ state[j] = next[j]; states[i * {width} + j] = next[j]; }}
    observe_(state, seen + i * {seen});
    if (bad) break; }}
  return bad ? i + 1 : 0; }}
""")
    return "\n".join(parts)
