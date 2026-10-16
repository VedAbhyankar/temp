"""Tier 14d's presets: the black body at FIRAS's temperature, and Sirius B as a degenerate gas.

Both are calculator presets. The photon gas's spectrum and the white dwarf's electrons are closed forms with no motion in them,
so each scene holds one body at rest and stops after one second, and the numbers in each explainer are the engine's, read from the
closed forms (photons.py, fermions.py, lane_emden.py) and the records in simulation/datasets.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier12_thermodynamics.units import KELVIN
from engine.tier14d_statistics.fermions import (
    chandrasekhar_mass,
    classical_pressure,
    degeneracy_pressure_nonrelativistic,
    fermi_momentum,
    nonrelativistic_polytrope_radius,
    virial_mean_pressure,
)
from engine.tier14d_statistics.photons import (
    peak_frequency,
    photon_energy_density,
    planck_density,
    rayleigh_jeans_density,
)
from engine.tier14d_statistics.units import SOLAR_MASS, SOLAR_RADIUS
from engine.tier11a_charge.units import ATOMIC_MASS_UNIT, ELECTRON_MASS, SPEED_OF_LIGHT
from simulation.datasets import find
from simulation.datasets.firas import FIRAS
from simulation.presets.preset import Preset

TICK = decimal("1", SECOND)
FIRAS_TEMPERATURE = Quantity(FIRAS.measurements["CMB temperature"].value.value, KELVIN,
                             radius=3 * FIRAS.measurements["CMB temperature"].sigma.value)  # fmt: skip
SIRIUS_B = find("SIRIUS B")
MU_E = 2.0  # carbon and oxygen: two nucleons per electron (A14d.2)
CORE_TEMPERATURE = 1e7  # K: an order of magnitude for a white dwarf's core, a model value (not measured)


def _at_rest(scene, name):
    """One body at rest with no acceleration, named for the object the explainer describes: the sandbox has
    something to show, and the spectrum or the pressures are the closed forms, and its motion plays no part in them."""
    scene.set_step_size(TICK)
    scene.add_object(name, decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))  # a positive horizon, for the lessons' previews


def black_body_firas(scene):
    _at_rest(scene, "Cavity wall, 2.72548 K")


def sirius_b_degenerate(scene):
    _at_rest(scene, "Sirius B, at rest")


def sirius_b_mass():
    return SIRIUS_B.measurements["mass"].value.value * SOLAR_MASS  # kg


def sirius_b_radius():
    return SIRIUS_B.measurements["radius"].value.value * SOLAR_RADIUS  # m


def mean_density():
    radius = sirius_b_radius()
    return 3 * sirius_b_mass() / (4 * 3.141592653589793 * radius**3)  # kg/m^3


def electron_density():
    return mean_density() / (MU_E * ATOMIC_MASS_UNIT.value)  # m^-3


def nonrelativistic_radius_in_solar_radii():
    return nonrelativistic_polytrope_radius(sirius_b_mass(), MU_E) / SOLAR_RADIUS


def sirius_b_evidence(scene):
    """The measured radius beside the non-relativistic n = 3/2 estimate for the measured mass (A0.40). Not
    the preset's evidence: at p_F = 1.12 m_e c the non-relativistic expansion has broken down, so the comparison has
    no meaning and no verdict is given (DATA.md; audit D4)."""
    return [
        (
            "n = 3/2 polytrope, non-relativistic K (A14d.2)",
            Quantity(nonrelativistic_radius_in_solar_radii(), DIMENSIONLESS),
            SIRIUS_B.measurements["radius"],
        )
    ]


BLACK_BODY_FIRAS = Preset(
    "BLACK_BODY_FIRAS",
    "The black body at FIRAS's temperature",
    "Planck's spectrum at 2.72548 K, the cosmic background's temperature from COBE's FIRAS, beside "
    "Rayleigh and Jeans's line: its peak at 160 GHz, and the total energy density a T^4.",
    black_body_firas,
    focus=None,
    view="systems",
    tier="14d",
)

SIRIUS_B_DEGENERATE = Preset(
    "SIRIUS_B_DEGENERATE",
    "Sirius B held up by degenerate electrons",
    "The white dwarf of 1.018 solar masses in 0.008 solar radii: a classical gas at 1e7 K is far too "
    "weak to hold it up, its degenerate electrons are not, and the non-relativistic radius overstates "
    "the measured one by a factor of about 1.6.",
    sirius_b_degenerate,
    focus=None,
    view="systems",
    tier="14d",
)

TIER14D_PRESETS = [BLACK_BODY_FIRAS, SIRIUS_B_DEGENERATE]
