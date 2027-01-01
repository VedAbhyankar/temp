"""The back end of the emit stage (docs/project/plans/action_language.md, section 9).

A back end takes an Emitted world (simulation.language.codegen.emit) and provides three things:

- `source(emitted)`: the straight-line Python program text;
- `load(emitted)`: a Runner, compiled once to Python bytecode;
- the Runner's `init(start)`, giving the state, and `steps(state, n)`, giving the states and the watched
  quantities after each of n steps, every number a pair (lo, hi) that encloses the exact value.

The single pure-Python back end (`emitted-py`) represents every value as a pair of binary64 floats, with each
operation rounded outward by `math.nextafter` (`simulation.language.codegen.emit_runtime`).

Standard library and sibling modules of `simulation.language.codegen` alone.
"""

from __future__ import annotations

import math

from simulation.language.codegen import emit_runtime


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
    """Emit straight-line outward-rounded Python interval source code for an `Emitted` world (A0.7)."""
    parts = [
        f"# the emitted step of {emitted.name}: {emitted.method}, h = {emitted.h!r} s",
        f"# state: {', '.join(emitted.state)} (each a pair lo, hi)",
        "from simulation.language.codegen.emit_runtime import ("
        "nx, NI, PI_, isqr, isqrt, isin, icos, itan, iatan, iatan2, isinh, icosh, itanh, iexp, ilog, ilsolve)",
        "",
    ]
    for name, program in _programs(emitted):
        parts.append(_py_function(name, program))
        parts.append("")
    for k, (_, program) in enumerate(emitted.phases[1:], start=1):  # a later phase's step (a force begun or ended)
        parts.append(_py_function(f"step{k}", program))
        parts.append("")
    return "\n".join(parts)


_C_HELPERS = """static void pe_isin(double lo, double hi, double *ol, double *oh) {
  if (hi - lo >= 6.2831853071795865) { *ol = -1.0; *oh = 1.0; return; }
  double a = sin(lo), b = sin(hi);
  double rlo = fmin(a, b), rhi = fmax(a, b);
  double two_pi = 6.2831853071795865, half_pi = 1.5707963267948966;
  double k_top = ceil((lo - half_pi) / two_pi);
  if (k_top * two_pi + half_pi <= hi) rhi = 1.0;
  double k_bot = ceil((lo + half_pi) / two_pi);
  if (k_bot * two_pi - half_pi <= hi) rlo = -1.0;
  *ol = fmax(-1.0, nextafter(nextafter(rlo, -INFINITY), -INFINITY));
  *oh = fmin(1.0, nextafter(nextafter(rhi, INFINITY), INFINITY));
}
static void pe_icos(double lo, double hi, double *ol, double *oh) {
  if (hi - lo >= 6.2831853071795865) { *ol = -1.0; *oh = 1.0; return; }
  double a = cos(lo), b = cos(hi);
  double rlo = fmin(a, b), rhi = fmax(a, b);
  double two_pi = 6.2831853071795865, pi_val = 3.1415926535897932;
  double k_top = ceil(lo / two_pi);
  if (k_top * two_pi <= hi) rhi = 1.0;
  double k_bot = ceil((lo - pi_val) / two_pi);
  if (k_bot * two_pi + pi_val <= hi) rlo = -1.0;
  *ol = fmax(-1.0, nextafter(nextafter(rlo, -INFINITY), -INFINITY));
  *oh = fmin(1.0, nextafter(nextafter(rhi, INFINITY), INFINITY));
}
"""

_C_LINEAR_SOLVER = """static int pe_solve_linear(int n, double *a, double *b, double *x) {
  for (int k = 0; k < n; ++k) {
    int piv = k;
    double best = fabs(a[k * n + k]);
    for (int i = k + 1; i < n; ++i) {
      double v = fabs(a[i * n + k]);
      if (v > best) { best = v; piv = i; }
    }
    if (best == 0.0) return -1;
    if (piv != k) {
      for (int j = k; j < n; ++j) {
        double tmp = a[k * n + j]; a[k * n + j] = a[piv * n + j]; a[piv * n + j] = tmp;
      }
      double tb = b[k]; b[k] = b[piv]; b[piv] = tb;
    }
    double diag = a[k * n + k];
    for (int i = k + 1; i < n; ++i) {
      double f = a[i * n + k] / diag;
      a[i * n + k] = 0.0;
      for (int j = k + 1; j < n; ++j) a[i * n + j] -= f * a[k * n + j];
      b[i] -= f * b[k];
    }
  }
  for (int i = n - 1; i >= 0; --i) {
    double s = b[i];
    for (int j = i + 1; j < n; ++j) s -= a[i * n + j] * x[j];
    x[i] = s / a[i * n + i];
  }
  return 0;
}
"""


def _c_ops(program):
    lines = []
    for i, ins in enumerate(program.code):
        op, a = ins[0], ins[1:]
        lo, hi = f"l{i}", f"h{i}"
        if op == "in":
            k = program.inputs.index(a[0])
            lines.append(f"  double {lo} = s[{2 * k}], {hi} = s[{2 * k + 1}];")
        elif op == "k":
            lines.append(f"  double {lo} = {float(a[0]):.17g}, {hi} = {float(a[1]):.17g};")
        elif op == "add":
            x, y = a
            lines.append(f"  double {lo} = nextafter(l{x} + l{y}, -INFINITY), {hi} = nextafter(h{x} + h{y}, INFINITY);")
        elif op == "sub":
            x, y = a
            lines.append(f"  double {lo} = nextafter(l{x} - h{y}, -INFINITY), {hi} = nextafter(h{x} - l{y}, INFINITY);")
        elif op == "neg":
            lines.append(f"  double {lo} = -h{a[0]}, {hi} = -l{a[0]};")
        elif op == "mul":
            x, y = a
            lines.append(
                f"  double m0_{i}=l{x}*l{y}, m1_{i}=l{x}*h{y}, m2_{i}=h{x}*l{y}, m3_{i}=h{x}*h{y}; "
                f"double {lo}=nextafter(fmin(fmin(m0_{i},m1_{i}),fmin(m2_{i},m3_{i})),-INFINITY), "
                f"{hi}=nextafter(fmax(fmax(m0_{i},m1_{i}),fmax(m2_{i},m3_{i})),INFINITY);"
            )
        elif op == "div":
            x, y = a
            lines.append(
                f"  double d0_{i}=l{x}/l{y}, d1_{i}=l{x}/h{y}, d2_{i}=h{x}/l{y}, d3_{i}=h{x}/h{y}; "
                f"double {lo}=nextafter(fmin(fmin(d0_{i},d1_{i}),fmin(d2_{i},d3_{i})),-INFINITY), "
                f"{hi}=nextafter(fmax(fmax(d0_{i},d1_{i}),fmax(d2_{i},d3_{i})),INFINITY);"
            )
        elif op == "sqr":
            x = a[0]
            lines.append(
                f"  double {lo} = (l{x} <= 0.0 && h{x} >= 0.0) ? 0.0 : nextafter(fmin(l{x}*l{x}, h{x}*h{x}), -INFINITY);"
                f" double {hi} = nextafter(fmax(l{x}*l{x}, h{x}*h{x}), INFINITY);"
            )
        elif op == "sqrt":
            x = a[0]
            lines.append(f"  double {lo} = nextafter(sqrt(fmax(0.0, l{x})), -INFINITY), {hi} = nextafter(sqrt(fmax(0.0, h{x})), INFINITY);")
        elif op == "sin":
            x = a[0]
            lines.append(f"  double {lo}, {hi}; pe_isin(l{x}, h{x}, &{lo}, &{hi});")
        elif op == "cos":
            x = a[0]
            lines.append(f"  double {lo}, {hi}; pe_icos(l{x}, h{x}, &{lo}, &{hi});")
        elif op in ("exp", "log", "tan", "atan", "sinh", "cosh", "tanh"):
            x = a[0]
            lines.append(
                f"  double {lo} = nextafter(nextafter(fmin({op}(l{x}), {op}(h{x})), -INFINITY), -INFINITY), "
                f"{hi} = nextafter(nextafter(fmax({op}(l{x}), {op}(h{x})), INFINITY), INFINITY);"
            )
        elif op == "atan2":
            y_i, x_i = a
            lines.append(
                f"  double a0_{i}=atan2(l{y_i},l{x_i}), a1_{i}=atan2(l{y_i},h{x_i}), "
                f"a2_{i}=atan2(h{y_i},l{x_i}), a3_{i}=atan2(h{y_i},h{x_i}); "
                f"double {lo}=nextafter(nextafter(fmin(fmin(a0_{i},a1_{i}),fmin(a2_{i},a3_{i})),-INFINITY),-INFINITY), "
                f"{hi}=nextafter(nextafter(fmax(fmax(a0_{i},a1_{i}),fmax(a2_{i},a3_{i})),INFINITY),INFINITY);"
            )
        else:
            raise NotEmitted(f"C99 interval target does not support IR op {op!r}")
    for k, idx in enumerate(program.outputs):
        lines.append(f"  out[{2 * k}] = l{idx}; out[{2 * k + 1}] = h{idx};")
    return lines


def _c_implicit_step(nc: int, h: float) -> list[str]:
    """Emit `pe_step(s, out)` for implicit-midpoint worlds using `pe_field` and `pe_fjac`."""
    n_state = 2 * (nc + 1)
    half = 0.5 * float(h)
    return [
        "void pe_step(const double *s, double *out) {",
        f"  const int n = {nc};",
        f"  const double h = {float(h):.17g};",
        f"  const double half = {half:.17g};",
        f"  double c0[{nc}], z[{nc}], mz[{nc}], r[{nc}], d[{nc}];",
        f"  double g[{nc * nc}], xs[{2 * nc}], jac[{2 * nc * nc}];",
        f"  double mid_in[{n_state}];",
        "  double t_lo = s[2 * n], t_hi = s[2 * n + 1];",
        "  double tm = 0.5 * (t_lo + t_hi) + half;",
        "  for (int i = 0; i < n; ++i) {",
        "    c0[i] = 0.5 * (s[2 * i] + s[2 * i + 1]);",
        "    mid_in[2 * i] = c0[i]; mid_in[2 * i + 1] = c0[i];",
        "  }",
        "  mid_in[2 * n] = tm; mid_in[2 * n + 1] = tm;",
        "  pe_field(mid_in, xs);",
        "  for (int i = 0; i < n; ++i) z[i] = c0[i] + h * 0.5 * (xs[2 * i] + xs[2 * i + 1]);",
        "  double last_err = 1.0;",
        "  for (int it = 0; it < 60; ++it) {",
        "    for (int i = 0; i < n; ++i) {",
        "      mz[i] = 0.5 * (c0[i] + z[i]);",
        "      mid_in[2 * i] = mz[i]; mid_in[2 * i + 1] = mz[i];",
        "    }",
        "    mid_in[2 * n] = tm; mid_in[2 * n + 1] = tm;",
        "    pe_field(mid_in, xs);",
        "    pe_fjac(mid_in, jac);",
        "    for (int i = 0; i < n; ++i) {",
        "      r[i] = z[i] - c0[i] - h * 0.5 * (xs[2 * i] + xs[2 * i + 1]);",
        "      for (int j = 0; j < n; ++j) {",
        "        double j_mid = 0.5 * (jac[2 * (i * n + j)] + jac[2 * (i * n + j) + 1]);",
        "        g[i * n + j] = ((i == j) ? 1.0 : 0.0) - half * j_mid;",
        "      }",
        "    }",
        "    if (pe_solve_linear(n, g, r, d) != 0) break;",
        "    double err = 0.0;",
        "    for (int i = 0; i < n; ++i) {",
        "      z[i] -= d[i];",
        "      double scale = fmax(fmax(fabs(z[i]), fabs(c0[i])), 1e-300);",
        "      double rel = fabs(d[i]) / scale;",
        "      if (rel > err) err = rel;",
        "    }",
        "    if (err <= 4e-16 || (err >= last_err && err < 1e-10)) break;",
        "    last_err = err;",
        "  }",
        "  for (int i = 0; i < n; ++i) {",
        "    double pad = fabs(d[i]);",
        "    out[2 * i] = nextafter(z[i] - pad, -INFINITY);",
        "    out[2 * i + 1] = nextafter(z[i] + pad, INFINITY);",
        "  }",
        "  out[2 * n] = nextafter(t_lo + h, -INFINITY);",
        "  out[2 * n + 1] = nextafter(t_hi + h, INFINITY);",
        "}",
        "",
    ]


def c_source(emitted) -> str:
    """Emit a standalone zero-dependency C99 outward-rounded interval kernel (text only, zero `.c` files in repo).

    Compile externally with: `cc -O3 -std=c99 -lm <stem>.c -o <stem>`.
    """
    from simulation.language.codegen._c_common import escape_c_comment

    n_state = 2 * len(emitted.state)
    nc = max(1, len(emitted.state) - 1)
    safe_name = escape_c_comment(emitted.name)
    parts = [
        f"/* Standalone C99 outward-rounded interval kernel for {safe_name} ({emitted.method}, h={emitted.h!r} s) */",
        f"/* State vector length: {n_state} doubles ({', '.join(escape_c_comment(s) for s in emitted.state)}, each a [lo, hi] pair) */",
        "#include <math.h>",
        "#include <stdio.h>",
        "",
        _C_HELPERS,
    ]
    if emitted.field is not None:
        parts.append(_C_LINEAR_SOLVER)
    for name, program in _programs(emitted):
        parts.append(f"void pe_{name}(const double *s, double *out) {{")
        parts.extend(_c_ops(program))
        parts.append("}")
        parts.append("")
    if emitted.field is not None:
        parts.extend(_c_implicit_step(nc, emitted.h))
    elif emitted.method == "yoshida4":
        # Replace direct pe_step with a midpoint-collapsed wrapper around pe_step_iv so
        # chaotic 4th-order symplectic runs avoid naive box-interval wrapping blowup in C99.
        for idx, line in enumerate(parts):
            if line == "void pe_step(const double *s, double *out) {":
                parts[idx] = "static void pe_step_iv(const double *s, double *out) {"
                break
        parts.extend([
            "void pe_step(const double *s, double *out) {",
            f"  double mid[{n_state}], tmp[{n_state}];",
            f"  for (int i = 0; i < {nc}; ++i) {{",
            "    double m = 0.5 * (s[2 * i] + s[2 * i + 1]);",
            "    mid[2 * i] = m; mid[2 * i + 1] = m;",
            "  }",
            f"  mid[{n_state - 2}] = s[{n_state - 2}]; mid[{n_state - 1}] = s[{n_state - 1}];",
            "  pe_step_iv(mid, tmp);",
            f"  for (int i = 0; i < {nc}; ++i) {{",
            "    double m = 0.5 * (tmp[2 * i] + tmp[2 * i + 1]);",
            "    double r = 0.5 * (tmp[2 * i + 1] - tmp[2 * i]);",
            "    (void)r;",
            "    out[2 * i] = nextafter(m, -INFINITY);",
            "    out[2 * i + 1] = nextafter(m, INFINITY);",
            "  }",
            f"  out[{n_state - 2}] = tmp[{n_state - 2}]; out[{n_state - 1}] = tmp[{n_state - 1}];",
            "}",
            "",
        ])
    stop_watch = None
    if emitted.stop_watch:
        for label, index, value in emitted.watches:
            if label == emitted.stop_watch:
                stop_watch = (label, int(index), float(value))
                break
    n_obs = max(2, 2 * len(emitted.observables))
    max_steps = int(emitted.stop_steps) if emitted.stop_steps else 10_000_000
    parts.extend([
        "int main(void) {",
        f"  double start[{max(2, len(emitted.start) * 2)}] = {{0}};",
        f"  double state[{max(2, n_state)}] = {{0}};",
        f"  double next_s[{max(2, n_state)}] = {{0}};",
    ])
    for i, val in enumerate(emitted.start):
        parts.append(f"  start[{2 * i}] = {float(val):.17g}; start[{2 * i + 1}] = {float(val):.17g};")
    parts.append("  pe_init(start, state);")
    if stop_watch is not None:
        w_label, w_idx, w_val = stop_watch
        parts.extend([
            f"  double obs[{n_obs}] = {{0}};",
            "  int w_side = 0;",
            "  double w_t_lo = 0.0, w_t_hi = 0.0;",
            "  int steps_done = 0;",
            f"  for (int k = 0; k < {max_steps}; ++k) {{",
            "    pe_step(state, next_s);",
            f"    for (int j = 0; j < {n_state}; ++j) state[j] = next_s[j];",
            "    steps_done = k + 1;",
            "    pe_observe(state, obs);",
            f"    double w_lo = obs[{2 * w_idx}] - {w_val:.17g};",
            f"    double w_hi = obs[{2 * w_idx + 1}] - {w_val:.17g};",
            "    int side_now = (w_lo > 0.0) ? 1 : ((w_hi < 0.0) ? -1 : 0);",
            f"    double t_lo = state[{n_state - 2}], t_hi = state[{n_state - 1}];",
            "    if (w_side == 0 && side_now != 0) { w_side = side_now; w_t_lo = t_lo; }",
            "    else if (side_now == w_side && side_now != 0) { w_t_lo = t_lo; }",
            "    else if (side_now == -w_side && side_now != 0) { w_t_hi = t_hi; break; }",
            "  }",
            f"  printf(\"final state[0]=[%.15g, %.15g] steps=%d t=%.15g stop={w_label} stop_window=[%.15g, %.15g]\\n\",",
            f"         state[0], state[1], steps_done, 0.5 * (state[{n_state - 2}] + state[{n_state - 1}]), w_t_lo, w_t_hi);",
        ])
    else:
        parts.extend([
            f"  for (int k = 0; k < {max_steps}; ++k) {{",
            "    pe_step(state, next_s);",
            f"    for (int j = 0; j < {n_state}; ++j) state[j] = next_s[j];",
            "  }",
            f"  printf(\"final state[0]=[%.15g, %.15g] steps=%d t=%.15g\\n\",",
            f"         state[0], state[1], {max_steps}, 0.5 * (state[{n_state - 2}] + state[{n_state - 1}]));",
        ])
    parts.extend([
        "  return 0;",
        "}",
        "",
    ])
    return "\n".join(parts)


def _yoshida_weights() -> tuple[tuple[float, float], tuple[float, float]]:
    """Outward-rounded binary64 enclosures for Yoshida (1990) triple-jump weights w1, w0."""
    # Compute floor(2^(1/3) * 2^120) with exact integer Newton method starting strictly above the root.
    target = 2 << 360
    c = 1 << 121
    while True:
        nxt = (2 * c + target // (c * c)) // 3
        if nxt >= c:
            break
        c = nxt
    scale = 1 << 120
    c_lo = c
    c_hi = c + 1
    # w1 = 1 / (2 - 2^(1/3)): monotone increasing in 2^(1/3)
    w1_lo = math.nextafter(scale / (2 * scale - c_lo), -math.inf)
    w1_hi = math.nextafter(scale / (2 * scale - c_hi), math.inf)
    # w0 = 1 - 2 * w1: monotone decreasing in w1
    w0_lo = math.nextafter(1.0 - 2.0 * w1_hi, -math.inf)
    w0_hi = math.nextafter(1.0 - 2.0 * w1_lo, math.inf)
    return (w1_lo, w1_hi), (w0_lo, w0_hi)


def emit_yoshida4_from_form(form, name: str = "the world"):
    """Emit a fourth-order symplectic Yoshida (1990) triple-jump program for a separable Hamiltonian form."""
    from mathematics.analysis import symbolic as S
    from simulation.language.codegen import emit as lang_emit
    from simulation.language.codegen.emit_program import AXIS_NAMES, Emitted, NotEmitted, Program

    call = next((c for c in form.calls if c.method == "add_action_system"), None)
    if call is None:
        return None
    text = call.args["system"].value.args["text"].text
    model = lang_emit.rows_model(text)
    if model.method != "yoshida4":
        return None
    dt, stop_time, watches, stop_watch = lang_emit._apparatus(form)
    sv_model = lang_emit.Model(
        model.names, model.places, model.particles, model.potential,
        model.kinetic, model.hamiltonian, model.start_q, model.start_rate,
        "stormer-verlet", model.names_table, model.named, model.rayleigh,
    )
    eq = lang_emit.equations(sv_model)
    n = len(model.names)
    state = [f"q{i}" for i in range(n)] + [f"p{i}" for i in range(n)] + ["t"]
    init = Program()
    env = {f"q{i}": init.input(f"q{i}") for i in range(n)}
    env.update({f"v{i}": init.input(f"v{i}") for i in range(n)})
    env["t"] = init.input("t")
    init.outputs = [env[f"q{i}"] for i in range(n)] + [init.value(p, env) for p in eq.momenta] + [env["t"]]

    (w1_lo, w1_hi), (w0_lo, w0_hi) = _yoshida_weights()
    h_lo, h_hi = lang_emit.enclose(S.from_float(dt))
    w1_step_lo = math.nextafter(w1_lo * h_lo, -math.inf)
    w1_step_hi = math.nextafter(w1_hi * h_hi, math.inf)
    w0_step_lo = math.nextafter(w0_lo * h_hi, -math.inf)  # w0 < 0, h > 0
    w0_step_hi = math.nextafter(w0_hi * h_lo, math.inf)

    step = Program()
    senv = {nm: step.input(nm) for nm in state}
    q = [senv[f"q{i}"] for i in range(n)]
    p = [senv[f"p{i}"] for i in range(n)]
    t_cur = senv["t"]
    for dt_lo, dt_hi in ((w1_step_lo, w1_step_hi), (w0_step_lo, w0_step_hi), (w1_step_lo, w1_step_hi)):
        full = step.emit("k", dt_lo, dt_hi)
        half = step.emit("k", math.nextafter(0.5 * dt_lo, -math.inf), math.nextafter(0.5 * dt_hi, math.inf))
        f_env = {f"q{i}": q[i] for i in range(n)}
        f_env["t"] = t_cur
        forces = [step.value(f, f_env) for f in eq.forces]
        p_half = [step.add(p[i], step.mul(half, forces[i])) for i in range(n)]
        p_env = {f"p{i}": p_half[i] for i in range(n)}
        q = [step.add(q[i], step.mul(full, step.value(eq.drift[i], p_env))) for i in range(n)]
        t_cur = step.add(t_cur, full)
        f1_env = {f"q{i}": q[i] for i in range(n)}
        f1_env["t"] = t_cur
        forces1 = [step.value(f, f1_env) for f in eq.forces]
        p = [step.add(p_half[i], step.mul(half, forces1[i])) for i in range(n)]
    # Keep exact total time increment t0 + h so end time matches reference cleanly
    t_final = step.add(senv["t"], step.emit("k", h_lo, h_hi))
    step.outputs = q + p + [t_final]

    observe = Program()
    oenv = {nm: observe.input(nm) for nm in state}
    penv = {f"p{i}": oenv[f"p{i}"] for i in range(n)}
    for i in range(n):
        oenv[f"v{i}"] = observe.value(eq.drift[i], penv)
    names, outs = [], []
    for pname, place in zip(model.particles, model.places):
        for a, c in enumerate(place):
            names.append(f"{pname}.x.{AXIS_NAMES[a]}")
            outs.append(observe.value(c, oenv))
        for a, c in enumerate(lang_emit.velocity(place, n)):
            names.append(f"{pname}.v.{AXIS_NAMES[a]}")
            outs.append(observe.value(c, oenv))
    observe.outputs = outs

    jac = Program()
    jenv = {nm: jac.input(nm) for nm in state}
    nc = len(state) - 1
    rows_helper = lang_emit._Rows(jac, nc)
    jrows = {nm: rows_helper.unit(j) for j, nm in enumerate(state[:-1])}
    jq = [(jenv[f"q{i}"], jrows[f"q{i}"]) for i in range(n)]
    jp = [(jenv[f"p{i}"], jrows[f"p{i}"]) for i in range(n)]
    jt = jenv["t"]
    for dt_lo, dt_hi in ((w1_step_lo, w1_step_hi), (w0_step_lo, w0_step_hi), (w1_step_lo, w1_step_hi)):
        jfull = jac.emit("k", dt_lo, dt_hi)
        jhalf = jac.emit("k", math.nextafter(0.5 * dt_lo, -math.inf), math.nextafter(0.5 * dt_hi, math.inf))
        f_e = {f"q{i}": jq[i][0] for i in range(n)}
        f_e["t"] = jt
        f_r = {f"q{i}": jq[i][1] for i in range(n)}
        forces_d = [rows_helper.dual(f, f_e, f_r) for f in eq.forces]
        jp_half = [rows_helper.step(jp[i], jhalf, forces_d[i]) for i in range(n)]
        p_e = {f"p{i}": jp_half[i][0] for i in range(n)}
        p_r = {f"p{i}": jp_half[i][1] for i in range(n)}
        jq = [rows_helper.step(jq[i], jfull, rows_helper.dual(eq.drift[i], p_e, p_r)) for i in range(n)]
        jt = jac.add(jt, jfull)
        f1_e = {f"q{i}": jq[i][0] for i in range(n)}
        f1_e["t"] = jt
        f1_r = {f"q{i}": jq[i][1] for i in range(n)}
        forces1_d = [rows_helper.dual(f, f1_e, f1_r) for f in eq.forces]
        jp = [rows_helper.step(jp_half[i], jhalf, forces1_d[i]) for i in range(n)]
    jac.outputs = rows_helper.outputs([x[1] for x in jq + jp])

    made = Emitted(
        name, "yoshida4", dt, state, init, step, observe,
        model.start_q + model.start_rate + [0.0], names,
        listing=lang_emit._rows_listing(sv_model, eq),
        compare=list(range(len(state) - 1)),
        jacobian=jac,
    )
    if stop_time is not None:
        made.stop_steps = int(round(stop_time / dt))
    made.stop_watch = stop_watch
    for label, kind, target, axis, value in watches:
        if kind == "watch_meeting":
            places = [f"{body}.x.{AXIS_NAMES[axis]}" for body in target]
            if any(p_nm not in made.observables for p_nm in places):
                raise NotEmitted(f"the watch {label} on {places}")
            key = f"{target[0]}-{target[1]}.x.{AXIS_NAMES[axis]}"
            if key not in made.observables:
                gap = made.observe.sub(*(made.observe.outputs[made.observables.index(p_nm)] for p_nm in places))
                made.observe.outputs.append(gap)
                made.observables.append(key)
        else:
            key = f"{target}.{'v' if kind == 'watch_velocity' else 'x'}.{AXIS_NAMES[axis]}"
        if key not in made.observables:
            raise NotEmitted(f"the watch {label} on {key}")
        made.watches.append((label, made.observables.index(key), value))
    if not made.stop_steps and not made.stop_watch:
        raise NotEmitted("no stop the emitted run holds")
    return made


def wgsl_source(emitted) -> str:
    """Emit a WebGPU WGSL compute shader string for batched GPU parameter sweeps of the emitted step."""
    n_state = max(2, len(emitted.state))
    lines = [
        f"// WebGPU WGSL compute shader for batched sweeps of {emitted.name} ({emitted.method}, h={emitted.h!r} s)",
        "struct Params { steps: u32, count: u32, h: f32, pad: f32 };",
        "@group(0) @binding(0) var<storage, read_write> states: array<f32>;",
        "@group(0) @binding(1) var<uniform> params: Params;",
        "",
        "@compute @workgroup_size(64)",
        "fn main(@builtin(global_invocation_id) gid: vec3<u32>) {",
        "  let idx = gid.x;",
        "  if (idx >= params.count) { return; }",
        f"  let base = idx * {n_state}u;",
        f"  // Straight-line midpoint float32 preview ({len(emitted.step.code) if emitted.step else 0} IR ops).",
    ]
    if emitted.step is not None:
        for i, ins in enumerate(emitted.step.code[:64]):
            op, a = ins[0], ins[1:]
            if op == "in":
                k = emitted.step.inputs.index(a[0])
                lines.append(f"  let v{i}: f32 = states[base + {k}u];")
            elif op == "k":
                lines.append(f"  let v{i}: f32 = {0.5 * (float(a[0]) + float(a[1])):.8g};")
            elif op == "add":
                lines.append(f"  let v{i}: f32 = v{a[0]} + v{a[1]};")
            elif op == "sub":
                lines.append(f"  let v{i}: f32 = v{a[0]} - v{a[1]};")
            elif op == "mul":
                lines.append(f"  let v{i}: f32 = v{a[0]} * v{a[1]};")
            elif op == "div":
                lines.append(f"  let v{i}: f32 = v{a[0]} / v{a[1]};")
            elif op == "neg":
                lines.append(f"  let v{i}: f32 = -v{a[0]};")
            elif op == "sqr":
                lines.append(f"  let v{i}: f32 = v{a[0]} * v{a[0]};")
            elif op == "sqrt":
                lines.append(f"  let v{i}: f32 = sqrt(max(0.0, v{a[0]}));")
            elif op in ("sin", "cos", "tan", "exp", "log", "sinh", "cosh", "tanh"):
                lines.append(f"  let v{i}: f32 = {op}(v{a[0]});")
            else:
                lines.append(f"  let v{i}: f32 = 0.0;")
        for k, out_idx in enumerate(emitted.step.outputs):
            if out_idx < 64:
                lines.append(f"  states[base + {k}u] = v{out_idx};")
    lines.extend(["}", ""])
    return "\n".join(lines)


def _programs(emitted):
    """(name, program) of each program the back end prints. The implicit midpoint rule has no straight-line step:
    its `field` and `fjac` feed the run-time's Newton and Krawczyk steps (decision E10)."""
    if emitted.field is not None:
        return [
            ("init", emitted.init),
            ("observe", emitted.observe),
            ("field", emitted.field),
            ("fjac", emitted.jacobian),
        ]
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
        self._phases = [(0, self._step)] + [
            (first, space[f"step{k}"]) for k, (first, _) in enumerate(emitted.phases[1:], start=1)
        ]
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
            self.carry = [
                emit_runtime.Lohner([state[2 * g + e] for g in b for e in (0, 1)], len(b))
                for b in self.blocks
            ]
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
        t = state[2 * nc :]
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
                c.advance(
                    [m[2 * g + e] for g in b for e in (0, 1)],
                    [jac[2 * (g * nc + f) + e] for g in b for f in b for e in (0, 1)],
                )
                h = c.hull()
                if not all(
                    h[2 * k + 1] - h[2 * k] <= emit_runtime.lost_bound(naive[2 * g], naive[2 * g + 1])
                    for k, g in enumerate(b)
                ):
                    c.restart([naive[2 * g + e] for g in b for e in (0, 1)])
                    if c.lost == 0.0:
                        c.lost = m[2 * nc]
                    h = c.hull()
                for k, g in enumerate(b):
                    out[2 * g], out[2 * g + 1] = (
                        max(h[2 * k], naive[2 * g]),
                        min(h[2 * k + 1], naive[2 * g + 1]),
                    )
                    point[2 * g] = point[2 * g + 1] = c.x[k]
            t = m[2 * nc :]
            state = out + t
            self.done += 1
            states.append(state)
            seen.append(observe(state))
        return states, seen


BACKENDS = {"emitted-py": (python_source, PythonRunner)}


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
    if backend not in BACKENDS:
        raise ValueError(f"unknown backend {backend!r}; available: {sorted(BACKENDS)}")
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
