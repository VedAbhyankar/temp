"""Tier 14d's presets: the black body at FIRAS's temperature, Sirius B as a degenerate gas, and the Bose gas of
87Rb as a box through its condensation and as a trap with its finite size.

Both are calculator presets. The photon gas's spectrum and the white dwarf's electrons are closed forms with no motion in them,
so each scene holds one body at rest and stops after one second, and the numbers in each explainer are the engine's, read from the
closed forms (photons.py, fermions.py, lane_emden.py) and the records in simulation/datasets.
"""

from mathematics.core.quantity import (
    DIMENSIONLESS,
    Dimension,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from physics.thermodynamics.units import KELVIN
from physics.quantum.statistics.fermions import (
    chandrasekhar_mass,
    classical_pressure,
    degeneracy_pressure_nonrelativistic,
    fermi_momentum,
    nonrelativistic_polytrope_radius,
    virial_mean_pressure,
)
from physics.quantum.statistics.photons import (
    peak_frequency,
    photon_energy_density,
    planck_density,
    rayleigh_jeans_density,
)
from physics.quantum.statistics.units import SOLAR_MASS, SOLAR_RADIUS
from physics.electromagnetism.charge.units import (
    ATOMIC_MASS_UNIT,
    ELECTRON_MASS,
    ELEMENTARY_CHARGE,
    SPEED_OF_LIGHT,
)
from physics.quantum.statistics.condensation import (
    critical_temperature_box,
    critical_temperature_trap,
    critical_temperature_trap_discrete,
    trap_model_error,
)
from simulation.datasets import find
from simulation.datasets.firas import FIRAS
from simulation.datasets.nuclei import ame_rows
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

# The Bose gas of 87Rb. The density, the atom number and the trap frequency are model values chosen for the presets,
# labelled as such. The mass is the AME 2020 value read from the saved table.
RB87_DENSITY = 1e20  # m^-3, a model value
TRAP_ATOMS = 100000  # a model value
TRAP_OMEGA = 2 * 3.141592653589793 * 100.0  # rad/s: a model value of 100 Hz


def rb87_atomic_mass():
    """87Rb's atomic mass in kg: 87 atomic mass units plus the mass excess printed in the AME 2020 row for Z = 37, A = 87
    (-84597.802 +- 0.006 keV), converted by the exact SI relation, its range three standard uncertainties (A0.40)."""
    [row] = [r for r in ame_rows() if (r[0], r[2]) == (37, 87)]
    kev_to_kg = 1e3 * ELEMENTARY_CHARGE.value / SPEED_OF_LIGHT.value**2
    excess = Quantity(float(row[4]) * kev_to_kg, Dimension(mass=1), radius=3 * float(row[5]) * kev_to_kg)
    return ATOMIC_MASS_UNIT * 87 + excess


def box_critical_temperature():
    return critical_temperature_box(RB87_DENSITY, rb87_atomic_mass())


def trap_critical_temperature():
    return critical_temperature_trap(TRAP_ATOMS, TRAP_OMEGA)


def trap_finite_size_error():
    return trap_model_error(TRAP_ATOMS, TRAP_OMEGA)


def trap_discrete_critical_temperature():
    return critical_temperature_trap_discrete(TRAP_ATOMS, TRAP_OMEGA)  # K, a float from the exact level sum


def bose_condensate_rb87_box(scene):
    _at_rest(scene, "Rb-87 gas in a box, at rest")


def bose_trap_finite_size(scene):
    _at_rest(scene, "Rb-87 cloud in a trap, at rest")


BOSE_CONDENSATE_RB87_BOX = Preset(
    "BOSE_CONDENSATE_RB87_BOX",
    "A box of 87Rb through its condensation",
    "87Rb at 1e20 atoms per cubic metre: the critical temperature from zeta(3/2), 398 nK, and the condensate fraction "
    "1 - (T/T_c)^(3/2) at each temperature below it.",
    bose_condensate_rb87_box,
    focus=None,
    view="systems",
    tier="14d",
)

BOSE_TRAP_FINITE_SIZE = Preset(
    "BOSE_TRAP_FINITE_SIZE",
    "A trap of 100000 atoms, and the shift its size makes",
    "100000 atoms in an isotropic 100 Hz trap: the leading critical temperature from zeta(3), 209.5 nK, its model error "
    "from the finite size, and the level sum solved exactly, which lies inside that error.",
    bose_trap_finite_size,
    focus=None,
    view="systems",
    tier="14d",
)

TIER14D_PRESETS = [BLACK_BODY_FIRAS, SIRIUS_B_DEGENERATE, BOSE_CONDENSATE_RB87_BOX, BOSE_TRAP_FINITE_SIZE]
