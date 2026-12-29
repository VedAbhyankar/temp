"""A field theory's 3+1 equations (physics/relativity/general/numerical/action.py) written as C for the grid.

For each theory the C reads, at every interior point, the symbols its expressions hold: the metric in 3+1 form
from the BSSN state (gamma_ij = gt_ij / chi, gamma^ij = chi gt^ij, sqrt(gamma) = sqrt(det gt) chi^-3/2, and
d_k gamma_ij = d_k gt_ij / chi - gt_ij d_k chi / chi^2), lapse, shift and their derivatives, the field's components
and momenta and their first and second derivatives (the grid's fourth-order stencils); then writes d_t of each
component and momentum, and adds the field's rho, S_i and S_ij to the sources gravity reads.

A field's second derivatives are the first-derivative stencil applied twice, along one axis as across two: then
the discrete identities div curl = 0 and curl grad = 0 hold exactly in the interior (on a uniform grid), which keeps
a gauge field's constraint from drifting near a steep source (the five-point d2/dx2 and D1 D1 differ at fifth order,
and in the temporal gauge A grows linearly in time around a static charge, multiplying that difference).

The Lagrangian route (the default) runs in two passes: first the velocities v from M v = sqrt(gamma) Pi - b at each
point (Gaussian elimination with partial pivoting on the n x n system), stored on the grid with their ghosts filled;
then Euler-Lagrange's right side, which reads v and its stencils. Layout of a theory's grid variables: its components
in order, then their momenta Pi in the same order (a vector's three components stay together for the cartoon's
rotation).
"""

from mathematics.analysis import symbolic as S
from physics.relativity.general.numerical.action import AXES, PAIRS, pair

NGRAV = 24
AX = "xyz"


def _num(r):
    """A rational's nearest float. p / q of Python's integers is correctly rounded for any size, where float(p) would
    overflow past 1e308 (the exact products of the constants of an `equation` row)."""
    p, q = r
    return repr(p / q)


def c_expr(e, name_of):
    """An expression of mathematics.symbolic as C."""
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


def _cname(sym):
    return "s_" + sym.replace("-", "m")


def _rate():
    """d_t ln sqrt(gamma) = -alpha K + d_k beta^k + beta^k d_k ln sqrt(gamma)."""
    v = S.variable
    dln = [S.multiply(S.number(S.rational(1, 2)), S.add(*[S.multiply(v("ginv_" + pair(a, b)), v(f"d{AXES[k]}_g_" + pair(a, b)))
                                                       for a in range(3) for b in range(3)])) for k in range(3)]
    return S.add(S.negate(S.multiply(v("alpha"), v("trK"))), *[v(f"d{AXES[k]}_beta_{AXES[k]}") for k in range(3)],
                 *[S.multiply(v("beta_" + AXES[k]), dln[k]) for k in range(3)])


class MatterCode:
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
        self.c_source = self._source()

    def parity(self, name, axis):
        th, f = self._meta[name]
        return th.parity_of(f, axis)

    def kind(self, name):
        th, f = self._meta[name]
        return th.kinds.get(f, 0)

    def var_index(self, theory, name):
        return self.offset[theory.name] + (len(theory.dynamical) if name.startswith("Pi_") else 0) + \
            theory.dynamical.index(name[3:] if name.startswith("Pi_") else name)

    # ---- the symbols the grid can give -------------------------------------------------------------------------------
    def _decl(self):
        decl = {"alpha": "U[ALPHA * NPT + p]", "trK": "U[TRK * NPT + p]", "sqrtg": "sqrt(det) * pow(chi, -1.5)"}
        for k, mu in enumerate("txyz"):
            decl["J_" + mu] = f"(EXT ? EXT[{k}L * NPT + p] : 0.0)"
        for i in range(3):
            decl["beta_" + AX[i]] = f"U[(BETAX + {i}) * NPT + p]"
            decl[f"d{AX[i]}_alpha"] = f"dal[{i}]"
            for j in range(3):
                decl[f"d{AX[i]}_beta_{AX[j]}"] = f"dbe[{j}][{i}]"
        for a, (i, j) in enumerate(PAIRS):
            decl["g_" + pair(i, j)] = f"gt[{a}] / chi"
            decl["ginv_" + pair(i, j)] = f"chi * gtu[{i}][{j}]"
            for k in range(3):
                decl[f"d{AX[k]}_g_" + pair(i, j)] = f"(dgt[{a}][{k}] / chi - gt[{a}] * dchi[{k}] / (chi * chi))"

        def grid(name, arr):
            decl[name] = f"{arr}[p]"
            for k in range(3):
                decl[f"d{AX[k]}_{name}"] = f"J1[{k}][ix[{k}]] * D1({arr}, p, STR[{k}])"
            for a in range(3):
                for b in range(a, 3):
                    nm = f"dd{AX[a]}{AX[b]}_{name}"
                    if a == b:   # D1 applied twice, like the mixed ones: the discrete div curl and curl grad vanish
                        decl[nm] = (f"(J1[{a}][ix[{a}]] * J1[{a}][ix[{a}]] * d11({arr}, p, STR[{a}], STR[{a}])"
                                    f" + J2[{a}][ix[{a}]] * D1({arr}, p, STR[{a}]))")
                    else:
                        decl[nm] = f"(J1[{a}][ix[{a}]] * J1[{b}][ix[{b}]] * d11({arr}, p, STR[{a}], STR[{b}]))"
        for th in self.theories:
            for f in th.dynamical:
                for n in (f, "Pi_" + f):
                    grid(n, f"(U + {self.var_index(th, n)}L * NPT)")
                if th.route != "hamiltonian":
                    grid("dt_" + f, f"(VEL + {self.voff[th.name] + th.dynamical.index(f)}L * NPT)")
        return decl

    def _gather(self, exprs, decl, indent="      "):
        used = set()
        for e in exprs:
            used |= S.variables(e)
        out = []
        for sym in sorted(used):
            if sym not in decl:
                raise KeyError(f"the grid has no value for the symbol {sym}")
            out.append(f"{indent}const double {_cname(sym)} = {decl[sym]};")
        return out

    # ---- C -----------------------------------------------------------------------------------------------------------
    POINT = ["    int ix[3]; index_of(p, ix);",
             "    if (!is_interior(ix)) continue;",
             "    double chi = U[CHI * NPT + p]; if (chi < CHI_FLOOR) chi = CHI_FLOOR;",
             "    double gt[6]; for (int a = 0; a < 6; a++) gt[a] = U[(GXX + a) * NPT + p];",
             "    double gtu[3][3], det; invert_sym(gt, gtu, &det);",
             "    double dchi[3]; deriv1(U + CHI * NPT, p, ix, dchi);",
             "    double dgt[6][3]; for (int a = 0; a < 6; a++) deriv1(U + (GXX + a) * NPT, p, ix, dgt[a]);",
             "    double dal[3]; deriv1(U + ALPHA * NPT, p, ix, dal);",
             "    double dbe[3][3]; for (int a = 0; a < 3; a++) deriv1(U + (BETAX + a) * NPT, p, ix, dbe[a]);",
             "    (void)dchi; (void)dgt; (void)dal; (void)dbe; (void)gtu;"]

    def _source(self):
        out = ["/* generated by simulation/numrel/emit.py from the theories' Lagrangians */",
               f"/* {self.nvel} velocity arrays in VEL (bssn_core.c) */"]
        decl = self._decl()
        lag = [th for th in self.theories if th.route != "hamiltonian"]
        # pass A: the velocities
        out.append("static void velocities(const double *U) {")
        if self.nvel:
            out.append(f"  if (!VEL) VEL = calloc({self.nvel}L * NPT, sizeof(double));")
            par = [th.parity_of(f, a) for th in self.theories for f in th.dynamical for a in range(3)]
            # in an axisymmetric run x < 0 is the rotation by pi about z: the x and y parities multiply
            parc = [th.parity_of(f, a) * (th.parity_of(f, 1) if a == 0 else 1)
                    for th in self.theories for f in th.dynamical for a in range(3)]
            kinds = [th.kinds.get(f, 0) for th in self.theories for f in th.dynamical]
            out.append(f"  static const int vpar_p[{max(1, len(par))}] = {{{', '.join(map(str, par)) or '0'}}};")
            out.append(f"  static const int vpar_c[{max(1, len(par))}] = {{{', '.join(map(str, parc)) or '0'}}};")
            out.append("  const int *vpar = CARTOON ? vpar_c : vpar_p;")
            out.append(f"  static const int vkind[{max(1, len(kinds))}] = {{{', '.join(map(str, kinds)) or '0'}}};")
        for th in lag:
            n = len(th.dynamical)
            exprs = [e for row in th.M for e in row] + th.b + [S.variable("sqrtg")]
            out += ["  #pragma omp parallel for schedule(dynamic, 64)", "  for (long p = 0; p < NPT; p++) {"] + self.POINT
            out.append("    {")
            out += self._gather(exprs, decl)
            out.append(f"      double M[{n}][{n + 1}];")
            for a in range(n):
                for b in range(n):
                    out.append(f"      M[{a}][{b}] = {c_expr(th.M[a][b], _cname)};")
                pi = f"U[{self.var_index(th, 'Pi_' + th.dynamical[a])}L * NPT + p]"
                out.append(f"      M[{a}][{n}] = s_sqrtg * {pi} - {c_expr(th.b[a], _cname)};")
            out += [f"      for (int c = 0; c < {n}; c++) {{",
                    f"        int piv = c; for (int r = c + 1; r < {n}; r++) if (fabs(M[r][c]) > fabs(M[piv][c])) piv = r;",
                    f"        for (int k = 0; k <= {n}; k++) {{ double t = M[c][k]; M[c][k] = M[piv][k]; M[piv][k] = t; }}",
                    f"        for (int r = 0; r < {n}; r++) {{ if (r == c) continue; double f = M[r][c] / M[c][c];",
                    f"          for (int k = c; k <= {n}; k++) M[r][k] -= f * M[c][k]; }}",
                    "      }"]
            for a in range(n):
                out.append(f"      VEL[{self.voff[th.name] + a}L * NPT + p] = M[{a}][{n}] / M[{a}][{a}];")
            out += ["    }", "  }"]
        if self.nvel:
            out.append(f"  nr_fill_aux(VEL, {self.nvel}, vpar, vkind);")
        out.append("}")
        # pass B: the right-hand side and the sources
        out += ["void matter_all(const double *U, double *R, double *SRC_, long NPT_, const int *NX_, int NG_,",
                "                const long *STR_, double **J1_, double **J2_) {",
                "  (void)NPT_; (void)NX_; (void)NG_; (void)STR_; (void)J1_; (void)J2_; (void)SRC_;"]
        if self.theories:
            out.append("  velocities(U);")
            rate = _rate()
            out += ["  #pragma omp parallel for schedule(dynamic, 64)", "  for (long p = 0; p < NPT; p++) {"] + self.POINT
            for th in self.theories:
                if th.route == "hamiltonian":
                    rhs = [th.rhs_s[f] for f in th.dynamical] + [th.rhs_s["Pi_" + f] for f in th.dynamical]
                    src = [th.rho_s] + th.S_down_s + th.S_ij_s
                else:
                    rhs = [S.variable("dt_" + f) for f in th.dynamical] + \
                          [S.subtract(S.multiply(S.power(S.variable("sqrtg"), (-1, 1)), th.el[f]),
                                      S.multiply(S.variable("Pi_" + f), rate)) for f in th.dynamical]
                    src = [th.rho_L] + th.S_down_L + th.S_ij_L
                out.append("    {")
                out += self._gather(rhs + src, decl)
                names = th.dynamical + ["Pi_" + f for f in th.dynamical]
                for nm, e in zip(names, rhs):
                    out.append(f"      R[{self.var_index(th, nm)}L * NPT + p] = {c_expr(e, _cname)};")
                out.append(f"      SRC[p] += {c_expr(src[0], _cname)};")
                for i in range(3):
                    out.append(f"      SRC[{1 + i}L * NPT + p] += {c_expr(src[1 + i], _cname)};")
                for a in range(6):
                    out.append(f"      SRC[{4 + a}L * NPT + p] += {c_expr(src[4 + a], _cname)};")
                out.append("    }")
            out.append("  }")
        out.append("}")
        # at rest: each theory's momenta set to their value at zero velocity, Pi = b / sqrt(gamma)
        out += ["void matter_rest(double *U) {", "  nr_symmetry(U);"]
        for th in lag:
            out += ["  #pragma omp parallel for schedule(dynamic, 64)", "  for (long p = 0; p < NPT; p++) {"] + self.POINT
            out.append("    {")
            out += self._gather(th.b + [S.variable("sqrtg")], decl)
            for a, f in enumerate(th.dynamical):
                out.append(f"      U[{self.var_index(th, 'Pi_' + f)}L * NPT + p] = {c_expr(th.b[a], _cname)} / s_sqrtg;")
            out += ["    }", "  }"]
        out += ["  nr_symmetry(U);", "}"]
        # diagnostics: each gauge-fixed component's constraint (per unit proper volume) and its source
        out += ["void matter_diag(double *U, double *OUT) {", "  nr_symmetry(U);",
                "  if (NP > 0) particles_deposit(U, PS);"]
        if self.diag_names:
            out.append("  velocities(U);")
            out += ["  #pragma omp parallel for schedule(dynamic, 64)", "  for (long p = 0; p < NPT; p++) {"] + self.POINT
            k = 0
            for th in self.theories:
                for g, e in getattr(th, "constraints", {}).items():
                    srcs = th.gauge_sources.get(g, S.ZERO) if hasattr(th, "gauge_sources") else S.ZERO
                    con = S.multiply(S.power(S.variable("sqrtg"), (-1, 1)), e)
                    out.append("    {")
                    out += self._gather([con, srcs], decl)
                    out.append(f"      OUT[{2 * k}L * NPT + p] = {c_expr(con, _cname)};")
                    out.append(f"      OUT[{2 * k + 1}L * NPT + p] = {c_expr(srcs, _cname)};")
                    out.append("    }")
                    k += 1
            out.append("  }")
        out.append("}")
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
    return MatterCode(theories)
