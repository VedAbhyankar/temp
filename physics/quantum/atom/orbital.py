"""Tier 14b.5: the full orbital psi_nlm(r, theta, phi) = R_nl(r) Y_lm(theta, phi), normalised, from 14b.2's radial functions.

The radial function is u = r R with u'' = [l(l+1)/r^2 - 2/r - 2 eps] u (atomic units, A14b.5). Its level eps is
radial_l.eigenvalue(n, l). The eigenfunction is the outward solution from the origin, matched at r_match = 2 n^2 bohr
(beyond every classical turning point of the level) to the inward solution from the wall, which decays into the
classically forbidden region and so is stable when stepped inward:

    inward:  u_{j-1} (1 - a f_{j-1}) = 2 u_j (1 + 5 a f_j) - u_{j+1} (1 - a f_{j+1}),   a = h^2 / 12,

started with u_last = 0 and u_{last-1} = 1e-20 (the scale is set by the matching). The matched function is normalised by
the integral of u^2 dr, a sum on the Numerov grid (Simpson's rule, A14b.10). Its sign is that of the outward start,
positive near the origin, the convention of R_21 > 0 (Bethe and Salpeter 1957, section 2).

Between grid points R(r) is the linear interpolant of u(r) / r; below the first grid point R(r) = R(h) (r / h)^l, the
leading power of the series (A14b.10). The wave function psi = R Y_lm is the product of this radial function and
angular.spherical_harmonic (A14b.8), so |psi|^2 integrates to 1 over space, by the radial normalisation and the
harmonic normalisation of angular.py.

Derivation: docs/notes/tier_notes/tier14b.md, "Orbitals in three dimensions".
"""

TIER = (14, "b")  # the tier that introduced this module

import math

from physics.quantum.atom import radial_l
from physics.quantum.atom.angular import harmonic_value
from physics.quantum.atom.radial_l import H, R_MAX, WALL_PER_N

MATCH_PER_N2 = 2.0  # bohr per n^2: the matching point, beyond every classical turning point of the level (A14b.5)


def inward(l, eps, h, r_max):
    """u_j at r_j = j h, inward from r_max along the decaying solution, unnormalised (see the module's note)."""
    last = int(round(r_max / h))
    a = h * h / 12.0
    u = [0.0] * (last + 1)
    u[last - 1] = 1e-20  # the decaying tail's start; the matching sets the scale
    ll = l * (l + 1)

    def f(j):
        r = j * h
        return ll / (r * r) - 2.0 / r - 2.0 * eps

    for j in range(last - 1, 1, -1):  # u_{j-1} for j >= 2: u_0 = 0 is the origin, where f is singular
        f_j = f(j)
        later = u[j + 1] * (1.0 - a * f(j + 1)) if j + 1 < last else 0.0
        u[j - 1] = (2.0 * u[j] * (1.0 + 5.0 * a * f_j) - later) / (1.0 - a * f(j - 1))
    return u


def _simpson(values, h):
    """Simpson's rule on the grid values[0..N] with spacing h; N must be even (A14b.10)."""
    n = len(values) - 1
    total = values[0] + values[n]
    total += 4.0 * sum(values[1:n:2]) + 2.0 * sum(values[2:n - 1:2])
    return total * h / 3.0


def _trapezoid(values, h):
    """The trapezoid rule on the same grid, for the estimate of the Simpson sum's error (A14b.10)."""
    return h * (0.5 * (values[0] + values[-1]) + sum(values[1:-1]))


class Orbital:
    """The normalised radial function of level (n, l): its grid u_j = u(j h) with the integral of u^2 over r equal to 1.

    Attributes: n, l, eps (hartree, the level's energy from radial_l), h, r_max (bohr), u (the grid values), and the
    labelled estimates: norm_gap, the difference between the Simpson and the trapezoid sums of u^2 before
    normalisation, which estimates the error of the grid's integral (A14b.10); level_error, the level's own declared
    error (radial_l.Level.estimate, A14b.5).
    """

    def __init__(self, n, l, eps, h, r_max, u, norm_gap, level_error):
        self.n, self.l, self.eps, self.h, self.r_max = n, l, eps, h, r_max
        self.u = u
        self.norm_gap = norm_gap
        self.level_error = level_error

    def __repr__(self):
        return f"Orbital(n={self.n}, l={self.l}, eps={self.eps:.9f} hartree)"

    def u_at(self, r):
        """u(r) by linear interpolation between grid points, zero beyond the wall (A14b.10)."""
        if r < 0.0:
            raise ValueError(f"a radius is not negative, not {r!r} (A14b.10)")
        if r >= self.r_max:
            return 0.0
        x = r / self.h
        j = int(x)
        frac = x - j
        return self.u[j] * (1.0 - frac) + self.u[j + 1] * frac

    def radial(self, r):
        """R(r) = u(r) / r, with R(r) = R(h) (r / h)^l below the first grid point (A14b.10)."""
        if r < 0.0:
            raise ValueError(f"a radius is not negative, not {r!r} (A14b.10)")
        if r < self.h:
            # below the first point: for l > 0 the leading power R = c r^l (A14b.10); for l = 0, R = c + c2 r, with c
            # extrapolated linearly from R(h) and R(2h), so R(0) = 2 R(h) - R(2h), which is second order in h
            if self.l > 0:
                return (self.u[1] / self.h) * (r / self.h) ** self.l
            r0 = 2.0 * (self.u[1] / self.h) - self.u[2] / (2.0 * self.h)
            return r0 + (self.u[1] / self.h - r0) * (r / self.h)
        return self.u_at(r) / r

    def mean_radius(self):
        """<r> = integral of u^2 r dr, in bohr, a Simpson sum on the grid (A14b.10); the exact value for level (n, l) is
        (a0 / 2) (3 n^2 - l (l+1)), so 5 a0 for 2p (Bethe and Salpeter 1957, section 2)."""
        return _simpson([j * self.h * uj * uj for j, uj in enumerate(self.u)], self.h)


def eigenfunction(n, l, h=H, r_max=None):
    """The normalised orbital of level (n, l), from radial_l's level and the matched solutions (A14b.5, A14b.10)."""
    if r_max is None:
        r_max = WALL_PER_N * n  # bohr, as radial_l's box (A14b.5)
    level = radial_l.eigenvalue(n, l, h, r_max)
    eps = level.value
    outer = radial_l.outward(l, eps, h, r_max)
    inner = inward(l, eps, h, r_max)
    match = int(round(MATCH_PER_N2 * n * n / h))
    scale = outer[match] / inner[match]
    psi = [outer[j] if j <= match else scale * inner[j] for j in range(len(outer))]
    squared = [x * x for x in psi]
    simpson = _simpson(squared, h)
    gap = abs(simpson - _trapezoid(squared, h))
    norm = math.sqrt(simpson)
    u = [x / norm for x in psi]
    return Orbital(n, l, eps, h, r_max, u, gap / simpson, level.estimate)


def wave_function(orbital, m, r, theta, phi):
    """psi_nlm(r, theta, phi) = R_nl(r) Y_lm(theta, phi) as a Python complex number (A14b.5, A14b.8)."""
    return orbital.radial(r) * harmonic_value(orbital.l, m, theta, phi)


def product_quadrature(o, m, n_theta=4, n_phi=8):
    """The norm and <r> of psi_nlm (m given) by the product rule of A14b.9 on the sphere and Simpson's rule on the grid
    (A14b.10, A14b.11): norm = int |psi|^2 dV and mean_r = int |psi|^2 r dV, with |psi|^2 dV = u^2 dr |Y|^2 dOmega.

    The angular sum is over sphere_quadrature(n_theta, n_phi) (weights summing to 4 pi), the radial sums are Simpson's
    rule on u. Returns (norm, mean_r), both as floats. The radial Simpson sums are the grid's own (A14b.10), so their
    error is the Richardson estimate of simpson_error below; the angular rule is exact in exact arithmetic
    for l <= 3 (A14b.9).
    """
    from physics.quantum.atom.angular import sphere_quadrature

    points = sphere_quadrature(n_theta, n_phi)
    angular_norm = sum(w * abs(harmonic_value(o.l, m, theta, phi)) ** 2 for theta, phi, w in points)
    radial_norm = _simpson([x * x for x in o.u], o.h)
    radial_first = _simpson([x * x * j * o.h for j, x in enumerate(o.u)], o.h)
    return angular_norm * radial_norm, angular_norm * radial_first


def simpson_error(value_h, value_half):
    """The Richardson estimate of the error of the coarse value, at step h, from its value at h and at h/2 (A14b.11).

    Simpson's remainder is proportional to h^4 for a smooth integrand (-(b-a) h^4 f''''/180). With I the exact value,
    V_h - I = 16 e and V_{h/2} - I = e, so e = (V_h - V_{h/2}) / 15, and the coarse value's error is 16 e = (16/15)
    |V_h - V_{h/2}|. This is an estimate, labelled as one: it holds in the asymptotic range of the step, which the tests
    check against the exact 5 a0 and 3/2 a0 (the 2p and 1s checks of the notes).
    """
    return 16.0 * abs(value_h - value_half) / 15.0
