"""The two Tier 14a runs with their closed forms: a free Gaussian packet spreading, and an
electron in a box, each run at two resolutions and read with Richardson's declared error.

Each function returns plain numbers: the run's readings, the closed form beside them, the
declared error, and whether the two agree. The runs are the engine's (grid, schrodinger,
observables); nothing here computes a wave's evolution itself.

Derivation: docs/tier_notes/tier14a.md, "The two presets".
"""

import cmath
import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, Quantity, decimal
from engine.tier11d_optics.functions import degrees as angle_degrees
from engine.tier14a_waves_of_matter.constants import ELECTRON_MASS, HBAR
from engine.tier14a_waves_of_matter.diffraction import ELECTRON_VOLT, beam_orders, wavelength
from engine.tier14a_waves_of_matter.errors import richardson
from engine.tier5_gravitation.units import SIGMAS
from simulation.data import Source, compare, measured
from engine.tier14a_waves_of_matter.grid import Grid
from engine.tier14a_waves_of_matter.observables import norm_squared, overlap, spread
from engine.tier14a_waves_of_matter.schrodinger import evolve

NANOMETRE = 1e-9  # m
MASS = ELECTRON_MASS.value  # kg, CODATA 2018
HBAR_VALUE = HBAR.value  # J s, exact (A14a.4)


def packet_width_closed(sigma0, t):
    """sigma(t) = sigma0 sqrt(1 + (hbar t / (2 m sigma0^2))^2), m: a free Gaussian's width."""
    return sigma0 * math.sqrt(1.0 + (HBAR_VALUE * t / (2.0 * MASS * sigma0 * sigma0)) ** 2)


def _gaussian(grid, sigma0):
    """psi(x, 0) = (2 pi sigma0^2)^(-1/4) exp(-x^2 / 4 sigma0^2): a packet at rest at x = 0."""
    norm = (2.0 * math.pi * sigma0 * sigma0) ** -0.25
    return [norm * math.exp(-(x * x) / (4.0 * sigma0 * sigma0)) + 0j for x in grid.points()]


def _spreading_run(dx, dt, steps, sigma0, checkpoints):
    """The packet's width at each checkpoint step, with the norm's drift at the end."""
    grid = Grid(-15.0 * NANOMETRE, dx, round(30.0 * NANOMETRE / dx) + 1)
    potential = [0.0] * grid.n
    widths = {}
    final = None
    for k, psi in evolve(grid, _gaussian(grid, sigma0), potential, MASS, dt, steps):
        if k in checkpoints:
            widths[k] = spread(grid, psi)
        final = psi
    return widths, abs(norm_squared(grid, final) - 1.0)


def free_packet(sigma0=NANOMETRE, quarters=4):
    """A free Gaussian electron packet, sigma0 = 1 nm, spreading for two spreading times.

    The coarse run has dx = 0.1 nm and dt = t_s / 500; the fine run has both halved. The
    spreading time t_s = 2 m sigma0^2 / hbar. Returns a list of checkpoints, each with
    the closed form, the extrapolated reading, and whether the two agree.
    """
    spreading_time = 2.0 * MASS * sigma0 * sigma0 / HBAR_VALUE
    coarse_steps, fine_steps = 1000, 2000
    coarse_checks = {i * coarse_steps // quarters for i in range(quarters + 1)}
    fine_checks = {i * fine_steps // quarters for i in range(quarters + 1)}
    coarse, coarse_drift = _spreading_run(
        0.1 * NANOMETRE, spreading_time / 500.0, coarse_steps, sigma0, coarse_checks
    )
    fine, fine_drift = _spreading_run(
        0.05 * NANOMETRE, spreading_time / 1000.0, fine_steps, sigma0, fine_checks
    )
    rows = []
    for i in range(quarters + 1):
        t = i * spreading_time * 2.0 / quarters
        k_coarse = i * coarse_steps // quarters
        k_fine = i * fine_steps // quarters
        extrapolated, declared = richardson(coarse[k_coarse], fine[k_fine])
        closed = packet_width_closed(sigma0, t)
        rows.append(
            {
                "t_over_spreading": 2.0 * i / quarters,
                "t": t,
                "coarse": coarse[k_coarse],
                "fine": fine[k_fine],
                "extrapolated": extrapolated,
                "declared_error": declared,
                "closed": closed,
                "agrees": abs(extrapolated - closed) <= declared,
            }
        )
    return {
        "sigma0": sigma0,
        "spreading_time": spreading_time,
        "norm_drift_fine": fine_drift,
        "norm_drift_coarse": coarse_drift,
        "rows": rows,
    }


def box_levels(length=NANOMETRE, levels=(1, 2, 3)):
    """The levels of an electron in a box of width L: the run's energy from its phase
    rotation, against E_n = n^2 pi^2 hbar^2 / (2 m L^2), at a coarse and a fine grid."""
    rows = []
    for n in levels:
        energy_closed = n * n * math.pi**2 * HBAR_VALUE**2 / (2.0 * MASS * length * length)
        coarse = _box_energy(n, length, 99, 250)  # 99 points, dt = T_1 / 500
        fine = _box_energy(n, length, 199, 500)  # 199 points, dt = T_1 / 1000
        extrapolated, declared = richardson(coarse["energy"], fine["energy"])
        rows.append(
            {
                "n": n,
                "coarse": coarse["energy"],
                "fine": fine["energy"],
                "extrapolated": extrapolated,
                "declared_error": declared,
                "closed": energy_closed,
                "relative_error": extrapolated / energy_closed - 1.0,
                "agrees": abs(extrapolated - energy_closed) <= declared,
            }
        )
    return rows


def _box_energy(n, length, points, steps):
    """The energy of the grid's n-th stationary state from the overlap's phase after `steps`
    steps of half the first level's period: E = -hbar Phi / t, Phi the unwrapped phase."""
    dx = length / (points + 1)
    grid = Grid(dx, dx, points)  # walls at 0 and L, one spacing beyond the end points (A14a.3)
    potential = [0.0] * points
    shape = [math.sin(n * math.pi * (j + 1) / (points + 1)) + 0j for j in range(points)]
    norm = math.sqrt(norm_squared(grid, shape))
    initial = [a / norm for a in shape]  # the grid's own stationary state, normalized
    level_one = math.pi**2 * HBAR_VALUE**2 / (2.0 * MASS * length * length)
    period = 2.0 * math.pi * HBAR_VALUE / level_one  # the period of the first level
    dt = period / (2.0 * steps)  # half a period in `steps` steps
    phase = 0.0
    previous = overlap(grid, initial, initial)
    for k, psi in evolve(grid, initial, potential, MASS, dt, steps):
        if k == 0:
            continue
        current = overlap(grid, initial, psi)
        phase += cmath.phase(current / previous)  # the step's rotation, small by construction
        previous = current
    elapsed = steps * dt
    return {"energy": -HBAR_VALUE * phase / elapsed, "elapsed": elapsed}


DAVISSON_GERMER_SOURCE = Source(
    "C. Davisson and L. H. Germer, Phys. Rev. 30, 705 (1927), Table I (p. 722), pp. 718, 724, 730",
    "the {111}-azimuth beam at 54 V and colatitude 50 degrees, the {100}-azimuth beam at 65 V and "
    "44 degrees (Table I); the grating constant d = 3^(1/2) s / 2 = 2.15 Angstrom from s = 2.48 "
    "Angstrom (p. 724); the angles corrected by 2 cos(phi - 1 deg) for the target's tilt (p. 718); "
    "the beams' systematic offsets from the grating lines, 'corrections in angle ranging from zero "
    "to about four degrees' (p. 730); read from the scanned paper",
)

# The paper's own bound on a beam's angle: the electron beams fall off the plane grating lines
# systematically, and the angle corrections that would put them on are "from zero to about four
# degrees" (p. 730). The paper prints no other uncertainty for an angle; the apparent width of the
# 54 V spur is 25 degrees (p. 718), its least possible width 8.5 degrees. The bound is a maximum,
# so sigma = 4 / sqrt 3 degrees (A0.40).
ANGLE_BOUND_DEGREES = "4"


def _first_order_degrees(spacing, energy):
    """Tier 11d's first order of a row of spacing d at de Broglie's wavelength, degrees."""
    first = [theta for m, theta in beam_orders(spacing, energy) if m == 1][0]
    return angle_degrees(first)


def davisson_germer_1927():
    """Davisson and Germer's beams on nickel, the run's first orders against the measured
    colatitudes in standard uncertainties.

    Each measured angle carries the paper's bound of about 4 degrees on its offset from the
    grating line (p. 730), a maximum, so sigma = 4 / sqrt 3 degrees (A0.40). The grating constant
    2.15 Angstrom is printed to two places and enters the prediction with that half-unit as a
    maximum. The paper prints no wavelength from the grating; d sin(theta) = 1.647 Angstrom is
    derived here from the measured angle, its sigma carried from the angle's, so it is the same
    measurement as the angle and not a second test. The voltage's own error is not printed, and
    the inner potential the paper discusses (Eckart's index of refraction, pp. 731 to 732) bends
    the beam inside the crystal but keeps its component along the surface, so the surface
    grating's angle outside is unchanged by it.
    """
    sigma_spacing = 0.005e-10 / math.sqrt(3.0)  # the printed 2.15 Angstrom, a maximum (A0.40)
    spacing = decimal("2.15e-10", METRE).widened_by(Quantity(SIGMAS * sigma_spacing, METRE))
    energy = 54.0 * ELECTRON_VOLT
    angle_54 = measured(
        "the 54 V beam, colatitude in degrees", "50", ANGLE_BOUND_DEGREES, DIMENSIONLESS,
        DAVISSON_GERMER_SOURCE, kind="maximum", note="the paper's 0 to 4 degree offsets (p. 730)",
    )  # fmt: skip
    angle_65 = measured(
        "the 65 V beam, colatitude in degrees", "44", ANGLE_BOUND_DEGREES, DIMENSIONLESS,
        DAVISSON_GERMER_SOURCE, kind="maximum", note="the paper's 0 to 4 degree offsets (p. 730)",
    )  # fmt: skip
    theta = math.radians(50.0)
    sigma_theta = math.radians(4.0) / math.sqrt(3.0)  # rad, the angle's sigma above
    derived = 2.15e-10 * math.sin(theta)  # d sin(theta), m: the grating's wavelength
    sigma_derived = math.hypot(2.15e-10 * math.cos(theta) * sigma_theta,
                               sigma_spacing * math.sin(theta))  # fmt: skip
    lam_measured = measured(
        "d sin(theta) at the 54 V beam, m", f"{derived:.4e}", f"{sigma_derived:.2e}", METRE,
        DAVISSON_GERMER_SOURCE, kind="standard",
        note="derived from the measured angle; not independent of it",
    )  # fmt: skip
    return {
        "angle": compare(
            "Tier 11d's first order of the row, 54 eV",
            _first_order_degrees(spacing, energy), angle_54,
        ),  # fmt: skip
        "angle_65": compare(
            "Tier 11d's first order of the row, 65 eV",
            _first_order_degrees(spacing, 65.0 * ELECTRON_VOLT), angle_65,
        ),  # fmt: skip
        "wavelength": compare("de Broglie, 54 eV", wavelength(energy), lam_measured),
    }
