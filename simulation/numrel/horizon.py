"""Apparent horizons: closed surfaces whose outgoing light rays neither spread nor converge, found on each slice.

A surface F = |x - c| - h(theta, phi) = 0 with outward unit normal s^i = gamma^ij d_j F / |dF| has expansion
    Theta = (gamma^ij - s^i s^j)(d_i d_j F - Gamma^k_ij d_k F) / |dF| + K_ij s^i s^j - K
(York 1989; Baumgarte & Shapiro's text, section 7.3), and an apparent horizon is the outermost surface with Theta = 0.
h is a sum of real spherical harmonics to l_max, and the coefficients follow Gundlach's fast flow (1998),
    a_lm <- a_lm - A / (1 + B l (l + 1)) (rho Theta)_lm,  rho = 2 h^2 |dF| (the flow's own weight),
until max |Theta| falls below the tolerance. Its area A gives the irreducible mass sqrt(A / 16 pi), and with the
horizon's spin J (when there is one) Christodoulou's mass M^2 = M_irr^2 + J^2 / (4 M_irr^2).

Errors: the surface's own truncation (the omitted l > l_max, estimated by the size of the last kept coefficients)
and the grid's interpolation (fourth order in the spacing); the finder reports max |Theta| and the l_max tail, both
labelled estimates.
"""

import ctypes
import math

from simulation.numrel.waves import gauss_legendre


def real_ylm(l, m, theta, phi):
    """Real spherical harmonics, orthonormal on the sphere."""
    am = abs(m)
    x = math.cos(theta)
    # associated Legendre P_l^|m|(x) by recursion (Condon-Shortley phase omitted: real harmonics)
    pmm = 1.0
    if am > 0:
        s = math.sqrt(max(0.0, 1 - x * x))
        fact = 1.0
        for _ in range(am):
            pmm *= fact * s
            fact += 2.0
    if l == am:
        p = pmm
    else:
        pm1 = x * (2 * am + 1) * pmm
        if l == am + 1:
            p = pm1
        else:
            for ll in range(am + 2, l + 1):
                pll = ((2 * ll - 1) * x * pm1 - (ll + am - 1) * pmm) / (ll - am)
                pmm, pm1 = pm1, pll
            p = pm1
    norm = math.sqrt((2 * l + 1) / (4 * math.pi) * math.factorial(l - am) / math.factorial(l + am))
    if m == 0:
        return norm * p
    if m > 0:
        return math.sqrt(2) * norm * p * math.cos(m * phi)
    return math.sqrt(2) * norm * p * math.sin(am * phi)


class Horizon:
    def __init__(self, center, radius, mass_irr, area, theta_max, coeffs, tail):
        self.center, self.radius, self.mass_irr, self.area = center, radius, mass_irr, area
        self.theta_max, self.coeffs, self.tail = theta_max, coeffs, tail


class HorizonFinder:
    def __init__(self, st, lmax=6, axisymmetric=None, n_theta=None, n_phi=None):
        self.st = st
        self.axi = st.axisymmetric if axisymmetric is None else axisymmetric
        self.lmax = lmax
        self.modes = [(l, m) for l in range(lmax + 1) for m in (range(-l, l + 1) if not self.axi else [0])]
        nt = n_theta or (lmax + 4)
        mu, w = gauss_legendre(nt)
        nphi = 1 if self.axi else (n_phi or 2 * lmax + 4)
        self.angles, self.weights = [], []
        for c, wt in zip(mu, w):
            for k in range(nphi):
                self.angles.append((math.acos(c), 2 * math.pi * k / nphi))
                self.weights.append(wt * 2 * math.pi / nphi)
        self.Y = {lm: [real_ylm(lm[0], lm[1], th, ph) for th, ph in self.angles] for lm in self.modes}
        P = ctypes.POINTER(ctypes.c_double)
        st.lib.nr_horizon_data.argtypes = [P, ctypes.POINTER(ctypes.c_int), ctypes.c_long, P, P, P, P]
        self.par = st._keep[3]

    def _h(self, a, th, ph):
        return sum(c * real_ylm(l, m, th, ph) for (l, m), c in a.items() if c != 0.0)

    def _F(self, a, c, x):
        d = [x[i] - c[i] for i in range(3)]
        r = math.sqrt(sum(v * v for v in d))
        th = math.acos(max(-1.0, min(1.0, d[2] / r)))
        ph = math.atan2(d[1], d[0])
        return r - self._h(a, th, ph)

    def _surface(self, a, c):
        pts = []
        for th, ph in self.angles:
            r = self._h(a, th, ph)
            pts.append((c[0] + r * math.sin(th) * math.cos(ph), c[1] + r * math.sin(th) * math.sin(ph), c[2] + r * math.cos(th)))
        return pts

    def _data(self, pts):
        n = len(pts)
        xs = (ctypes.c_double * n)(*[p[0] for p in pts])
        ys = (ctypes.c_double * n)(*[p[1] for p in pts])
        zs = (ctypes.c_double * n)(*[p[2] for p in pts])
        out = (ctypes.c_double * (37 * n))()
        self.st.lib.nr_horizon_data(self.st.U, self.par, ctypes.c_long(n), xs, ys, zs, out)
        return [out[37 * q:37 * q + 37] for q in range(n)]

    def expansion(self, a, c):
        pts = self._surface(a, c)
        data = self._data(pts)
        out, rho = [], []
        P = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
        for x, d in zip(pts, data):
            g = [[0] * 3 for _ in range(3)]
            gu = [[0] * 3 for _ in range(3)]
            K = [[0] * 3 for _ in range(3)]
            G = [[[0] * 3 for _ in range(3)] for _ in range(3)]
            for k, (i, j) in enumerate(P):
                g[i][j] = g[j][i] = d[k]
                gu[i][j] = gu[j][i] = d[6 + k]
                K[i][j] = K[j][i] = d[30 + k]
                for kk in range(3):
                    G[kk][i][j] = G[kk][j][i] = d[12 + 6 * kk + k]
            trK = d[36]
            dl = 1e-4 * max(1e-3, self._h(a, 0.0, 0.0))
            f0 = self._F(a, c, x)
            dF, ddF = [0.0] * 3, [[0.0] * 3 for _ in range(3)]
            e = [[1 if i == j else 0 for j in range(3)] for i in range(3)]
            fp = [self._F(a, c, [x[k] + dl * e[i][k] for k in range(3)]) for i in range(3)]
            fm = [self._F(a, c, [x[k] - dl * e[i][k] for k in range(3)]) for i in range(3)]
            for i in range(3):
                dF[i] = (fp[i] - fm[i]) / (2 * dl)
                ddF[i][i] = (fp[i] - 2 * f0 + fm[i]) / (dl * dl)
                for j in range(i + 1, 3):
                    f = lambda si, sj: self._F(a, c, [x[k] + si * dl * e[i][k] + sj * dl * e[j][k] for k in range(3)])
                    ddF[i][j] = ddF[j][i] = (f(1, 1) - f(1, -1) - f(-1, 1) + f(-1, -1)) / (4 * dl * dl)
            norm = math.sqrt(sum(gu[i][j] * dF[i] * dF[j] for i in range(3) for j in range(3)))
            su = [sum(gu[i][j] * dF[j] for j in range(3)) / norm for i in range(3)]
            th = 0.0
            for i in range(3):
                for j in range(3):
                    cov = ddF[i][j] - sum(G[k][i][j] * dF[k] for k in range(3))
                    th += (gu[i][j] - su[i] * su[j]) * cov / norm + K[i][j] * su[i] * su[j]
            th -= trK
            out.append(th)
            r = math.sqrt(sum((x[i] - c[i]) ** 2 for i in range(3)))
            rho.append(2 * r * r * norm)
        return out, rho, pts, data

    def find(self, center, r0, tol=1e-4, iters=400, A=None, B=0.5):
        a = {lm: 0.0 for lm in self.modes}
        a[(0, 0)] = r0 * math.sqrt(4 * math.pi)
        A = A if A is not None else 1.0 / (self.lmax * (self.lmax + 1)) + 0.5
        mx = float("inf")
        for it in range(iters):
            th, rho, pts, data = self.expansion(a, center)
            mx = max(abs(t) for t in th)
            if mx < tol:
                break
            for (l, m) in self.modes:
                proj = sum(w * r * t * y for w, r, t, y in zip(self.weights, rho, th, self.Y[(l, m)]))
                a[(l, m)] -= A / (1 + B * l * (l + 1)) * proj
            if a[(0, 0)] <= 0 or a[(0, 0)] / math.sqrt(4 * math.pi) > 50:
                return None
        else:
            return None
        area = self.area(a, center)
        tail = max(abs(c) for (l, m), c in a.items() if l == self.lmax) if self.lmax > 0 else 0.0
        return Horizon(center, a[(0, 0)] / math.sqrt(4 * math.pi), math.sqrt(area / (16 * math.pi)), area, mx, a, tail)

    def area(self, a, c):
        """The integral of sqrt(det q) over the surface, q_ab = gamma_ij dX^i/da dX^j/db, Gauss-Legendre in theta."""
        total = 0.0
        d = 1e-5
        for (th, ph), w in zip(self.angles, self.weights):
            X = lambda t, p: (c[0] + self._h(a, t, p) * math.sin(t) * math.cos(p),
                              c[1] + self._h(a, t, p) * math.sin(t) * math.sin(p), c[2] + self._h(a, t, p) * math.cos(t))
            x0 = X(th, ph)
            Xt = [(u - v) / (2 * d) for u, v in zip(X(th + d, ph), X(th - d, ph))]
            Xp = [(u - v) / (2 * d) for u, v in zip(X(th, ph + d), X(th, ph - d))]
            g = self._data([x0])[0]
            P = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
            G = [[0] * 3 for _ in range(3)]
            for k, (i, j) in enumerate(P):
                G[i][j] = G[j][i] = g[k]
            q = lambda u, v: sum(G[i][j] * u[i] * v[j] for i in range(3) for j in range(3))
            det = q(Xt, Xt) * q(Xp, Xp) - q(Xt, Xp) ** 2
            # weights are in d(cos theta) d phi; the surface element in theta needs 1/sin(theta)
            total += w * math.sqrt(max(det, 0.0)) / math.sin(th)
        return total
