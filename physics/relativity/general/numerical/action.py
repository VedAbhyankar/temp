"""A field theory from its action, put in 3+1 form and turned into evolution equations and sources for gravity.

The theory is a Lagrangian L(fields, their first derivatives; g^mu_nu), a scalar, with the action
S = int L sqrt(-g) d^4x. In the 3+1 split (Arnowitt, Deser and Misner 1962) the metric is
    ds^2 = -alpha^2 dt^2 + gamma_ij (dx^i + beta^i dt)(dx^j + beta^j dt),
so sqrt(-g) = alpha sqrt(gamma) and the inverse metric is
    g^00 = -1/alpha^2,  g^0i = beta^i/alpha^2,  g^ij = gamma^ij - beta^i beta^j / alpha^2.
The engine writes L in these symbols (`Context.ginv4`) and works with the density Ld = alpha sqrt(gamma) L. Each
step below is done by the symbolic derivative of mathematics.symbolic, exactly:

1. Momenta. pi_a = dLd/d(d_t f_a) for each component f_a whose time derivative appears. Components with none are
   not dynamical (the time part of a gauge potential); they are fixed by a gauge choice given with the theory.
2. Legendre transform. For a Lagrangian quadratic in the velocities v_a = d_t f_a (every classical field theory of
   first order: Klein-Gordon, Maxwell, Proca, sigma models), pi = M v + b with M_ab = d pi_a / d v_b independent of v
   (checked, refused otherwise: error FT1) and b = pi at v = 0, so v = M^-1 (pi - b), M inverted by Gauss-Jordan on
   expressions (refused where M is singular on the dynamical components: FT2). The Hamiltonian density is
   H = pi_a v_a - Ld with v replaced.
3. Hamilton's equations, the Euler-Lagrange equations of S in first-order form:
       d_t f_a = dH/dpi_a,      d_t pi_a = -dH/df_a + D_k (dH/d(d_k f_a)),
   D_k the total spatial derivative (the chain rule through every symbol: fields, their derivatives, the momenta and
   the metric, with d_k gamma^ij = -gamma^ia gamma^jb d_k gamma_ab and d_k sqrt(gamma) = sqrt(gamma) gamma^ab
   d_k gamma_ab / 2).
4. Sources of gravity. The stress-energy T^mu_nu = (2/sqrt(-g)) d(sqrt(-g) L)/d g_mu_nu projected on the normal
   n = (1/alpha, -beta/alpha) and on space gives
       rho = (1/sqrt(gamma)) dH/dalpha,   S_i = -(1/sqrt(gamma)) dH/dbeta^i,   S^ij = -(2/(alpha sqrt(gamma))) dH/dgamma_ij.
   Proof: H = alpha sqrt(gamma) rho - beta^i sqrt(gamma) S_i is the matter part of the ADM Hamiltonian (its
   lapse and shift multiply the energy and momentum densities); and at fixed pi, dH/dq = -dLd/dq for any parameter q
   that is not a velocity (Legendre). For gamma_ij at fixed alpha and beta^i, dLd/dgamma_ij = (alpha sqrt(gamma)/2)
   (T^ij + 2 beta^(i T^j)0 + beta^i beta^j T^00) = (alpha sqrt(gamma)/2) S^ij, because g_0i = gamma_ij beta^j and
   g_00 = -alpha^2 + gamma_ij beta^i beta^j move with gamma_ij, and gamma^i_mu T^mu nu gamma^j_nu with gamma^i_0 = beta^i
   is the same sum.

6. The Lagrangian route (`route="lagrangian"`, the default): rules 2 to 4 without the symbolic inverse; see
   `_derive_lagrangian`. Rule 5 holds for it too: the grid carries Pi = pi / sqrt(gamma).

5. The momenta evolved as scalars. pi_a is a density (weight one: pi = sqrt(gamma) Pi), and inside a forming horizon
   sqrt(gamma) grows by orders of magnitude, so the grid carries Pi_a = pi_a / sqrt(gamma) instead. With
   d_t ln sqrt(gamma) = -alpha K + d_k beta^k + beta^k d_k ln sqrt(gamma) (the trace of d_t gamma_ij) and
   d_k pi = sqrt(gamma)(d_k Pi + Pi d_k ln sqrt(gamma)), d_k ln sqrt(gamma) = gamma^ab d_k gamma_ab / 2:
       d_t Pi_a = (d_t pi_a) / sqrt(gamma) - Pi_a (-alpha K + d_k beta^k + beta^k d_k ln sqrt(gamma)),
   every expression of rules 3 and 4 with pi and its derivatives so replaced (`scalar_form`).

The C of these expressions is written by simulation/numrel/emit.py; the gravity they feed is gravity.py's.
"""

TIER = (15, "d")  # the tier that introduced this module

from mathematics.analysis import symbolic as S
from physics.analytical import field_theory

AXES = "xyz"
PAIRS = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]


class FieldTheoryError(ArithmeticError):
    """An inadmissible 3+1 field-theory Lagrangian, carrying an error code (FT1 to FT6) and message."""

    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def pair(i, j):
    """Canonical symmetric spatial-index suffix (such as `xy`) for tensor indices `i`, `j` in 0..2."""
    return AXES[min(i, j)] + AXES[max(i, j)]


def v(name):
    """Shorthand constructor returning the symbolic variable expression for `name`."""
    return S.variable(name)


class Context:
    """The symbols a Lagrangian is written in."""

    alpha = v("alpha")
    sqrtg = v("sqrtg")

    def beta(self, i):
        return v("beta_" + AXES[i])

    def g(self, i, j):
        return v("g_" + pair(i, j))

    def ginv(self, i, j):
        return v("ginv_" + pair(i, j))

    def field(self, f):
        return v(f)

    def d(self, f, mu):
        """d_mu f, mu = 0 for time, 1..3 for x, y, z."""
        return v("dt_" + f) if mu == 0 else v(f"d{AXES[mu - 1]}_" + f)

    def ginv4(self, mu, nu):
        a2 = S.power(self.alpha, (-2, 1))
        if mu == 0 and nu == 0:
            return S.negate(a2)
        if mu == 0 or nu == 0:
            k = (nu if mu == 0 else mu) - 1
            return S.multiply(self.beta(k), a2)
        i, j = mu - 1, nu - 1
        return S.subtract(self.ginv(i, j), S.multiply(self.beta(i), self.beta(j), a2))

    def contract(self, f, h):
        """g^mu_nu d_mu f d_nu h."""
        return S.add(*[S.multiply(self.ginv4(m, n), self.d(f, m), self.d(h, n)) for m in range(4) for n in range(4)])


class FieldTheory:
    """A theory: its component names, its Lagrangian as a function of a Context, the value each component takes far
    away, and its parity under reflections (+1 a scalar, or a function (component, axis) -> +-1)."""

    def __init__(self, name, components, lagrangian, far=None, parity=None, gauge=None, kinds=None,
                 route="lagrangian"):
        self.name, self.components = name, list(components)
        self.L = lagrangian(Context())
        self.far = far or {c: 0.0 for c in self.components}
        self.parity_of = parity or (lambda comp, axis: 1)
        self.gauge = gauge or {}
        self.kinds = kinds or {}   # component -> 1, 2, 3 for a vector's x, y, z component (rotations), else scalar
        self.route = route
        self._constraints()
        if route == "hamiltonian":
            self._derive()
        else:
            self._derive_lagrangian()

    def _constraints(self):
        """The Euler-Lagrange equation of each component the gauge fixes (its time derivative absent): a constraint the
        evolution keeps but does not impose (Gauss's law for the time part of a gauge potential). Written in the
        symbols of the 3+1 split; the gauge's values substituted after the variation."""
        c = Context()
        Ld = S.multiply(c.alpha, c.sqrtg, self.L)
        self.constraints = {}
        for f in self.components:
            if f not in self.gauge:
                continue
            flux = [total_d(S.derivative(Ld, f"d{AXES[k]}_" + f), k) for k in range(3)]
            e = S.subtract(S.derivative(Ld, f), S.add(*flux))
            for name, value in self.gauge.items():
                e = S.substitute(e, {name: value})
                e = S.substitute(e, {sym: S.number(0) for sym in S.variables(e)
                                     if sym.startswith("d") and sym.endswith("_" + name)})
            self.constraints[f] = e

    # ---- steps 1 to 4 ------------------------------------------------------------------------------------------------
    def _gauged_density(self):
        c = Context()
        Ld = S.multiply(c.alpha, c.sqrtg, self.L)
        for name, value in self.gauge.items():
            Ld = S.substitute(Ld, {name: value})
            for mu in range(4):   # a gauge-fixed component's derivatives vanish with it
                Ld = S.substitute(Ld, {c.d(name, mu)[1][0][1][0][0][1]: S.number(0)})
        return Ld

    def _derive_lagrangian(self):
        """Route 6: the Euler-Lagrange equations in first-order form, the velocities found on the grid.

        d_t f_a = v_a, where M v = pi - b is solved at each point in numbers (M_ab = d^2 Ld / dv_a dv_b and b_a = dLd/dv_a
        at v = 0, as expressions); d_t pi_a = dLd/df_a - D_k dLd/d(d_k f_a), Euler-Lagrange's equation with
        pi_a = dLd/dv_a, its right side holding v and its spatial derivatives (taken on the grid from the v found). The
        sources by the Legendre property dH/dq at fixed pi = -dLd/dq at fixed v:
            rho = -(1/sqrt(gamma)) dLd/dalpha,  S_i = (1/sqrt(gamma)) dLd/dbeta^i,  S^ij = (2/(alpha sqrt(gamma))) dLd/dgamma_ij.
        Nothing is inverted symbolically, so a vector field's kinetic matrix (sqrt(gamma)/alpha) gamma^ij never
        produces the products gamma_ik gamma^kj that the symbolic module cannot cancel."""
        c = Context()
        Ld = self._gauged_density()
        try:  # the kinetic form is the density row's (physics/analytical/field_theory.py), shared
            self.dynamical, self.M, self.b = field_theory.kinetic_form(Ld, self.components, self.name)
        except field_theory.FieldTheoryError as refused:
            raise FieldTheoryError(refused.code, str(refused).split(": ", 1)[1]) from refused
        self.el = {}
        for f in self.dynamical:
            flux = [total_d(S.derivative(Ld, f"d{AXES[k]}_" + f), k) for k in range(3)]
            self.el[f] = S.subtract(S.derivative(Ld, f), S.add(*flux))
        inv_sqrtg = S.power(c.sqrtg, (-1, 1))
        self.rho_L = S.negate(S.multiply(inv_sqrtg, S.derivative(Ld, "alpha")))
        self.S_down_L = [S.multiply(inv_sqrtg, S.derivative(Ld, "beta_" + AXES[i])) for i in range(3)]
        dLdg = metric_derivative(Ld)
        factor = S.multiply(S.number(2), S.power(c.alpha, (-1, 1)), inv_sqrtg)
        S_up = {(i, j): S.multiply(factor, dLdg[(i, j)]) for (i, j) in PAIRS}
        self.S_ij_L = []
        for (i, j) in PAIRS:
            terms = [S.multiply(c.g(i, a), c.g(j, bb), S_up[(min(a, bb), max(a, bb))]) for a in range(3) for bb in range(3)]
            self.S_ij_L.append(S.add(*terms))
        # the charges of the gauge-fixed components: dL/dA_t at the gauge, per unit proper volume
        Lfull = S.multiply(c.alpha, c.sqrtg, self.L)
        self.gauge_sources = {}
        for name, value in self.gauge.items():
            e = S.derivative(Lfull, name)
            e = S.substitute(e, {name: value})
            for mu in range(4):
                e = S.substitute(e, {c.d(name, mu)[1][0][1][0][0][1]: S.number(0)})
            self.gauge_sources[name] = S.multiply(inv_sqrtg, e)

    def _derive(self):
        c = Context()
        Ld = S.multiply(c.alpha, c.sqrtg, self.L)
        for name, value in self.gauge.items():
            Ld = S.substitute(Ld, {name: value})
            for mu in range(4):   # a gauge-fixed component's derivatives vanish with it
                Ld = S.substitute(Ld, {c.d(name, mu)[1][0][1][0][0][1]: S.number(0)})
        here = S.variables(Ld)
        self.dynamical = [f for f in self.components if "dt_" + f in here]
        vel = ["dt_" + f for f in self.dynamical]
        pis = [S.derivative(Ld, u) for u in vel]
        n = len(vel)
        M = [[S.derivative(pis[a], vel[b]) for b in range(n)] for a in range(n)]
        for row in M:
            for e in row:
                if any(u in S.variables(e) for u in vel):
                    raise FieldTheoryError("FT1", f"{self.name}: the Lagrangian is not quadratic in the velocities")
        zero = {u: S.number(0) for u in vel}
        b = [S.substitute(p, zero) for p in pis]
        Minv = _invert(M, self.name)
        P = [v("pi_" + f) for f in self.dynamical]
        vsol = [S.add(*[S.multiply(Minv[a][k], S.subtract(P[k], b[k])) for k in range(n)]) for a in range(n)]
        subs = dict(zip(vel, vsol))
        H = contract(S.subtract(S.add(*[S.multiply(P[a], vsol[a]) for a in range(n)]), S.substitute(Ld, subs)))
        self.H = H
        self.rhs = {}
        for a, f in enumerate(self.dynamical):
            self.rhs[f] = S.derivative(H, "pi_" + f)
            flux = [total_d(S.derivative(H, f"d{AXES[k]}_" + f), k) for k in range(3)]
            self.rhs["pi_" + f] = S.add(S.negate(S.derivative(H, f)), *flux)
        inv_sqrtg = S.power(c.sqrtg, (-1, 1))
        self.rho = S.multiply(inv_sqrtg, S.derivative(H, "alpha"))
        self.S_down = [S.negate(S.multiply(inv_sqrtg, S.derivative(H, "beta_" + AXES[i]))) for i in range(3)]
        dHdg = metric_derivative(H)
        factor = S.multiply(S.number(-2), S.power(c.alpha, (-1, 1)), inv_sqrtg)
        S_up = {(i, j): S.multiply(factor, dHdg[(i, j)]) for (i, j) in PAIRS}
        g = lambda i, j: c.g(i, j)
        self.S_ij = []
        for (i, j) in PAIRS:
            terms = [S.multiply(g(i, a), g(j, bb), S_up[(min(a, bb), max(a, bb))]) for a in range(3) for bb in range(3)]
            self.S_ij.append(S.add(*terms))
        self.scalar_form()

    def scalar_form(self):
        """Rule 5: the equations in Pi = pi / sqrt(gamma); self.rhs_s, rho_s, S_down_s, S_ij_s."""
        c = Context()
        dln = [S.multiply(S.number(S.rational(1, 2)), S.add(*[S.multiply(c.ginv(a, b), v(f"d{AXES[k]}_g_" + pair(a, b)))
                                                               for a in range(3) for b in range(3)])) for k in range(3)]
        table = {}
        for f in self.dynamical:
            table["pi_" + f] = S.multiply(c.sqrtg, v("Pi_" + f))
            for k in range(3):
                table[f"d{AXES[k]}_pi_" + f] = S.multiply(c.sqrtg, S.add(v(f"d{AXES[k]}_Pi_" + f),
                                                                       S.multiply(v("Pi_" + f), dln[k])))
        sub = lambda e: S.substitute(e, table)
        self.rhs_s = {}
        rate = S.add(S.negate(S.multiply(c.alpha, v("trK"))), *[v(f"d{AXES[k]}_beta_{AXES[k]}") for k in range(3)],
                     *[S.multiply(c.beta(k), dln[k]) for k in range(3)])
        for f in self.dynamical:
            self.rhs_s[f] = sub(self.rhs[f])
            self.rhs_s["Pi_" + f] = S.subtract(S.multiply(S.power(c.sqrtg, (-1, 1)), sub(self.rhs["pi_" + f])),
                                               S.multiply(v("Pi_" + f), rate))
        self.rho_s = sub(self.rho)
        self.S_down_s = [sub(e) for e in self.S_down]
        self.S_ij_s = [sub(e) for e in self.S_ij]


def _invert(M, name):
    """M^-1 for the kinetic matrix: block by block (the components that M couples), a 1 x 1 block by its reciprocal,
    a 3 x 3 block equal to s gamma^ij (a vector field's) by gamma_ij / s, any other block by Gauss-Jordan."""
    n = len(M)
    out = [[S.ZERO] * n for _ in range(n)]
    seen, blocks = set(), []
    for i in range(n):
        if i in seen:
            continue
        block, stack = [], [i]
        while stack:
            a = stack.pop()
            if a in seen:
                continue
            seen.add(a)
            block.append(a)
            stack += [b for b in range(n) if b not in seen and (M[a][b] != S.ZERO or M[b][a] != S.ZERO)]
        blocks.append(sorted(block))
    c = Context()
    for blk in blocks:
        sub = [[M[a][b] for b in blk] for a in blk]
        if len(blk) == 1:
            if sub[0][0] == S.ZERO:
                raise FieldTheoryError("FT2", f"{name}: the kinetic matrix is singular on the dynamical components")
            out[blk[0]][blk[0]] = S.power(sub[0][0], (-1, 1))
            continue
        if len(blk) == 3:
            s = S.divide(sub[0][0], c.ginv(0, 0))
            if all(S.subtract(sub[a][b], S.multiply(s, c.ginv(a, b))) == S.ZERO for a in range(3) for b in range(3)):
                inv_s = S.power(s, (-1, 1))
                for a in range(3):
                    for b in range(3):
                        out[blk[a]][blk[b]] = S.multiply(inv_s, c.g(a, b))
                continue
        inv = _gauss_jordan(sub, name)
        for a in range(len(blk)):
            for b in range(len(blk)):
                out[blk[a]][blk[b]] = inv[a][b]
    return out


def _gauss_jordan(M, name):
    n = len(M)
    A = [row[:] + [S.number(1 if i == j else 0) for j in range(n)] for i, row in enumerate(M)]
    for col in range(n):
        piv = next((r for r in range(col, n) if A[r][col] != S.ZERO), None)
        if piv is None:
            raise FieldTheoryError("FT2", f"{name}: the kinetic matrix is singular on the dynamical components")
        A[col], A[piv] = A[piv], A[col]
        inv = S.power(A[col][col], (-1, 1))
        A[col] = [S.multiply(inv, e) for e in A[col]]
        for r in range(n):
            if r != col and A[r][col] != S.ZERO:
                fac = A[r][col]
                A[r] = [S.subtract(A[r][k], S.multiply(fac, A[col][k])) for k in range(2 * n)]
    return [row[n:] for row in A]


def _metric_pair(name):
    """('g', i, j) or ('ginv', i, j) for a metric symbol, else None."""
    if name.startswith("ginv_") and len(name) == 7:
        return "ginv", AXES.index(name[5]), AXES.index(name[6])
    if name.startswith("g_") and len(name) == 4:
        return "g", AXES.index(name[2]), AXES.index(name[3])
    return None


def contract(e):
    """e with every complete sum over k of gamma_ik gamma^kj times a common factor replaced by delta_i^j times it:
    the three monomials of the sum must be present with equal coefficients. Repeated until none is left. An identity
    of the metric and its inverse; the symbolic module does not know it, and the Legendre transform produces many."""
    while True:
        terms = list(e[1])
        index = {}
        for t, (coef, mono) in enumerate(terms):
            gs = [(f, _metric_pair(f[0][1])) for f in mono if f[0][0] == "var" and _metric_pair(f[0][1])]
            for (fa, pa) in gs:
                if pa[0] != "g":
                    continue
                for (fb, pb) in gs:
                    if pb[0] != "ginv":
                        continue
                    for k in set((pa[1], pa[2])) & set((pb[1], pb[2])):
                        ia, ib = [pa[1], pa[2]], [pb[1], pb[2]]
                        ia.remove(k)
                        ib.remove(k)
                        rest = []
                        for f in mono:
                            if f is fa or f is fb:
                                ex = (f[1][0] - f[1][1], f[1][1])
                                if ex[0] != 0:
                                    rest.append((f[0], ex))
                            else:
                                rest.append(f)
                        index.setdefault((coef, tuple(rest), ia[0], ib[0]), {})[k] = t
        used, adds = set(), []
        for (coef, rest, i, j), ks in index.items():
            ts = set(ks.values())
            if len(ks) == 3 and len(ts) == 3 and not (ts & used):
                used |= ts
                if i == j:
                    adds.append(S.multiply(S.number(coef), *[S.power(("sum", ((S.ONE_R, ((bb, S.ONE_R),)),)), x)
                                                             for bb, x in rest]))
        if not used:
            return e
        keep = [term for t, term in enumerate(terms) if t not in used]
        e = S.add(("sum", tuple(keep)) if keep else S.ZERO, *adds)


def _d_symbol(name, k):
    """The symbol of d_k of a symbol, or None for one whose derivative is written through others."""
    ax = AXES[k]
    if name.startswith("d") and len(name) > 2 and name[1] in AXES and name[2] == "_":   # dx_f -> ddxy_f
        j = name[1]
        a, b = sorted(j + ax)
        return f"dd{a}{b}_" + name[3:]
    if name.startswith(("ginv_", "sqrtg", "dd")):
        return None
    return f"d{ax}_" + name


def total_d(e, k):
    """D_k e: the total derivative along axis k by the chain rule through every symbol (the density row's
    field_theory.total_derivative, with the metric's symbols written through gamma_ij's derivatives)."""
    c = Context()

    def symbol(name, mu):
        if name.startswith("ginv_"):
            i, j = AXES.index(name[5]), AXES.index(name[6])
            return S.negate(S.add(*[S.multiply(c.ginv(i, a), c.ginv(j, b), v(f"d{AXES[k]}_g_" + pair(a, b)))
                                    for a in range(3) for b in range(3)]))
        if name == "sqrtg":
            return S.multiply(S.number(S.rational(1, 2)), c.sqrtg,
                              S.add(*[S.multiply(c.ginv(a, b), v(f"d{AXES[k]}_g_" + pair(a, b)))
                                      for a in range(3) for b in range(3)]))
        if name.startswith("dd"):
            raise FieldTheoryError("FT3", "a second derivative under a flux: the theory is not of first order")
        return v(_d_symbol(name, k))

    return field_theory.total_derivative(e, k + 1, symbol)


def metric_derivative(e):
    """dE/dgamma_ij for i <= j as a symmetric tensor's components (half the symbol's derivative off the diagonal),
    through gamma^ij and sqrt(gamma): d gamma^ab / d gamma_ij = -(gamma^ai gamma^jb + gamma^aj gamma^ib)/2 and
    d sqrt(gamma) / d gamma_ij = sqrt(gamma) gamma^ij / 2."""
    c = Context()
    out = {}
    names = S.variables(e)
    for (i, j) in PAIRS:
        half = S.number(S.rational(1, 1) if i == j else S.rational(1, 2))
        part = S.multiply(half, S.derivative(e, "g_" + pair(i, j)))
        terms = [part]
        for (a, b) in PAIRS:
            name = "ginv_" + pair(a, b)
            if name not in names:
                continue
            dg = S.multiply(S.number(S.rational(-1, 2)),
                            S.add(S.multiply(c.ginv(a, i), c.ginv(j, b)), S.multiply(c.ginv(a, j), c.ginv(i, b))))
            # the symbol ginv_ab stands for both entries ab and ba, whose two terms of the chain rule its
            # derivative already sums
            terms.append(S.multiply(S.derivative(e, name), dg))
        if "sqrtg" in names:
            terms.append(S.multiply(S.derivative(e, "sqrtg"), S.number(S.rational(1, 2)), c.sqrtg, c.ginv(i, j)))
        out[(i, j)] = S.add(*terms)
    return out
