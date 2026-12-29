"""A field theory's 3+1 equations (physics/relativity/general/numerical/action.py) evaluated in pure Python on the grid.

For each theory the generated pure-Python kernel reads, at every interior point, the symbols its expressions hold:
the metric in 3+1 form from the BSSN state (gamma_ij = gt_ij / chi, gamma^ij = chi gt^ij,
sqrt(gamma) = sqrt(det gt) chi^-3/2, and d_k gamma_ij = d_k gt_ij / chi - gt_ij d_k chi / chi^2), lapse, shift and
their derivatives, the field's components and momenta and their first and second derivatives (fourth-order stencils);
then writes d_t of each component and momentum, and adds the field's rho, S_i and S_ij to the sources gravity reads.

A field's second derivatives are the first-derivative stencil applied twice, along one axis as across two: then
the discrete identities div curl = 0 and curl grad = 0 hold in the interior (on a uniform grid), keeping a gauge
field's constraint from drifting near a steep source.

The Lagrangian route (the default) runs in two passes: first the velocities v from M v = sqrt(gamma) Pi - b at each
point (Gaussian elimination with partial pivoting on the n x n system), stored on the grid with their ghosts filled;
then Euler-Lagrange's right side, which reads v and its stencils. Layout of a theory's grid variables: its components
in order, then their momenta Pi in the same order.
"""

from array import array
import math

from mathematics.analysis import symbolic as S
from physics.relativity.general.numerical.action import AXES, PAIRS, pair
from simulation.numrel import bssn_core as bc

NGRAV = bc.NGRAV
AX = "xyz"


def _num(r):
    """A rational's nearest float. p / q of Python's integers is correctly rounded for any size, where float(p) would
    overflow past 1e308 (the exact products of the constants of an `equation` row)."""
    p, q = r
    return repr(p / q)


def c_expr(e, name_of):
    """An expression of mathematics.symbolic formatted as a scalar expression string."""
    if e == S.ZERO:
        return "0.0"
    terms = []
    for coef, mono in e[1]:
        factors = [_factor(b, x, name_of) for b, x in mono]
        terms.append("(" + " * ".join([_num(coef)] + factors) + ")")
    return "(" + " + ".join(terms) + ")"


def _base(b, name_of):
    if b[0] == "var":
        return name_of(b[1])
    if b[0] == "sum":
        return c_expr(b, name_of)
    if b[0] == "int":  # Python alone: the integral is a call of mathematics.kronrod, its integrand a lambda
        _, body, bound, low, high = b
        param = "_b_" + "".join(ch if ch.isalnum() else "_" for ch in bound)
        inner = c_expr(body, lambda n: param if n == bound else name_of(n))
        return f"_integral((lambda {param}: {inner}), {c_expr(low, name_of)}, {c_expr(high, name_of)})"
    if b[0] == "series":  # Python alone, as the integral: a call of mathematics.series
        _, body, bound, low, high = b
        param = "_b_" + "".join(ch if ch.isalnum() else "_" for ch in bound)
        inner = c_expr(body, lambda n: param if n == bound else name_of(n))
        top = "None" if high is None else c_expr(high, name_of)
        return f"_series((lambda {param}: {inner}), {c_expr(low, name_of)}, {top})"
    return f"{b[1]}({c_expr(b[2], name_of)})"


def _factor(b, x, name_of):
    t = _base(b, name_of)
    p, q = x
    if q == 1 and 1 <= p <= 4:
        return "(" + " * ".join([t] * p) + ")"
    if q == 1 and -4 <= p <= -1:
        return "(1.0 / (" + " * ".join([t] * (-p)) + "))"
    if (p, q) == (1, 2):
        return f"sqrt({t})"
    if (p, q) == (-1, 2):
        return f"(1.0 / sqrt({t}))"
    return f"pow({t}, {p / q!r})"


def _pyname(sym):
    return "s_" + sym.replace("-", "m")


def _rate():
    """d_t ln sqrt(gamma) = -alpha K + d_k beta^k + beta^k d_k ln sqrt(gamma)."""
    v = S.variable
    dln = [
        S.multiply(
            S.number(S.rational(1, 2)),
            S.add(
                *[
                    S.multiply(v("ginv_" + pair(a, b)), v(f"d{AXES[k]}_g_" + pair(a, b)))
                    for a in range(3)
                    for b in range(3)
                ]
            ),
        )
        for k in range(3)
    ]
    return S.add(
        S.negate(S.multiply(v("alpha"), v("trK"))),
        *[v(f"d{AXES[k]}_beta_{AXES[k]}") for k in range(3)],
        *[S.multiply(v("beta_" + AXES[k]), dln[k]) for k in range(3)],
    )


def _math_namespace():
    ns = {
        "array": array,
        "abs": abs,
        "fabs": math.fabs,
        "pow": pow,
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "asin": math.asin,
        "acos": math.acos,
        "atan": math.atan,
        "sinh": math.sinh,
        "cosh": math.cosh,
        "tanh": math.tanh,
        "exp": math.exp,
        "log": math.log,
        "d1": bc.d1,
        "d11": bc.d11,
        "deriv1": bc.deriv1,
        "invert_sym": bc.invert_sym,
        "CHI": bc.CHI,
        "GXX": bc.GXX,
        "TRK": bc.TRK,
        "ALPHA": bc.ALPHA,
        "BETAX": bc.BETAX,
    }
    return ns


class MatterCode:
    """Compiled pure-Python RHS, velocity, and constraint-diagnostic evaluator for 3+1 matter `FieldTheory` objects."""

    def __init__(self, theories):
        self.theories = theories
        self.names, self.far, self._meta, self.offset, self.voff = [], [], {}, {}, {}
        nv = 0
        for th in theories:
            self.offset[th.name] = NGRAV + len(self.names)
            self.voff[th.name] = nv
            nv += len(th.dynamical)
            for prefix in ("", "Pi_"):
                for f in th.dynamical:
                    n = prefix + f
                    self.names.append(n)
                    self.far.append(th.far.get(n, 0.0))
                    self._meta[n] = (th, f)
        self.nvel = nv
        self.diag_names = [(th.name, g) for th in theories for g in getattr(th, "constraints", {})]
        self.py_source = self._build_py_source()
        ns = _math_namespace()
        exec(compile(self.py_source, "<numrel_matter>", "exec"), ns)
        self.velocities = ns["velocities"]
        self.matter_all = ns["matter_all"]
        self.matter_rest = ns["matter_rest"]
        self.matter_diag = ns["matter_diag"]

    def parity(self, name, axis):
        th, f = self._meta[name]
        return th.parity_of(f, axis)

    def kind(self, name):
        th, f = self._meta[name]
        return th.kinds.get(f, 0)

    def var_index(self, theory, name):
        return (
            self.offset[theory.name]
            + (len(theory.dynamical) if name.startswith("Pi_") else 0)
            + theory.dynamical.index(name[3:] if name.startswith("Pi_") else name)
        )

    # ---- the symbols the grid can give -------------------------------------------------------------------------------
    def _decl(self):
        decl = {
            "alpha": "U[ALPHA * npt + p]",
            "trK": "U[TRK * npt + p]",
            "sqrtg": "sqrt(det) * (chi ** -1.5)",
        }
        for k, mu in enumerate("txyz"):
            decl["J_" + mu] = f"(ext[{k} * npt + p] if ext is not None else 0.0)"
        for i in range(3):
            decl["beta_" + AX[i]] = f"U[(BETAX + {i}) * npt + p]"
            decl[f"d{AX[i]}_alpha"] = f"dal[{i}]"
            for j in range(3):
                decl[f"d{AX[i]}_beta_{AX[j]}"] = f"dbe[{j}][{i}]"
        for a, (i, j) in enumerate(PAIRS):
            decl["g_" + pair(i, j)] = f"(gt[{a}] / chi)"
            decl["ginv_" + pair(i, j)] = f"(chi * gtu[{i}][{j}])"
            for k in range(3):
                decl[f"d{AX[k]}_g_" + pair(i, j)] = f"(dgt[{a}][{k}] / chi - gt[{a}] * dchi[{k}] / (chi * chi))"

        def grid(name, arr_name, off_expr):
            decl[name] = f"{arr_name}[{off_expr} + p]"
            for k in range(3):
                decl[f"d{AX[k]}_{name}"] = f"(j1[{k}][ix[{k}]] * d1({arr_name}, {off_expr} + p, st[{k}]))"
            for a in range(3):
                for b in range(a, 3):
                    nm = f"dd{AX[a]}{AX[b]}_{name}"
                    if a == b:
                        decl[nm] = (
                            f"(j1[{a}][ix[{a}]] * j1[{a}][ix[{a}]] * d11({arr_name}, {off_expr} + p, st[{a}], st[{a}])"
                            f" + j2[{a}][ix[{a}]] * d1({arr_name}, {off_expr} + p, st[{a}]))"
                        )
                    else:
                        decl[nm] = f"(j1[{a}][ix[{a}]] * j1[{b}][ix[{b}]] * d11({arr_name}, {off_expr} + p, st[{a}], st[{b}]))"

        for th in self.theories:
            for f in th.dynamical:
                for n in (f, "Pi_" + f):
                    grid(n, "U", f"{self.var_index(th, n)} * npt")
                if th.route != "hamiltonian":
                    grid("dt_" + f, "vel", f"{self.voff[th.name] + th.dynamical.index(f)} * npt")
        return decl

    def _needed_flags(self, used):
        need_gt = any(
            s == "sqrtg" or s.startswith(("g_", "ginv_", "dx_g_", "dy_g_", "dz_g_")) for s in used
        )
        need_dg = any(s.startswith(("dx_g_", "dy_g_", "dz_g_")) for s in used)
        need_dal = any(s.endswith("_alpha") for s in used)
        need_dbe = any("_beta_" in s for s in used)
        return need_gt, need_dg, need_dal, need_dbe

    def _point_prelude(self, used, indent="                "):
        need_gt, need_dg, need_dal, need_dbe = self._needed_flags(used)
        lines = []
        if need_gt or need_dg:
            lines += [
                f"{indent}chi = U[p]",
                f"{indent}if chi < floor: chi = floor",
                f"{indent}gt = (U[o_gxx + p], U[o_gxy + p], U[o_gxz + p], U[o_gyy + p], U[o_gyz + p], U[o_gzz + p])",
                f"{indent}gtu, det = invert_sym(gt)",
            ]
        if need_dg:
            lines += [
                f"{indent}dchi = deriv1(state, U, 0, p, ix)",
                f"{indent}dgt = (deriv1(state, U, o_gxx, p, ix), deriv1(state, U, o_gxy, p, ix), deriv1(state, U, o_gxz, p, ix), deriv1(state, U, o_gyy, p, ix), deriv1(state, U, o_gyz, p, ix), deriv1(state, U, o_gzz, p, ix))",
            ]
        if need_dal:
            lines.append(f"{indent}dal = deriv1(state, U, o_al, p, ix)")
        if need_dbe:
            lines.append(
                f"{indent}dbe = (deriv1(state, U, o_bx, p, ix), deriv1(state, U, o_by, p, ix), deriv1(state, U, o_bz, p, ix))"
            )
        return lines

    def _gather(self, exprs, decl, indent="                "):
        used = set()
        for e in exprs:
            used |= S.variables(e)
        lines = []
        for sym in sorted(used):
            if sym not in decl:
                raise KeyError(f"the grid has no value for the symbol {sym}")
            lines.append(f"{indent}{_pyname(sym)} = {decl[sym]}")
        return used, lines

    def _loop_header(self, indent="    "):
        return [
            f"{indent}npt = state.npt",
            f"{indent}nx0, nx1, nx2 = state.nx",
            f"{indent}ng = state.ng",
            f"{indent}st = state.str",
            f"{indent}s1 = state.str1",
            f"{indent}s2 = state.str2",
            f"{indent}j1 = state.j1",
            f"{indent}j2 = state.j2",
            f"{indent}floor = state.chi_floor",
            f"{indent}ext = state.ext",
            f"{indent}o_gxx = GXX * npt",
            f"{indent}o_gxy = (GXX + 1) * npt",
            f"{indent}o_gxz = (GXX + 2) * npt",
            f"{indent}o_gyy = (GXX + 3) * npt",
            f"{indent}o_gyz = (GXX + 4) * npt",
            f"{indent}o_gzz = (GXX + 5) * npt",
            f"{indent}o_al = ALPHA * npt",
            f"{indent}o_bx = BETAX * npt",
            f"{indent}o_by = (BETAX + 1) * npt",
            f"{indent}o_bz = (BETAX + 2) * npt",
            f"{indent}j_range = (nx1 // 2,) if state.cartoon else range(ng, nx1 - ng)",
        ]

    def _build_py_source(self):
        decl = self._decl()
        lag = [th for th in self.theories if th.route != "hamiltonian"]
        out = []

        # ---- velocities ----
        out.append("def velocities(state, U):")
        if not self.nvel:
            out.append("    return")
        else:
            par = tuple(th.parity_of(f, a) for th in self.theories for f in th.dynamical for a in range(3))
            parc = tuple(
                th.parity_of(f, a) * (th.parity_of(f, 1) if a == 0 else 1)
                for th in self.theories
                for f in th.dynamical
                for a in range(3)
            )
            kinds = tuple(th.kinds.get(f, 0) for th in self.theories for f in th.dynamical)
            out += self._loop_header("    ")
            out += [
                f"    if state.vel is None or len(state.vel) != {self.nvel} * npt:",
                f"        state.vel = array('d', [0.0]) * ({self.nvel} * npt)",
                "    vel = state.vel",
                f"    vpar = {parc!r} if state.cartoon else {par!r}",
                f"    vkind = {kinds!r}",
            ]
            for th in lag:
                n = len(th.dynamical)
                exprs = [e for row in th.M for e in row] + th.b + [S.variable("sqrtg")]
                used, gather_lines = self._gather(exprs, decl, "                ")
                out += [
                    "    for k in range(ng, nx2 - ng):",
                    "        koff = k * s2",
                    "        for j in j_range:",
                    "            joff = koff + j * s1",
                    "            for i in range(ng, nx0 - ng):",
                    "                p = joff + i",
                    "                ix = (i, j, k)",
                ]
                out += self._point_prelude(used, "                ")
                out += gather_lines
                if n == 1:
                    pi = f"U[{self.var_index(th, 'Pi_' + th.dynamical[0])} * npt + p]"
                    m00 = c_expr(th.M[0][0], _pyname)
                    b0 = c_expr(th.b[0], _pyname)
                    out.append(f"                vel[{self.voff[th.name]} * npt + p] = (s_sqrtg * {pi} - {b0}) / ({m00})")
                else:
                    rows = []
                    for a in range(n):
                        pi = f"U[{self.var_index(th, 'Pi_' + th.dynamical[a])} * npt + p]"
                        row_items = [c_expr(th.M[a][b], _pyname) for b in range(n)]
                        row_items.append(f"s_sqrtg * {pi} - {c_expr(th.b[a], _pyname)}")
                        rows.append("[" + ", ".join(row_items) + "]")
                    out.append(f"                M = [{', '.join(rows)}]")
                    out += [
                        f"                for c in range({n}):",
                        "                    piv = c",
                        f"                    for r in range(c + 1, {n}):",
                        "                        if abs(M[r][c]) > abs(M[piv][c]):",
                        "                            piv = r",
                        "                    if piv != c:",
                        "                        M[c], M[piv] = M[piv], M[c]",
                        "                    mcc = M[c][c]",
                        f"                    for r in range({n}):",
                        "                        if r == c:",
                        "                            continue",
                        "                        fac = M[r][c] / mcc",
                        f"                        for kc in range(c, {n + 1}):",
                        "                            M[r][kc] -= fac * M[c][kc]",
                    ]
                    for a in range(n):
                        out.append(f"                vel[{self.voff[th.name] + a} * npt + p] = M[{a}][{n}] / M[{a}][{a}]")
            out.append(f"    state.fill_aux(vel, {self.nvel}, vpar, vkind)")

        # ---- matter_all ----
        out.append("")
        out.append("def matter_all(state, U, R, SRC):")
        if not self.theories:
            out.append("    return")
        else:
            out.append("    velocities(state, U)")
            out += self._loop_header("    ")
            out.append("    vel = state.vel")
            rate = _rate()
            all_exprs = []
            th_blocks = []
            for th in self.theories:
                if th.route == "hamiltonian":
                    rhs = [th.rhs_s[f] for f in th.dynamical] + [th.rhs_s["Pi_" + f] for f in th.dynamical]
                    src = [th.rho_s] + th.S_down_s + th.S_ij_s
                else:
                    rhs = [S.variable("dt_" + f) for f in th.dynamical] + [
                        S.subtract(
                            S.multiply(S.power(S.variable("sqrtg"), (-1, 1)), th.el[f]),
                            S.multiply(S.variable("Pi_" + f), rate),
                        )
                        for f in th.dynamical
                    ]
                    src = [th.rho_L] + th.S_down_L + th.S_ij_L
                all_exprs.extend(rhs)
                all_exprs.extend(src)
                th_blocks.append((th, rhs, src))
            used_all, gather_lines = self._gather(all_exprs, decl, "                ")
            out += [
                "    for k in range(ng, nx2 - ng):",
                "        koff = k * s2",
                "        for j in j_range:",
                "            joff = koff + j * s1",
                "            for i in range(ng, nx0 - ng):",
                "                p = joff + i",
                "                ix = (i, j, k)",
            ]
            out += self._point_prelude(used_all, "                ")
            out += gather_lines
            for th, rhs, src in th_blocks:
                names = th.dynamical + ["Pi_" + f for f in th.dynamical]
                for nm, e in zip(names, rhs):
                    out.append(f"                R[{self.var_index(th, nm)} * npt + p] = {c_expr(e, _pyname)}")
                out.append(f"                SRC[p] += {c_expr(src[0], _pyname)}")
                for i in range(3):
                    out.append(f"                SRC[{1 + i} * npt + p] += {c_expr(src[1 + i], _pyname)}")
                for a in range(6):
                    out.append(f"                SRC[{4 + a} * npt + p] += {c_expr(src[4 + a], _pyname)}")

        # ---- matter_rest ----
        out.append("")
        out.append("def matter_rest(state, U):")
        out.append("    state.symmetry(U)")
        if lag:
            out += self._loop_header("    ")
            for th in lag:
                used, gather_lines = self._gather(th.b + [S.variable("sqrtg")], decl, "                ")
                out += [
                    "    for k in range(ng, nx2 - ng):",
                    "        koff = k * s2",
                    "        for j in j_range:",
                    "            joff = koff + j * s1",
                    "            for i in range(ng, nx0 - ng):",
                    "                p = joff + i",
                    "                ix = (i, j, k)",
                ]
                out += self._point_prelude(used, "                ")
                out += gather_lines
                for a, f in enumerate(th.dynamical):
                    out.append(
                        f"                U[{self.var_index(th, 'Pi_' + f)} * npt + p] = ({c_expr(th.b[a], _pyname)}) / s_sqrtg"
                    )
        out.append("    state.symmetry(U)")

        # ---- matter_diag ----
        out.append("")
        out.append("def matter_diag(state, U, OUT):")
        out.append("    state.symmetry(U)")
        out.append("    if state.np > 0 and state.particles_deposit_fn is not None:")
        out.append("        state.particles_deposit_fn(state, U, state.ps)")
        if self.diag_names:
            out.append("    velocities(state, U)")
            out += self._loop_header("    ")
            out.append("    vel = state.vel")
            diag_exprs = []
            diag_items = []
            k_idx = 0
            for th in self.theories:
                for g, e in getattr(th, "constraints", {}).items():
                    srcs = th.gauge_sources.get(g, S.ZERO) if hasattr(th, "gauge_sources") else S.ZERO
                    con = S.multiply(S.power(S.variable("sqrtg"), (-1, 1)), e)
                    diag_exprs.extend((con, srcs))
                    diag_items.append((k_idx, con, srcs))
                    k_idx += 1
            used_d, gather_lines = self._gather(diag_exprs, decl, "                ")
            out += [
                "    for k in range(ng, nx2 - ng):",
                "        koff = k * s2",
                "        for j in j_range:",
                "            joff = koff + j * s1",
                "            for i in range(ng, nx0 - ng):",
                "                p = joff + i",
                "                ix = (i, j, k)",
            ]
            out += self._point_prelude(used_d, "                ")
            out += gather_lines
            for k_idx, con, srcs in diag_items:
                out.append(f"                OUT[{2 * k_idx} * npt + p] = {c_expr(con, _pyname)}")
                out.append(f"                OUT[{2 * k_idx + 1} * npt + p] = {c_expr(srcs, _pyname)}")
        return "\n".join(out)

    # ---- starting values ---------------------------------------------------------------------------------------------
    def initial(self, st, theory, initial):
        X = [a.x for a in st.axes]
        nx = st.nx
        for n, fn in initial.items():
            off = self.var_index(theory, n) * st.npt
            for k in range(nx[2]):
                z = X[2][k]
                for j in range(nx[1]):
                    y = X[1][j]
                    row = off + nx[0] * (j + nx[1] * k)
                    for i in range(nx[0]):
                        st.U[row + i] = fn(X[0][i], y, z)


def matter_code(theories):
    """Compile a sequence of 3+1 matter `FieldTheory` objects into a `MatterCode` evaluator."""
    return MatterCode(theories)
