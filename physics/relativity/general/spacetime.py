"""A metric as a type: g_mu_nu(x) as exact symbolic expressions, and what follows from it by differentiation alone.

A `Metric` holds four coordinate names x^0..x^3 and the ten components g_mu_nu = g_nu_mu as expressions of
mathematics.symbolic. Everything else is derived from them by the rules of that module (exact, no rounding):

1. The inverse g^mu_nu. Where the metric falls into blocks that do not mix (g_ij = 0 between blocks), each block is
   inverted by its adjugate over its determinant (Cramer's rule): for a block A, A adj(A) = det(A) I, so
   A^-1 = adj(A) / det(A) wherever det(A) != 0. A metric may bring its inverse in closed form (Kerr-Schild:
   g^mu_nu = eta^mu_nu - f l^mu l^nu for a null l); `check_inverse` encloses g g^-1 - I at points.
2. The Christoffel symbols of the second kind,
       Gamma^mu_ab = (1/2) g^mu_nu (d_a g_nu_b + d_b g_nu_a - d_nu g_ab).
   Proof: the Levi-Civita connection is the one connection that is torsion-free (Gamma^mu_ab = Gamma^mu_ba) and keeps
   the metric (nabla g = 0). Writing nabla_a g_nu_b = 0 three times with the indices cycled and adding two, less the
   third, leaves 2 Gamma_nu_ab = d_a g_nu_b + d_b g_nu_a - d_nu g_ab; raising nu with g^mu_nu gives the formula.
3. Geodesics of a massive body. The action S = -m c int sqrt(-g_mu_nu xdot^mu xdot^nu) dlambda is invariant under a
   change of the parameter lambda. Its Euler-Lagrange equations, with lambda chosen as proper length
   (g_mu_nu xdot^mu xdot^nu = -1, xdot = dx/d(c tau)), are
       xddot^mu + Gamma^mu_ab xdot^a xdot^b = 0.
   Proof: with L = sqrt(-g v v), dL/dv^mu = -g_mu_nu v^nu / L and dL/dx^mu = -(1/2) d_mu g_ab v^a v^b / L. With L = 1
   along the curve (the chosen parameter) the Euler-Lagrange equation reads d/dlambda(g_mu_nu v^nu) =
   (1/2) d_mu g_ab v^a v^b; expanding the left side and using rule 2 gives the geodesic equation. The same equation is
   the Euler-Lagrange equation of E = (1/2) g_mu_nu v^mu v^nu, whose first integral g v v is then constant: the
   parameter is affine, and the constant is -1 for a body, 0 for light.
4. Light. A ray extremizes E with g v v = 0 (the null condition): the same equation of rule 3 with the constant 0.
   The square-root action has no value on a null curve, so light takes E's form.
5. Hamilton's form. The Legendre transform of E gives p_mu = g_mu_nu v^nu and H = (1/2) g^mu_nu p_mu p_nu, with
   dx^mu/dlambda = dH/dp_mu = g^mu_nu p_nu and dp_mu/dlambda = -dH/dx^mu = -(1/2) d_mu g^ab p_a p_b. The equations
   are Euler-Lagrange's of rule 3 written as first-order ones (the transform is invertible where det g != 0). A
   coordinate that H does not hold has its p conserved (Noether): p_t = -E/c and p_phi = L for a static, axisymmetric
   metric.
6. Proper time along a timelike geodesic: dtau = sqrt(-g_mu_nu dx^mu dx^nu) / c. With lambda = c tau (rule 3),
   tau = lambda / c, and the constraint g v v = -1 is the run's check of its own accuracy.
7. Curvature. R^r_smn = d_m Gamma^r_ns - d_n Gamma^r_ms + Gamma^r_ml Gamma^l_ns - Gamma^r_nl Gamma^l_ms (the
   commutator of covariant derivatives on a vector), R_sn = R^r_srn, R = g^sn R_sn, K = R_abcd R^abcd. The
   derivatives of Gamma are symbolic; the products and contractions are taken at a point in interval arithmetic
   (mathematics.interval), so each component comes as an enclosure.

Derivation: docs/notes/tier_notes/tier15b.md, "The metric as a type".
"""

TIER = (15, "b")  # the tier that introduced this module (Tier 15b re-opened: geodesics of any metric)

from mathematics.analysis import symbolic as S
from mathematics.core.interval import Interval, expression_range


class MetricError(ValueError):
    """A metric that cannot be built: a component not symmetric, a block whose determinant is 0."""


def _det(m):
    """The determinant of a square matrix of expressions, by cofactors along the first row (exact)."""
    n = len(m)
    if n == 1:
        return m[0][0]
    if n == 2:
        return S.subtract(S.multiply(m[0][0], m[1][1]), S.multiply(m[0][1], m[1][0]))
    parts = []
    for j in range(n):
        if m[0][j] == S.ZERO:
            continue
        minor = [row[:j] + row[j + 1:] for row in m[1:]]
        term = S.multiply(m[0][j], _det(minor))
        parts.append(term if j % 2 == 0 else S.negate(term))
    return S.add(*parts)


def _inverse_block(m):
    """adj(m) / det(m) (rule 1)."""
    n = len(m)
    if n == 1:
        if m[0][0] == S.ZERO:
            raise MetricError("a diagonal component is 0: the metric is degenerate there")
        return [[S.power(m[0][0], -1)]]
    det = _det(m)
    if det == S.ZERO:
        raise MetricError("a block of the metric has determinant 0")
    inv_det = S.power(det, -1)
    out = [[S.ZERO] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            minor = [row[:i] + row[i + 1:] for k, row in enumerate(m) if k != j]
            cof = _det(minor)
            out[i][j] = S.multiply(cof if (i + j) % 2 == 0 else S.negate(cof), inv_det)
    return out


def _blocks(g):
    """The coordinates in groups that the metric does not mix: connected parts of the graph g_ij != 0."""
    n = len(g)
    group = list(range(n))

    def root(i):
        while group[i] != i:
            i = group[i]
        return i

    for i in range(n):
        for j in range(n):
            if i != j and g[i][j] != S.ZERO:
                group[root(i)] = root(j)
    found = {}
    for i in range(n):
        found.setdefault(root(i), []).append(i)
    return sorted(found.values())


class Metric:
    """g_mu_nu(x) on the coordinates `coordinates` (four names; x^0 = c t in metres where the metric is in SI).

    components: {(i, j): expression}; a missing pair is 0; (i, j) and (j, i) may both be given only if equal.
    inverse: optional closed-form g^mu_nu as a 4x4 list of expressions (checked by `check_inverse`).
    parameters: the named constants the expressions hold, {name: float} (G M / c^2, a, Q, ...), substituted at a run.
    auxiliary: {name: (expression, {coordinate: partial})}: a function of the coordinates the components hold as a
    variable of its own (Kerr-Schild's r, defined by a quartic), with its value and its partial derivatives as
    expressions. Every derivative here is total: d e/d x = de/dx + sum over auxiliaries de/du du/dx (the chain rule).
    """

    def __init__(self, name, coordinates, components, inverse=None, parameters=None, signature=(-1, 1, 1, 1),
                 auxiliary=None):
        self.name, self.coordinates = name, tuple(coordinates)
        n = len(self.coordinates)
        g = [[S.ZERO] * n for _ in range(n)]
        for (i, j), e in components.items():
            if g[i][j] != S.ZERO and g[i][j] != e:
                raise MetricError(f"g_{i}{j} given twice with two values: a metric is symmetric")
            g[i][j] = g[j][i] = e
        self.g = g
        self.parameters = dict(parameters or {})
        self.signature = signature
        self._inverse = inverse
        self._gamma = None
        self.auxiliary = dict(auxiliary or {})

    def d(self, e, x):
        """The total derivative of e along the coordinate x (the chain rule through each auxiliary)."""
        out = S.derivative(e, x)
        for name, (_, partials) in self.auxiliary.items():
            if x in partials and partials[x] != S.ZERO:
                du = S.derivative(e, name)
                if du != S.ZERO:
                    out = S.add(out, S.multiply(du, partials[x]))
        return out

    # ---- algebra ----------------------------------------------------------------------------------------------------

    def inverse(self):
        """g^mu_nu (rule 1), computed once."""
        if self._inverse is None:
            n = len(self.g)
            inv = [[S.ZERO] * n for _ in range(n)]
            for block in _blocks(self.g):
                sub = _inverse_block([[self.g[i][j] for j in block] for i in block])
                for a, i in enumerate(block):
                    for b, j in enumerate(block):
                        inv[i][j] = sub[a][b]
            self._inverse = inv
        return self._inverse

    def christoffel(self):
        """Gamma[mu][a][b] (rule 2), symmetric in a, b, computed once."""
        if self._gamma is None:
            n, x, g, gi = len(self.g), self.coordinates, self.g, self.inverse()
            dg = [[[self.d(g[i][j], x[k]) for k in range(n)] for j in range(n)] for i in range(n)]
            first = [[[S.ZERO] * n for _ in range(n)] for _ in range(n)]  # Gamma_nu_ab
            for nu in range(n):
                for a in range(n):
                    for b in range(a, n):
                        e = S.add(dg[nu][b][a], dg[nu][a][b], S.negate(dg[a][b][nu]))
                        first[nu][a][b] = first[nu][b][a] = S.multiply(S.number((1, 2)), e)
            gamma = [[[S.ZERO] * n for _ in range(n)] for _ in range(n)]
            for mu in range(n):
                for a in range(n):
                    for b in range(a, n):
                        e = S.add(*[S.multiply(gi[mu][nu], first[nu][a][b]) for nu in range(n)
                                    if gi[mu][nu] != S.ZERO and first[nu][a][b] != S.ZERO])
                        gamma[mu][a][b] = gamma[mu][b][a] = e
            self._gamma = gamma
        return self._gamma

    def geodesic_accelerations(self, velocity):
        """The accelerations xddot^mu = -Gamma^mu_ab v^a v^b (rules 3, 4), v^a the variables named in `velocity`."""
        n, gamma = len(self.g), self.christoffel()
        v = [S.variable(name) for name in velocity]
        out = []
        for mu in range(n):
            parts = []
            for a in range(n):
                for b in range(n):
                    if gamma[mu][a][b] != S.ZERO:
                        parts.append(S.multiply(gamma[mu][a][b], v[a], v[b]))
            out.append(S.negate(S.add(*parts)))
        return out

    def norm(self, velocity):
        """g_mu_nu v^mu v^nu: -1 along a body's geodesic parametrized by c tau, 0 along light (rules 3, 4, 6)."""
        n = len(self.g)
        v = [S.variable(name) for name in velocity]
        return S.add(*[S.multiply(self.g[i][j], v[i], v[j]) for i in range(n) for j in range(n)
                       if self.g[i][j] != S.ZERO])

    def hamiltonian(self, momentum):
        """H = (1/2) g^mu_nu p_mu p_nu (rule 5), p_mu the variables named in `momentum`."""
        n, gi = len(self.g), self.inverse()
        p = [S.variable(name) for name in momentum]
        return S.multiply(S.number((1, 2)), S.add(*[S.multiply(gi[i][j], p[i], p[j]) for i in range(n)
                                                       for j in range(n) if gi[i][j] != S.ZERO]))

    def hamilton_equations(self, momentum):
        """(dx^mu/dlambda, dp_mu/dlambda) = (dH/dp_mu, -dH/dx^mu) by symbolic differentiation of H (rule 5)."""
        h = self.hamiltonian(momentum)
        return ([S.derivative(h, p) for p in momentum], [S.negate(self.d(h, x)) for x in self.coordinates])

    def conserved(self):
        """The coordinates no component holds: each gives a conserved p_mu = g_mu_nu v^nu (rule 5, Noether)."""
        held = set()
        for row in self.g:
            for e in row:
                held |= S.variables(e)
        return [i for i, x in enumerate(self.coordinates) if x not in held]

    def bound(self, values):
        """The components with the parameters put in: a Metric whose expressions hold only coordinates."""
        table = {k: S.number(float(v)) for k, v in values.items()}
        comps = {(i, j): S.substitute(self.g[i][j], table) for i in range(4) for j in range(i, 4)
                 if self.g[i][j] != S.ZERO}
        inv = None
        if self._inverse is not None:
            inv = [[S.substitute(e, table) for e in row] for row in self._inverse]
        aux = {k: (S.substitute(e, table), {x: S.substitute(p, table) for x, p in parts.items()})
               for k, (e, parts) in self.auxiliary.items()}
        return Metric(self.name, self.coordinates, comps, inverse=inv, signature=self.signature, auxiliary=aux)

    # ---- enclosures at a point (rule 7) -----------------------------------------------------------------------------

    def _box(self, point):
        box = {x: (v if isinstance(v, Interval) else Interval(float(v))) for x, v in zip(self.coordinates, point)}
        box.update({k: Interval(float(v)) for k, v in self.parameters.items()})
        for name, (e, _) in self.auxiliary.items():
            box[name] = expression_range(e, box)
        return box

    def components_at(self, point):
        box = self._box(point)
        return [[expression_range(e, box) for e in row] for row in self.g]

    def check_inverse(self, point):
        """The largest end of |g g^-1 - I| at a point, an enclosure: a closed-form inverse is right there when it is
        a rounding size."""
        box = self._box(point)
        g = [[expression_range(e, box) for e in row] for row in self.g]
        gi = [[expression_range(e, box) for e in row] for row in self.inverse()]
        worst = 0.0
        for i in range(4):
            for k in range(4):
                s = Interval(0.0)
                for j in range(4):
                    s = s + g[i][j] * gi[j][k]
                s = s - (1.0 if i == k else 0.0)
                worst = max(worst, abs(s.lo), abs(s.hi))
        return worst

    def curvature_at(self, point):
        """Enclosures of R^r_smn, R_sn, R and K at a point (rule 7): {"riemann", "ricci", "scalar", "kretschmann"}."""
        n, x = 4, self.coordinates
        box = self._box(point)
        gamma = self.christoffel()
        G = [[[expression_range(gamma[r][a][b], box) for b in range(n)] for a in range(n)] for r in range(n)]
        dG = [[[[expression_range(self.d(gamma[r][a][b], x[m]), box) if gamma[r][a][b] != S.ZERO
                 else Interval(0.0) for m in range(n)] for b in range(n)] for a in range(n)] for r in range(n)]
        zero = Interval(0.0)
        R = [[[[zero] * n for _ in range(n)] for _ in range(n)] for _ in range(n)]
        for r in range(n):
            for s in range(n):
                for m in range(n):
                    for nn in range(m + 1, n):
                        v = dG[r][nn][s][m] - dG[r][m][s][nn]
                        for lam in range(n):
                            v = v + G[r][m][lam] * G[lam][nn][s] - G[r][nn][lam] * G[lam][m][s]
                        R[r][s][m][nn] = v
                        R[r][s][nn][m] = -v
        ricci = [[sum((R[r][s][r][nn] for r in range(n)), zero) for nn in range(n)] for s in range(n)]
        g = [[expression_range(e, box) for e in row] for row in self.g]
        gi = [[expression_range(e, box) for e in row] for row in self.inverse()]
        scalar = zero
        for s in range(n):
            for nn in range(n):
                scalar = scalar + gi[s][nn] * ricci[s][nn]
        # K = R^r_smn R_r^smn = R^r_smn g_rp g^sq g^mu g^nv R^p_quv
        low = [[[[sum((g[r][p] * R[p][s][m][nn] for p in range(n)), zero) for nn in range(n)] for m in range(n)]
                for s in range(n)] for r in range(n)]  # R_rsmn
        up = [[[[zero] * n for _ in range(n)] for _ in range(n)] for _ in range(n)]  # R^r^s^m^n
        for r in range(n):
            for s in range(n):
                for m in range(n):
                    for nn in range(n):
                        v = zero
                        for q in range(n):
                            if gi[s][q].lo == 0.0 == gi[s][q].hi:
                                continue
                            for u in range(n):
                                if gi[m][u].lo == 0.0 == gi[m][u].hi:
                                    continue
                                for w in range(n):
                                    if gi[nn][w].lo == 0.0 == gi[nn][w].hi:
                                        continue
                                    v = v + gi[s][q] * gi[m][u] * gi[nn][w] * R[r][q][u][w]
                        up[r][s][m][nn] = v
        kret = zero
        for r in range(n):
            for s in range(n):
                for m in range(n):
                    for nn in range(n):
                        kret = kret + low[r][s][m][nn] * up[r][s][m][nn]
        return {"riemann": R, "ricci": ricci, "scalar": scalar, "kretschmann": kret}
