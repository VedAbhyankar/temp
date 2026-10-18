"""Tier 16a's presets: the zitterbewegung of a Dirac packet, the Klein step, the Klein step's reflection against its height, the
Klein-Gordon field on a grid, and a Dirac particle of the muon's mass.

All five are calculator presets, as Tiers 14a, 14b and 14d are: the scene holds one body at rest, and the numbers are the
engine's, read from the runs of engine/tier16a_relativistic (the Dirac packet's mean position, the Klein step's closed form and
its packet average, the Klein-Gordon lattice's group velocity) and from the records in simulation/datasets (particles.py).
The Klein step's run (klein.scatter) takes over a minute on both grids, so its figures are quoted in the explainer and checked
by the tests of tests/test_tier16a_klein.py; the preset itself computes no run.
"""

import math

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier11a_charge.units import SPEED_OF_LIGHT
from engine.tier14a_waves_of_matter.constants import ELECTRON_MASS, HBAR
from engine.tier16a_relativistic import dirac, klein, klein_gordon
from simulation.datasets.particles import PARTICLES
from simulation.presets.preset import Preset

TICK = decimal("1", SECOND)  # a positive horizon for the lessons' previews; the numbers are the engine's
C = SPEED_OF_LIGHT.value  # m/s
M_E = ELECTRON_MASS.value  # kg
HBAR_VALUE = HBAR.value  # J s
MUON_MASS = PARTICLES["muon mass"].value.value  # kg, CODATA 2018 (simulation/datasets/particles.py)

# The Zitterbewegung run, in units hbar = c = m = 1 (dirac.py): the grid and the times of the test that holds the run.
ZB_GRID = 192
ZB_LENGTH = 96.0  # hbar / mc
ZB_WIDTH = 6.0  # hbar / mc
ZB_TIMES = [0.5 * n for n in range(61)]  # t in [0, 30], hbar / mc^2

# The Klein step's energies (klein.py, in mc^2): the incident total energy and the heights swept.
KLEIN_ENERGY = 2.0
KLEIN_HEIGHT = 6.0  # V0 = 6 mc^2, the test's step: its run is quoted in the explainer
KLEIN_HEIGHTS = (3.2, 3.5, 4.0, 5.0, 6.0, 10.0, 20.0, 50.0)

# The Klein-Gordon lattice of the test that holds it: 1 MeV carriers, 0.2 radian per grid point, s = 0.5 (A16a.1).
PC_1MEV = math.sqrt((1.0e6 * 1.602176634e-19) ** 2 + 2.0 * (1.0e6 * 1.602176634e-19) * M_E * C * C)
KG_K0 = PC_1MEV / (C * HBAR_VALUE)
KG_DX = 0.2 / KG_K0
KG_DT = 0.5 * KG_DX / C
KG_RATIOS = (0.2, 1.0, 2.0, 3.0)  # k dx values for the lattice's group velocity


def _at_rest(scene, name):
    """One body at rest with no acceleration, named for the object the explainer describes."""
    scene.set_step_size(TICK)
    scene.add_object(name, decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))


def zitterbewegung(scene):
    _at_rest(scene, "Dirac packet, mixed spinor")


def klein_step(scene):
    _at_rest(scene, "Dirac packet on a step, V0 = 6 mc^2")


def klein_sweep(scene):
    _at_rest(scene, "Dirac packet, step height swept")


def lattice(scene):
    _at_rest(scene, "Klein-Gordon field on a grid")


def muon_zitterbewegung(scene):
    _at_rest(scene, "Dirac particle of the muon's mass")


# --- the Zitterbewegung (Dirac 1928; Schrodinger 1930) ---------------------------------------------------------------------

def zitterbewegung_run():
    """The mixed packet's mean position at ZB_TIMES: the dominant frequency in units of mc^2 / hbar, and the amplitude
    at 2 mc^2 / hbar, in units of hbar / mc. The positive-energy packet's amplitude, the same run, is returned as well."""
    mixed = dirac.gaussian_packet(ZB_GRID, ZB_LENGTH, ZB_LENGTH / 2.0, ZB_WIDTH, positive_only=False)
    series = dirac.mean_position_series(mixed, ZB_TIMES, ZB_GRID, ZB_LENGTH)
    frequency = dirac.dominant_frequency(ZB_TIMES, series, low=1.9, high=2.1, steps=4000)
    amplitude = dirac.oscillation_amplitude(ZB_TIMES, series, 2.0)
    positive = dirac.gaussian_packet(ZB_GRID, ZB_LENGTH, ZB_LENGTH / 2.0, ZB_WIDTH, positive_only=True)
    positive_series = dirac.mean_position_series(positive, ZB_TIMES, ZB_GRID, ZB_LENGTH)
    return {"frequency": frequency, "amplitude": amplitude,
            "positive_amplitude": dirac.oscillation_amplitude(ZB_TIMES, positive_series, 2.0)}  # fmt: skip


def zitterbewegung_frequency(mass=M_E):
    """2 m c^2 / hbar, rad/s: the zitterbewegung's angular frequency (Dirac's, A16a.2)."""
    return 2.0 * mass * C * C / HBAR_VALUE


def zitterbewegung_amplitude(mass=M_E):
    """hbar / 2 m c, m: the zitterbewegung's amplitude, half the reduced Compton wavelength."""
    return HBAR_VALUE / (2.0 * mass * C)


# --- the Klein step (Klein 1929) ----------------------------------------------------------------------------------------

def klein_reflection(height):
    """The formula's reflection R at the incident energy and the step height, both in mc^2 (A16a.4)."""
    return klein.reflection(KLEIN_ENERGY, height)


def klein_transmission(height):
    return klein.transmitted_flux_share(KLEIN_ENERGY, height)


def klein_limit():
    """R as V0 grows without bound: ((kappa_inf - 1) / (kappa_inf + 1))^2 with kappa_inf = sqrt((E + 1) / (E - 1))."""
    kappa = math.sqrt((KLEIN_ENERGY + 1.0) / (KLEIN_ENERGY - 1.0))
    return ((kappa - 1.0) / (kappa + 1.0)) ** 2


# --- the Klein-Gordon lattice (A16a.1) ----------------------------------------------------------------------------------

def lattice_ratio(kdx):
    """The lattice group velocity over the continuum's, at the wavenumber k with k dx = kdx, for the 1 MeV carrier."""
    k = kdx / KG_DX
    omega = klein_gordon.frequency(k, M_E)
    continuum = C * C * k / omega
    lattice_value = klein_gordon.lattice_group_velocity(k, KG_DX, KG_DT, M_E)
    return lattice_value / continuum


def muonic_zitterbewegung():
    """The muon's zitterbewegung: angular frequency 2 m_mu c^2 / hbar, and amplitude hbar / 2 m_mu c, both in SI."""
    return zitterbewegung_frequency(MUON_MASS), zitterbewegung_amplitude(MUON_MASS)


def _preset(key, name, description, build):
    return Preset(key, name, description, build, focus=None, view="systems", tier="16a")


TIER16A_PRESETS = [
    _preset("ZITTERBEWEGUNG", "A Dirac packet trembles at two mc squared over hbar",
            "A packet of mixed positive and negative energy, of width 6 hbar/mc, trembles at 2 mc^2/hbar, about 1.55 × 10^21 "
            "rad/s, with an amplitude of half the reduced Compton wavelength; its positive-energy packet does not tremble.",
            zitterbewegung),
    _preset("KLEIN_STEP_1929", "Klein's step: an electron leaks through a barrier higher than its energy",
            "A Dirac packet of total energy 2 mc^2 on a step of height 6 mc^2: the reflection is 0.146 and the transmitted "
            "share 0.854, where Schrodinger's theory reflects everything.",
            klein_step),
    _preset("KLEIN_STEP_SWEEP", "Klein's step against its height: the reflection never goes to zero",
            "The reflection of a Dirac packet of energy 2 mc^2 against a step of height from 3.2 to 50 mc^2: it falls from "
            "0.49 to 0.077, and tends to 0.072 as the step grows; the transmitted share rises from 0.51 to 0.92.",
            klein_sweep),
    _preset("KLEIN_GORDON_LATTICE", "A Klein-Gordon field on a grid: the group velocity fails at k dx near 1",
            "The Klein-Gordon field's leapfrog lattice at the carrier of a 1 MeV electron: its group velocity is within "
            "0.4 per cent of the continuum's at k dx = 0.2, 10 per cent low at 1, and near zero at the Nyquist limit.",
            lattice),
    _preset("MUON_ZITTERBEWEGUNG", "A Dirac particle of the muon's mass trembles 207 times faster and 207 times less",
            "The same Dirac equation with the muon's mass: its zitterbewegung runs at 3.2 × 10^23 rad/s, with an amplitude "
            "of 9.3 × 10^-16 m, a world of heavier leptons.",
            muon_zitterbewegung),
]
