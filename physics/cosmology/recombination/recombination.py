"""Tier 18c: recombination of the universe's hydrogen, in Saha's ionisation equilibrium (Saha 1920, Phil. Mag. 40, 472).

For hydrogen at the photon temperature T = T0 (1 + z), with free-electron fraction x_e and hydrogen nuclei density n_H,
Saha's equation (S) of Tier 14d gives

    x_e^2 / (1 - x_e) = S(T) / n_H(z),                                                   (R)

with n_H(z) = X Omega_b h^2 rho_c (1 + z)^3 / m_p, the baryon density today from Omega_b h^2 and the critical density
rho_c = 3 H_0^2 / (8 pi G) for H_0 = 100 h km/s/Mpc (exact in h), and X the hydrogen mass fraction. The roots of (R) in
(0, 1) are the quadratic's: x_e = 2 / (1 + sqrt(1 + 4 / a)) with a = S(T) / n_H, the form stable as a grows.

Every number the redshift of half-ionisation takes carries a range. The inputs are the three figures the slice needs,
each held at its 3 sigma box (docs/guides/data.md, A0.40): Omega_b h^2 = 0.0224 +- 0.0001 (Planck 2018, abstract, the record
`cosmology`), T0 = 2.72548 +- 0.00057 K (FIRAS, the record `FIRAS`) and Y_p = 0.2449 +- 0.0040 (Aver, Olive and Skillman
2015, as cited in docs/project/plans/archive/phase_a_rest.md slice 8: a labelled estimate, held outside the records). The bisection finds the root of
x_e(z) = 1/2 by halving a bracket with a sign change in binary64, so each bracket is a proven enclosure of its root up to
the rounding of the evaluation; the range over the box is the union of the brackets at its eight corners (A18.5).

The model (A18.4): hydrogen in ionisation equilibrium at T = T0 (1 + z), with no Lyman-alpha re-excitation and no two-photon
decay. Peebles's three-level atom, which adds both, is the next slice; the gap between this model and the measured
recombination is the breakdown of A18.4, and it is shown as a breakdown of the model.
"""

TIER = (18, "c")  # the tier that introduced this module

import math

from physics.gravitation.units import G
from physics.quantum.statistics.saha import PROTON_MASS, saha_factor
from physics.cosmology.expansion.units import MEGAPARSEC_M

OMEGA_B_H2 = (0.0224, 0.0001)  # Planck 2018 abstract: the baryon density, a combined analysis (record `cosmology`)
T0_FIRAS = (2.72548, 0.00057)  # K: COBE FIRAS, Fixsen (2009) (record `FIRAS`)
Y_P = (0.2449, 0.0040)  # the primordial helium mass fraction, labelled estimate (A18.3; Aver, Olive, Skillman 2015)
BOX_SIGMAS = 3.0  # the box each range spans: 3 standard uncertainties either side (docs/guides/data.md)
Z_BRACKET = (600.0, 3000.0)  # the redshifts searched: far below the recombination and far above the present
BISECTION_STEPS = 200  # the bracket halves 200 times: below the spacing of binary64 near any redshift in the bracket


def _check_positive(name, value):
    if not value > 0.0:
        raise ValueError(f"{name} must be positive, not {value}")


def critical_density_per_h2():
    """rho_c / h^2 in kg/m^3: 3 H_0^2 / (8 pi G) with H_0 = 100 h km/s/Mpc, the megaparsec exact (Tier 18a)."""
    hubble_per_h = 100.0e3 / MEGAPARSEC_M  # s^-1 per unit h
    return 3.0 * hubble_per_h * hubble_per_h / (8.0 * math.pi * G.value)


def hydrogen_density(z, omega_b_h2, x_hydrogen):
    """n_H(z) in m^-3: the hydrogen nuclei, the baryon density today scaled by (1 + z)^3 (A18.3 refuses X outside (0, 1])."""
    _check_positive("1 + z", 1.0 + z)
    _check_positive("Omega_b h^2", omega_b_h2)
    if not 0.0 < x_hydrogen <= 1.0:  # A18.3: the hydrogen mass fraction lies in (0, 1]
        raise ValueError(f"A18.3: the hydrogen mass fraction must lie in (0, 1], not {x_hydrogen}")
    return x_hydrogen * omega_b_h2 * critical_density_per_h2() * (1.0 + z) ** 3 / PROTON_MASS


def free_electron_fraction(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0], x_hydrogen=1.0 - Y_P[0]):
    """x_e(z) of (R): the free-electron fraction in Saha's equilibrium at T = t0 (1 + z), in (0, 1)."""
    _check_positive("T0", t0)
    temperature = t0 * (1.0 + z)
    a = saha_factor(temperature) / hydrogen_density(z, omega_b_h2, x_hydrogen)
    if a == 0.0:  # the limit a -> 0 of (R) is x -> 0; S underflows to zero at low temperature
        return 0.0
    return 2.0 / (1.0 + math.sqrt(1.0 + 4.0 / a))


def redshift_half_ionised(omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0], x_hydrogen=1.0 - Y_P[0]):
    """The bracket (lo, hi) in z where x_e = 1/2, by bisection (A18.4). x_e rises with z, so f = x_e - 1/2 is
    negative at the low end of Z_BRACKET (cold, recombined) and positive at the high end (hot, ionised). A18.4 refuses a bracket with no sign change
    (the equilibrium has no half-ionisation there), so the root is enclosed."""

    def f(z):
        return free_electron_fraction(z, omega_b_h2, t0, x_hydrogen) - 0.5

    lo, hi = Z_BRACKET
    if not (f(lo) < 0.0 < f(hi)):
        raise ValueError(f"A18.4: no half-ionisation redshift in {Z_BRACKET}: the bracket has no sign change")
    for _ in range(BISECTION_STEPS):
        mid = 0.5 * (lo + hi)
        if f(mid) < 0.0:
            lo = mid
        else:
            hi = mid
    return lo, hi


def half_ionised_range():
    """The enclosure of the redshift of half-ionisation over the 3 sigma box of the three inputs (A18.5: the corner
    monotonicity).

    x_e(z) rises as Omega_b h^2 falls, as T0 rises and as Y_p rises (each raises a = S(T)/n_H at fixed z), and a curve
    lying higher crosses x_e = 1/2 at a higher redshift. So the redshift of x_e = 1/2 is least at (high Omega_b h^2,
    low T0, low Y_p) and greatest at (low Omega_b h^2, high T0, high Y_p). The range is the union of the brackets at
    all eight corners, which holds those two extremes."""
    lows, highs = [], []
    for omega_sign in (-1.0, 1.0):
        for t0_sign in (-1.0, 1.0):
            for y_sign in (-1.0, 1.0):
                omega = OMEGA_B_H2[0] + omega_sign * BOX_SIGMAS * OMEGA_B_H2[1]
                t0 = T0_FIRAS[0] + t0_sign * BOX_SIGMAS * T0_FIRAS[1]
                y_p = Y_P[0] + y_sign * BOX_SIGMAS * Y_P[1]
                lo, hi = redshift_half_ionised(omega, t0, 1.0 - y_p)
                lows.append(lo)
                highs.append(hi)
    return corner_union(lows, highs, redshift_half_ionised())


def corner_union(lows, highs, centre):
    """(min lows, max highs): the union of the corners' brackets, which must hold the centre's bracket (A18.5)."""
    low, high = min(lows), max(highs)
    if not (low <= centre[0] and centre[1] <= high):  # A18.5: the corners hold the extremes, so they hold the centre
        raise ValueError(f"A18.5: the centre's bracket {centre} lies outside the corners' union [{low}, {high}]")
    return low, high
