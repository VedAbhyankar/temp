"""The two Tier 14a runs with their closed forms: a free Gaussian packet spreading, and an
electron in a box, each run at two resolutions and read with Richardson's declared error.

Each function returns plain numbers: the run's readings, the closed form beside them, the
declared error, and whether the two agree. The runs are the engine's (grid, schrodinger,
observables); nothing here computes a wave's evolution itself.

Derivation: docs/notes/tier_notes/tier14a.md, "The two presets".
"""

import cmath
import functools
import math
import random

from mathematics.core.quantity import METRE, UNIT_ROUNDOFF, Quantity
from mathematics.special.angles import PI
from mathematics.special.trigonometric import degrees as angle_degrees
from physics.quantum.waves.constants import ELECTRON_MASS, HBAR
from physics.quantum.waves.diffraction import ELECTRON_VOLT, beam_orders, wavelength
from physics.quantum.waves.double_slit import (
    fringe_spacing,
    two_slit_intensity,
    wavelength_nonrelativistic,
    wavelength_relativistic,
)
from mathematics.analysis.grid_errors import richardson
from simulation.epistemic.data import compare, measured
from simulation.datasets import electron_waves
from simulation.datasets.electron_waves import DAVISSON_GERMER_1927, DAVISSON_GERMER_SOURCE, TONOMURA_1989
from physics.quantum.waves.grid import Grid
from physics.quantum.waves.observables import (
    norm_squared,
    overlap,
    phase_range,
    spread,
    weight_over,
)
from physics.quantum.waves.schrodinger import evolve_bounded

NANOMETRE = 1e-9  # m
# Every figure these runs return is computed in binary64 floats and Python's complex, and is a labelled estimate with no proven
# range (rigor_sweep.md, rule 1; owner item 110: complex stays until mathematics_advanced.md 2.1 replaces
# it). Its size is the run's declared error where one is returned (Richardson's, A0.40), else the rounding of the
# step, bounded in docs/notes/rigor/archive/tier14a_audit.md section 4; each returned dict carries this label under "estimate".
ESTIMATE = ("the truncation error is Richardson's estimate on two grids (A0.40); each reading is a range over the "
            "carried l2 radius of evolve_bounded (A14a.2), with its ends rounded outward (A0.8)")
MASS = ELECTRON_MASS.value  # kg, CODATA 2018
HBAR_VALUE = HBAR.value  # J s, exact (A14a.4)


def packet_width_closed(sigma0, t):
    """sigma(t) = sigma0 sqrt(1 + (hbar t / (2 m sigma0^2))^2), m: a free Gaussian's width."""
    return sigma0 * math.sqrt(1.0 + (HBAR_VALUE * t / (2.0 * MASS * sigma0 * sigma0)) ** 2)


def _gaussian(grid, sigma0):
    """psi(x, 0) = (2 pi sigma0^2)^(-1/4) exp(-x^2 / 4 sigma0^2): a packet at rest at x = 0."""
    norm = (2.0 * math.pi * sigma0 * sigma0) ** -0.25
    return [norm * math.exp(-(x * x) / (4.0 * sigma0 * sigma0)) + 0j for x in grid.points()]


def _half(band):
    """The half-width of a reading's range, as a float rounded up (A0.8)."""
    return (band.upper - band.lower) / 2.0


def _spreading_run(dx, dt, steps, sigma0, checkpoints):
    """The packet's width (a range) at each checkpoint step, and the norm squared's range at the end,
    with the carried l2 radius of evolve_bounded beside each state (A14a.2)."""
    grid = Grid(-15.0 * NANOMETRE, dx, round(30.0 * NANOMETRE / dx) + 1)
    potential = [0.0] * grid.n
    widths = {}
    final, final_radius = None, 0.0
    for k, psi, radius in evolve_bounded(grid, _gaussian(grid, sigma0), potential, MASS, dt, steps):
        if k in checkpoints:
            widths[k] = spread(grid, psi, radius)
        final, final_radius = psi, radius
    return widths, norm_squared(grid, final, final_radius)


FINE_POINTS = 601  # the fine spreading grid's points: 30 nm at dx = 0.05 nm, and one


@functools.lru_cache(maxsize=16)
def _free_packet_cached(sigma0, quarters):
    spreading_time = 2.0 * MASS * sigma0 * sigma0 / HBAR_VALUE
    coarse_steps, fine_steps = 1000, 2000
    coarse_checks = {i * coarse_steps // quarters for i in range(quarters + 1)}
    fine_checks = {i * fine_steps // quarters for i in range(quarters + 1)}
    coarse, coarse_norm = _spreading_run(
        0.1 * NANOMETRE, spreading_time / 500.0, coarse_steps, sigma0, coarse_checks
    )
    fine, fine_norm = _spreading_run(
        0.05 * NANOMETRE, spreading_time / 1000.0, fine_steps, sigma0, fine_checks
    )
    rows = []
    for i in range(quarters + 1):
        t = i * spreading_time * 2.0 / quarters
        k_coarse = i * coarse_steps // quarters
        k_fine = i * fine_steps // quarters
        c, f = coarse[k_coarse], fine[k_fine]
        extrapolated, declared = richardson(c.value, f.value)
        closed = packet_width_closed(sigma0, t)
        # The width's sums run over the fine grid's points, so their rounding is about gamma_n = n u of the width, an
        # estimate (A0.40); it is added to Richardson's, which alone falls below it at t = 0 where the two grids agree.
        declared += FINE_POINTS * UNIT_ROUNDOFF * closed + _half(c) + _half(f)
        rows.append(
            {
                "t_over_spreading": 2.0 * i / quarters,
                "t": t,
                "coarse": c.value,
                "fine": f.value,
                "coarse_band": (c.lower, c.upper),
                "fine_band": (f.lower, f.upper),
                "extrapolated": extrapolated,
                "declared_error": declared,
                "closed": closed,
                "agrees": abs(extrapolated - closed) <= declared,
            }
        )
    return {
        "sigma0": sigma0,
        "spreading_time": spreading_time,
        "norm_drift_fine": _drift(fine_norm),
        "norm_drift_coarse": _drift(coarse_norm),
        "norm_fine_band": (fine_norm.lower, fine_norm.upper),
        "rows": rows,
        "estimate": ESTIMATE,
    }


def free_packet(sigma0=NANOMETRE, quarters=4):
    """A free Gaussian electron packet, sigma0 = 1 nm, spreading for two spreading times.

    The coarse run has dx = 0.1 nm and dt = t_s / 500; the fine run has both halved. The
    spreading time t_s = 2 m sigma0^2 / hbar. Each width is a range over the carried radius (spread
    of the box around the stored state), and each row's declared error adds the two ranges'
    half-widths to Richardson's error and the rounding estimate. Returns a list of checkpoints,
    each with the closed form, the extrapolated reading, and whether the two agree.
    """
    return _free_packet_cached(float(sigma0), int(quarters))


free_packet.cache_info = _free_packet_cached.cache_info
free_packet.cache_clear = _free_packet_cached.cache_clear


def _drift(band):
    """The largest distance of the norm squared's range from 1: a bound on the norm's drift."""
    return max(abs(band.lower - 1.0), abs(band.upper - 1.0))


@functools.lru_cache(maxsize=16)
def _box_levels_cached(length, levels):
    rows = []
    for n in levels:
        energy_closed = n * n * math.pi**2 * HBAR_VALUE**2 / (2.0 * MASS * length * length)
        coarse = _box_energy(n, length, 99, 250)  # 99 points, dt = T_1 / 500
        fine = _box_energy(n, length, 199, 500)  # 199 points, dt = T_1 / 1000
        extrapolated, declared = richardson(coarse["energy"], fine["energy"])
        declared += coarse["half_width"] + fine["half_width"]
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
                "estimate": ESTIMATE,
            }
        )
    return rows


def box_levels(length=NANOMETRE, levels=(1, 2, 3)):
    """The levels of an electron in a box of width L: the run's energy from its phase rotation
    (a range from the overlap's disc), against E_n = n^2 pi^2 hbar^2 / (2 m L^2), at a coarse and a
    fine grid. The declared error is Richardson's plus the two energies' half-widths."""
    return _box_levels_cached(float(length), tuple(levels))


box_levels.cache_info = _box_levels_cached.cache_info
box_levels.cache_clear = _box_levels_cached.cache_clear


@functools.lru_cache(maxsize=32)
def _box_energy(n, length, points, steps):
    """The energy of the grid's n-th stationary state from the overlap's phase after `steps`
    steps of half the first level's period: E = -hbar Phi / t, Phi the unwrapped phase.

    The step phases are floats, which unwrap the phase by whole turns (each step's rotation is
    small by construction, D14). The phase at the end is read from the final overlap's disc
    (phase_range), which carries the run's l2 radius, and the whole-turn count is taken from the
    floats. The energy's range is -hbar times that phase's range over t."""
    dx = length / (points + 1)
    grid = Grid(dx, dx, points)  # walls at 0 and L, one spacing beyond the end points (A14a.3)
    potential = [0.0] * points
    shape = [math.sin(n * math.pi * (j + 1) / (points + 1)) + 0j for j in range(points)]
    norm = math.sqrt(norm_squared(grid, shape).value)
    initial = [a / norm for a in shape]  # the grid's own stationary state, normalized
    level_one = math.pi**2 * HBAR_VALUE**2 / (2.0 * MASS * length * length)
    period = 2.0 * math.pi * HBAR_VALUE / level_one  # the period of the first level
    dt = period / (2.0 * steps)  # half a period in `steps` steps
    unwrapped = 0.0
    previous = overlap(grid, initial, initial).centre
    current_disc = None
    for k, psi, radius in evolve_bounded(grid, initial, potential, MASS, dt, steps):
        if k == 0:
            continue
        current_disc = overlap(grid, initial, psi, 0.0, radius)
        current = current_disc.centre
        unwrapped += cmath.phase(current / previous)  # the step's rotation, small by construction
        previous = current
    elapsed = steps * dt
    angle = phase_range(current_disc)
    turns = round((unwrapped - angle.value) / (2.0 * math.pi))
    phase = angle + PI * Quantity(2.0 * turns)
    energy = Quantity(-HBAR_VALUE) * phase / Quantity(elapsed)
    return {
        "energy": energy.value,
        "half_width": _half(energy),
        "elapsed": elapsed,
    }


# The paper's own bound on a beam's angle: the electron beams fall off the plane grating lines
# systematically, and the angle corrections that would put them on are "from zero to about four
# degrees" (p. 730). The paper prints no other uncertainty for an angle; the apparent width of the
# 54 V spur is 25 degrees (p. 718), its least possible width 8.5 degrees. The bound is a maximum,
# so sigma = 4 / sqrt 3 degrees (A0.40). The record DAVISSON_GERMER_1927 holds the angles with that bound.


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
    record = DAVISSON_GERMER_1927
    grating = record[electron_waves.GRATING]  # the printed 2.15 Angstrom, a maximum (A0.40)
    sigma_spacing = grating.sigma.value
    spacing = grating.range
    energy = record[electron_waves.VOLTAGE_54].value.value * ELECTRON_VOLT  # the printed 54 V, a statement
    energy_65 = record[electron_waves.VOLTAGE_65].value.value * ELECTRON_VOLT  # the printed 65 V, a statement
    angle_54 = record[electron_waves.ANGLE_54]
    angle_65 = record[electron_waves.ANGLE_65]
    theta = math.radians(angle_54.value.value)
    sigma_theta = math.radians(angle_54.sigma.value)  # rad, the angle's sigma above
    derived = grating.value.value * math.sin(theta)  # d sin(theta), m: the grating's wavelength
    sigma_derived = math.hypot(grating.value.value * math.cos(theta) * sigma_theta,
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
            _first_order_degrees(spacing, energy_65), angle_65,
        ),  # fmt: skip
        "wavelength": compare("de Broglie, 54 eV", wavelength(energy), lam_measured),
    }


# Tunnelling: a Gaussian packet of mean energy 1 eV meets a rectangular barrier of height 3 eV and
# width 0.2 nm, centred on the origin. The barrier's edges lie midway between grid points, so the
# grid's staircase of V is symmetric about each edge and the edges are not placed on nodes.
TUNNEL_ENERGY_EV = 1.0  # eV, the packet's mean energy
TUNNEL_HEIGHT_EV = 3.0  # eV, V0 > E
TUNNEL_WIDTH = 0.2 * NANOMETRE  # a, m
TUNNEL_PACKET_WIDTH = NANOMETRE  # sigma0, m: the packet's spatial sigma at the start
TUNNEL_START = -12.0 * NANOMETRE  # the packet's centre at t = 0, m
TUNNEL_HALF_LENGTH = 30.0 * NANOMETRE  # the walls lie at +- this, m
TUNNEL_SPREADING_STEPS = 500  # coarse run: dt = t_s / 500; the fine run halves dt
TUNNEL_TIME_SPREADING = 2.64  # the run ends at 2.64 t_s = 45.6 fs, after the packet has passed


def transmission(energy, height, width):
    """The plane-wave transmission of a rectangular barrier, E < V0 (Griffiths, ch. 2):

        T = [1 + V0^2 sinh^2(kappa a) / (4 E (V0 - E))]^-1,  kappa = sqrt(2 m (V0 - E)) / hbar.

    energy, height: J, with E < V0; width: m. Raises for E >= V0, which the packet's sum never reaches.
    """
    if not energy < height:
        raise ValueError("the closed form here is for E below the barrier's height")
    kappa = math.sqrt(2.0 * MASS * (height - energy)) / HBAR_VALUE
    ratio = height * height * math.sinh(kappa * width) ** 2 / (4.0 * energy * (height - energy))
    return 1.0 / (1.0 + ratio)


def packet_transmission(mean_energy, height, width, sigma0, intervals):
    """T averaged over the packet's momentum distribution, the sum of T(E(k)) weighted by
    |phi(k)|^2 proportional to exp(-2 sigma0^2 (k - k0)^2), over k0 +- 6 sigma_k with
    sigma_k = 1 / (2 sigma0), by the trapezoid rule on `intervals` steps.

    Returns (the average, the sum's error). The error is an estimate, labelled so (A0.40): the
    difference between this sum and the one with twice the intervals (the trapezoid error of a
    Gaussian falls faster than any power of the step), plus the bound erfc(6 / sqrt 2) = 2.0e-9 on
    the weight cut off beyond k0 +- 6 sigma_k, since 0 <= T <= 1.
    """

    def average(count):
        k0 = math.sqrt(2.0 * MASS * mean_energy) / HBAR_VALUE
        sigma_k = 1.0 / (2.0 * sigma0)
        low, high = k0 - 6.0 * sigma_k, k0 + 6.0 * sigma_k
        step = (high - low) / count
        total = weight = 0.0
        for i in range(count + 1):
            k = low + i * step
            energy = (HBAR_VALUE * k) ** 2 / (2.0 * MASS)
            w = math.exp(-2.0 * sigma0 * sigma0 * (k - k0) ** 2) * (0.5 if i in (0, count) else 1.0)
            total += w * transmission(energy, height, width)
            weight += w
        return total / weight

    coarse_sum = average(intervals)
    fine_sum = average(2 * intervals)
    tail = math.erfc(6.0 / math.sqrt(2.0))  # the weight beyond +- 6 sigma_k; T lies in [0, 1]
    return fine_sum, abs(fine_sum - coarse_sum) + tail


def _tunnelling_run(dx, dt, steps):
    """The transmitted, reflected and inside weights after `steps` steps of dt, each a range over the
    carried radius (weight_over), and the norm squared's range, on a grid of spacing dx whose nodes
    sit so that the barrier's edges fall midway between them."""
    edge = TUNNEL_WIDTH / 2.0
    grid = Grid(-TUNNEL_HALF_LENGTH - dx / 2.0, dx, round(2.0 * TUNNEL_HALF_LENGTH / dx) + 2)
    points = grid.points()
    potential = [TUNNEL_HEIGHT_EV * ELECTRON_VOLT.value if abs(x) < edge else 0.0 for x in points]
    energy = TUNNEL_ENERGY_EV * ELECTRON_VOLT.value
    k0 = math.sqrt(2.0 * MASS * energy) / HBAR_VALUE
    s0 = TUNNEL_PACKET_WIDTH
    raw = [
        cmath.exp(-((x - TUNNEL_START) ** 2) / (4.0 * s0 * s0) + 1j * k0 * x) for x in points
    ]  # a packet moving right, from x = -12 nm, with mean momentum hbar k0
    norm = math.sqrt(norm_squared(grid, raw).value)
    psi = [a / norm for a in raw]
    final, final_radius = psi, 0.0
    for _, final, final_radius in evolve_bounded(grid, psi, potential, MASS, dt, steps):
        pass
    right = [j for j, x in enumerate(points) if x > edge]
    left = [j for j, x in enumerate(points) if x < -edge]
    inside = [j for j, x in enumerate(points) if abs(x) <= edge]
    return (
        weight_over(grid, final, final_radius, right),
        weight_over(grid, final, final_radius, left),
        weight_over(grid, final, final_radius, inside),
        norm_squared(grid, final, final_radius),
    )


def tunnelling_barrier():
    """A 1 eV Gaussian packet on a 3 eV barrier of 0.2 nm: the probability to the right of the barrier
    after the packet has passed, at two resolutions, each a range over the carried radius; Richardson's
    error and the readings' half-widths are declared beside the run's T, and the packet-averaged
    closed form (Griffiths, ch. 2) carries the sum's error. The two are added to give the declared error."""
    spreading_time = 2.0 * MASS * TUNNEL_PACKET_WIDTH**2 / HBAR_VALUE
    energy = TUNNEL_ENERGY_EV * ELECTRON_VOLT.value
    height = TUNNEL_HEIGHT_EV * ELECTRON_VOLT.value
    coarse_steps = round(TUNNEL_TIME_SPREADING * TUNNEL_SPREADING_STEPS)
    fine_steps = 2 * coarse_steps
    coarse = _tunnelling_run(0.1 * NANOMETRE, spreading_time / TUNNEL_SPREADING_STEPS, coarse_steps)
    fine = _tunnelling_run(
        0.05 * NANOMETRE, spreading_time / (2.0 * TUNNEL_SPREADING_STEPS), fine_steps
    )
    transmitted, declared_run = richardson(coarse[0].value, fine[0].value)  # an estimate (A0.40)
    declared_run += _half(coarse[0]) + _half(fine[0])
    averaged, sum_error = packet_transmission(
        energy, height, TUNNEL_WIDTH, TUNNEL_PACKET_WIDTH, 600
    )
    declared = declared_run + sum_error
    return {
        "mean_energy_ev": TUNNEL_ENERGY_EV,
        "height_ev": TUNNEL_HEIGHT_EV,
        "width": TUNNEL_WIDTH,
        "sigma0": TUNNEL_PACKET_WIDTH,
        "time": TUNNEL_TIME_SPREADING * spreading_time,
        "coarse": coarse[0].value,
        "fine": fine[0].value,
        "transmitted": transmitted,
        "reflected": fine[1].value,
        "inside": fine[2].value,
        "declared_run": declared_run,
        "closed_mean_energy": transmission(energy, height, TUNNEL_WIDTH),
        "closed_averaged": averaged,
        "sum_error": sum_error,
        "declared_error": declared,
        "agrees": abs(transmitted - averaged) <= declared,
        "norm_drift": _drift(fine[3]),
        "estimate": ESTIMATE,
    }


# The electron double slit (Tonomura et al., Am. J. Phys. 57, 117 (1989)): electrons through two
# slits, the pattern built up one electron at a time. The voltage, 50 kV, is the record TONOMURA_1989's statement,
# UNVERIFIED; the slit separation and the screen distance are an illustrative geometry; the paper's record
# is confirmed through Crossref (doi:10.1119/1.16104), its full text was not read, so its geometry is not known here.
DOUBLE_SLIT_KINETIC_EV = TONOMURA_1989[electron_waves.TONOMURA_VOLTAGE].value.value  # eV at 50 kV, UNVERIFIED
DOUBLE_SLIT_SEPARATION = 5.0e-6  # d, m: illustrative, unverified
DOUBLE_SLIT_DISTANCE = 1.0  # L, m: illustrative, unverified
DOUBLE_SLIT_SEED = 1989  # the recorded seed of the arrivals (A8)
DOUBLE_SLIT_ELECTRONS = 20000
DOUBLE_SLIT_BINS = 40
DOUBLE_SLIT_FRINGES = 3  # the screen's window runs this many fringe spacings either side of the axis
DOUBLE_SLIT_SNAPSHOTS = (1, 10, 100, 1000, 10000)  # the arrivals after this many electrons


def _histogram(arrivals, half, width, bins):
    counts = [0] * bins
    for x in arrivals:
        counts[min(int((x + half) / width), bins - 1)] += 1
    return counts


def double_slit_buildup(seed=DOUBLE_SLIT_SEED, electrons=DOUBLE_SLIT_ELECTRONS):
    """Electrons at 50 kV through two slits, one at a time, each arrival drawn by rejection from
    Tier 11d's two-slit intensity at de Broglie's wavelength (A8, A11.69, A14a.5), from a recorded
    seed. The chi-squared of the arrivals' bins against the pattern's bin probabilities, read as
    standard deviations, is the run's agreement: (chi^2 - dof) / sqrt(2 dof).

    Returns the wavelengths (non-relativistic and relativistic, m) and their relative difference,
    the fringe spacing (m), the arrivals' histograms after each snapshot, and the agreement.
    """
    energy = DOUBLE_SLIT_KINETIC_EV * ELECTRON_VOLT.value
    separation, distance = DOUBLE_SLIT_SEPARATION, DOUBLE_SLIT_DISTANCE
    lam_nr = wavelength_nonrelativistic(energy)
    lam_rel = wavelength_relativistic(energy)
    spacing = fringe_spacing(separation, lam_rel, distance)
    half = DOUBLE_SLIT_FRINGES * spacing
    bins = DOUBLE_SLIT_BINS
    width = 2.0 * half / bins
    rng = random.Random(seed)
    arrivals = []
    while len(arrivals) < electrons:  # rejection: a uniform proposal, kept with the pattern's probability
        x = rng.uniform(-half, half)
        if rng.random() < two_slit_intensity(x, separation, lam_rel, distance):  # A8 relaxed: seeded draw
            arrivals.append(x)
    counts = _histogram(arrivals, half, width, bins)
    weights = []
    for k in range(bins):  # the pattern's probability in each bin, a midpoint sum of 100 points
        total = 0.0
        for s in range(100):
            x = -half + (k + (s + 0.5) / 100.0) * width
            total += two_slit_intensity(x, separation, lam_rel, distance)
        weights.append(total)
    norm = sum(weights)
    expected = [electrons * w / norm for w in weights]
    chi_squared = sum((c - e) ** 2 / e for c, e in zip(counts, expected))  # statistical (A0.40)
    dof = bins - 1
    snapshots = {
        n: _histogram(arrivals[:n], half, width, bins) for n in DOUBLE_SLIT_SNAPSHOTS if n <= electrons
    }
    return {
        "kinetic_ev": DOUBLE_SLIT_KINETIC_EV,
        "wavelength_nonrelativistic": lam_nr,
        "wavelength_relativistic": lam_rel,
        "relativistic_shortening": 1.0 - lam_rel / lam_nr,
        "fringe_spacing": spacing,
        "electrons": electrons,
        "snapshots": snapshots,
        "counts": counts,
        "expected": expected,
        "chi_squared": chi_squared,
        "chi_squared_sigma": (chi_squared - dof) / math.sqrt(2.0 * dof),
        "geometry": "illustrative: the slit separation and screen distance are not Tonomura's",
        "estimate": ESTIMATE,
    }
