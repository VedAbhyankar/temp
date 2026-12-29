"""A static star of perfect fluid in general relativity: the Tolman-Oppenheimer-Volkoff equations, solved.

For a static, spherical fluid the Einstein equations reduce (Tolman 1939; Oppenheimer & Volkoff 1939) to, in the
Schwarzschild radius r (the circumference over 2 pi), units G = c = 1,
    dm/dr   = 4 pi r^2 e,
    dp/dr   = -(e + p)(m + 4 pi r^3 p) / (r (r - 2m)),
    dPhi/dr = (m + 4 pi r^3 p) / (r (r - 2m)),          alpha = e^Phi,
with e = rho (1 + eps) the energy density. The evolution code's slice is conformally flat, gamma_ij = psi^4 delta_ij in
the isotropic radius rbar, so r = psi^2 rbar and d ln rbar / dr = 1 / (r sqrt(1 - 2m/r)). Outside the star
(Birkhoff) psi = 1 + M / (2 rbar) and alpha = (1 - M / (2 rbar)) / (1 + M / (2 rbar)); the interior's rbar and Phi
are scaled and shifted to meet these at the surface.

The equation of state: a polytrope p = K rho^Gamma with eps = p / ((Gamma - 1) rho) (the isentropic case of the
ideal gas the fluid code evolves). Integration: classical RK4 in r at step dr, from r = dr/2 with the central
series m = (4/3) pi e_c r^3, to the first r where p falls to zero; the surface is placed by linear interpolation of p.
The step error is estimated by halving dr (`tov_star(..., check=True)`), a labelled estimate.

Check: K = 100, Gamma = 2, rho_c = 1.28e-3 (Font et al. 2002, Phys. Rev. D 65, 084024, the star of their tests)
gives M = 1.400 and R = 9.586.
"""

TIER = (15, "d")  # the tier that introduced this module

import math


class Star:
    """Solved polytropic TOV neutron-star profile (p = K rho^gamma) tabulated in isotropic radius rbar.

    Stores gravitational mass M, areal radius R, isotropic surface radius rbar_R, and sorted profile rows
    (rbar, rho, p, psi, alpha) in geometric units G = c = 1."""

    def __init__(self, K, gamma, rho_c, rows, M, R, rbar_R):
        self.K, self.gamma, self.rho_c = K, gamma, rho_c
        self.rows, self.M, self.R, self.rbar_R = rows, M, R, rbar_R   # rows: (rbar, rho, p, psi, alpha), increasing

    def at(self, rbar):
        """(rho, p, psi, alpha) at isotropic radius rbar."""
        if rbar >= self.rbar_R:
            q = self.M / (2.0 * rbar)
            return 0.0, 0.0, 1.0 + q, (1.0 - q) / (1.0 + q)
        rows = self.rows
        if rbar <= rows[0][0]:
            return rows[0][1], rows[0][2], rows[0][3], rows[0][4]
        lo, hi = 0, len(rows) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if rows[mid][0] <= rbar:
                lo = mid
            else:
                hi = mid
        a, b = rows[lo], rows[hi]
        t = (rbar - a[0]) / (b[0] - a[0])
        return tuple(a[k] + t * (b[k] - a[k]) for k in range(1, 5))

    def baryon_mass(self, n=4000):
        """M_0 = int rho u^t sqrt(-g) d^3x = int 4 pi r^2 rho / sqrt(1 - 2m/r) dr, on the isotropic rows."""
        s = 0.0
        rows = self.rows
        for i in range(1, len(rows)):
            r0, r1 = rows[i - 1][0], rows[i][0]
            f0 = 4 * math.pi * r0 * r0 * rows[i - 1][1] * rows[i - 1][3] ** 6
            f1 = 4 * math.pi * r1 * r1 * rows[i][1] * rows[i][3] ** 6
            s += 0.5 * (f0 + f1) * (r1 - r0)
        return s


def _rates(r, y, K, gamma):
    m, p, phi, lnrb = y
    rho = (max(p, 0.0) / K) ** (1.0 / gamma)
    e = rho + max(p, 0.0) / (gamma - 1.0)
    f = m + 4 * math.pi * r ** 3 * p
    d = r * (r - 2 * m)
    return (4 * math.pi * r * r * e, -(e + p) * f / d, f / d, 1.0 / (r * math.sqrt(1.0 - 2 * m / r)))


def tov_star(K=100.0, gamma=2.0, rho_c=1.28e-3, dr=1e-3, check=False):
    """The star's profile (Star). check=True also solves at dr/2 and returns (star, |dM|, |dR|), the halving
    estimate of the step's error."""
    p_c = K * rho_c ** gamma
    e_c = rho_c + p_c / (gamma - 1.0)
    r = dr / 2
    y = [4 / 3 * math.pi * e_c * r ** 3, p_c, 0.0, math.log(r)]
    raw = [(r, rho_c, p_c, y[2], y[3], y[0])]
    while True:
        k1 = _rates(r, y, K, gamma)
        k2 = _rates(r + dr / 2, [y[i] + dr / 2 * k1[i] for i in range(4)], K, gamma)
        k3 = _rates(r + dr / 2, [y[i] + dr / 2 * k2[i] for i in range(4)], K, gamma)
        k4 = _rates(r + dr, [y[i] + dr * k3[i] for i in range(4)], K, gamma)
        yn = [y[i] + dr / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) for i in range(4)]
        if yn[1] <= 0.0:   # the surface between r and r + dr, by linear interpolation of p
            t = y[1] / (y[1] - yn[1])
            R = r + t * dr
            yR = [y[i] + t * (yn[i] - y[i]) for i in range(4)]
            break
        r += dr
        y = yn
        raw.append((r, (y[1] / K) ** (1.0 / gamma), y[1], y[2], y[3], y[0]))
    M = yR[0]
    rbar_R = 0.5 * (R - M + math.sqrt(R * R - 2 * M * R))
    shift_lnrb = math.log(rbar_R) - yR[3]
    shift_phi = 0.5 * math.log(1.0 - 2 * M / R) - yR[2]
    rows = []
    for (rr, rho, p, phi, lnrb, m) in raw:
        rb = math.exp(lnrb + shift_lnrb)
        rows.append((rb, rho, p, math.sqrt(rr / rb), math.exp(phi + shift_phi)))
    star = Star(K, gamma, rho_c, rows, M, R, rbar_R)
    if check:
        half = tov_star(K, gamma, rho_c, dr / 2)
        return star, abs(half.M - M), abs(half.R - R)
    return star
