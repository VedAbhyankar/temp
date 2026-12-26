"""Gravitational waves read from the evolving spacetime: Psi4 on coordinate spheres, its spin-weight -2 modes, the
strain and the radiated energy and momentum.

Psi4 (diagnostics.c) is the Weyl scalar on a quasi-Kinnersley frame; far away it is the second time derivative of the
strain, Psi4 = d^2/dt^2 (h_+ - i h_x) (Teukolsky's convention as used by Baker, Campanelli and Lousto 2002), with
an error of order M/R from the finite radius R (an estimate: the next term of the peeling expansion), carried with
each figure.

Modes: psi4_lm(t) = integral of Psi4 times the conjugate of -2Y_lm over the sphere, by Gauss-Legendre in cos(theta)
(exact for a band limit of 2 n_theta - 1) and the trapezoid rule in phi (exact for |m| < n_phi). The radiated power
is dE/dt = (R^2 / 16 pi) sum_lm |integral_0^t psi4_lm dt'|^2 (e.g. Ruiz, Alcubierre, Nunez & Takahashi 2008).
"""

import cmath
import ctypes
import math


def factorial(n):
    return math.factorial(n)


def swsh(s, l, m, theta, phi):
    """The spin-weighted spherical harmonic sY_lm (Goldberg et al. 1967), as Wigner's d-matrix:
    sY_lm = (-1)^s sqrt((2l+1)/(4 pi)) d^l_{m,-s}(theta) e^{i m phi}."""
    return (-1) ** s * math.sqrt((2 * l + 1) / (4 * math.pi)) * wigner_d(l, m, -s, theta) * cmath.exp(1j * m * phi)


def wigner_d(l, m, mp, beta):
    """Wigner's small d^l_{m,m'}(beta) by its finite sum."""
    c, s = math.cos(beta / 2), math.sin(beta / 2)
    pref = math.sqrt(factorial(l + m) * factorial(l - m) * factorial(l + mp) * factorial(l - mp))
    total = 0.0
    for k in range(max(0, m - mp), min(l + m, l - mp) + 1):
        num = (-1) ** (k - m + mp)
        den = factorial(l + m - k) * factorial(k) * factorial(l - k - mp) * factorial(k - m + mp)
        total += num / den * c ** (2 * l - 2 * k + m - mp) * s ** (2 * k - m + mp)
    return pref * total


def gauss_legendre(n):
    """Nodes and weights on [-1, 1] by Newton on P_n."""
    xs, ws = [], []
    for i in range(1, n + 1):
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = n * (x * p1 - p0) / (x * x - 1)
            dx = p1 / dp
            x -= dx
            if abs(dx) < 1e-15:
                break
        xs.append(x)
        ws.append(2 / ((1 - x * x) * dp * dp))
    return xs, ws


class Sphere:
    """Points on a coordinate sphere and the conjugate harmonics there. With n_phi = 1 (an axisymmetric run) only the
    m = 0 modes are kept: one azimuth cannot tell e^{i m phi} from 1, and the others vanish by the symmetry."""

    def __init__(self, radius, n_theta=24, n_phi=48, lmax=4):
        self.R, self.lmax = radius, lmax
        mu, w = gauss_legendre(n_theta)
        self.points, self.weights, self.angles = [], [], []
        for c, wt in zip(mu, w):
            th = math.acos(c)
            for k in range(n_phi):
                ph = 2 * math.pi * k / n_phi
                self.angles.append((th, ph))
                self.points.append((radius * math.sin(th) * math.cos(ph), radius * math.sin(th) * math.sin(ph),
                                    radius * c))
                self.weights.append(wt * 2 * math.pi / n_phi)
        self.ylm = {(l, m): [swsh(-2, l, m, th, ph).conjugate() for th, ph in self.angles]
                    for l in range(2, lmax + 1) for m in (range(-l, l + 1) if n_phi > 1 else [0])}
        n = len(self.points)
        self.xs = (ctypes.c_double * n)(*[p[0] for p in self.points])
        self.ys = (ctypes.c_double * n)(*[p[1] for p in self.points])
        self.zs = (ctypes.c_double * n)(*[p[2] for p in self.points])
        self.out = (ctypes.c_double * (2 * n))()

    def modes(self, psi4):
        return {lm: sum(w * p * y for w, p, y in zip(self.weights, psi4, ys)) for lm, ys in self.ylm.items()}


def _parities():
    """chi and gt (7), then E (6, a tensor) and B (6, a pseudotensor: one more sign per reflection), per axis."""
    pairs = ["xx", "xy", "xz", "yy", "yz", "zz"]
    out = [1, 1, 1]
    for pr in pairs:
        out += [(-1) ** pr.count(a) for a in "xyz"]
    for pr in pairs:
        out += [(-1) ** pr.count(a) for a in "xyz"]
    for pr in pairs:
        out += [-((-1) ** pr.count(a)) for a in "xyz"]
    return out


class Extractor:
    """Psi4 modes on spheres of the given radii, recorded each time it is called."""

    def __init__(self, st, radii, n_theta=24, n_phi=48, lmax=4):
        self.st = st
        self.spheres = [Sphere(r, n_theta, n_phi, lmax) for r in radii]
        self.EB = (ctypes.c_double * (12 * st.npt))()
        self.par = (ctypes.c_int * 57)(*_parities())
        self.record = {r: [] for r in radii}   # radius -> [(t, {lm: psi4_lm})]
        P = ctypes.POINTER(ctypes.c_double)
        st.lib.nr_psi4_points.argtypes = [P, P, ctypes.POINTER(ctypes.c_int), ctypes.c_long, P, P, P, P]

    def __call__(self, st=None):
        st = self.st
        st.lib.nr_weyl(st.U, self.EB)
        for sp in self.spheres:
            n = len(sp.points)
            st.lib.nr_psi4_points(st.U, self.EB, self.par, ctypes.c_long(n), sp.xs, sp.ys, sp.zs, sp.out)
            psi4 = [complex(sp.out[2 * q], sp.out[2 * q + 1]) for q in range(n)]
            self.record[sp.R].append((st.t, sp.modes(psi4)))

    def series(self, radius, l, m):
        return [(t, md[(l, m)]) for t, md in self.record[radius]]

    def energy(self, radius):
        """The radiated energy to each time, by the trapezoid rule in t (its error estimated by halving: the
        difference between the full and the every-other-sample sums, labelled an estimate)."""
        rec = self.record[radius]
        if len(rec) < 3:
            return 0.0, 0.0
        def total(step):
            pts = rec[::step]
            news = {lm: 0j for lm in pts[0][1]}
            E, prev = 0.0, None
            for i in range(1, len(pts)):
                dt = pts[i][0] - pts[i - 1][0]
                power = 0.0
                for lm in news:
                    news[lm] += 0.5 * dt * (pts[i][1][lm] + pts[i - 1][1][lm])
                    power += abs(news[lm]) ** 2
                power *= radius ** 2 / (16 * math.pi)
                if prev is not None:
                    E += 0.5 * dt * (power + prev)
                prev = power
            return E
        e1, e2 = total(1), total(2)
        return e1, abs(e1 - e2)
