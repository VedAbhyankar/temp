"""Heat in a bath: mechanical energy lost to a fluid warms it at its heat capacity (A3.12).

Tier 3's first re-opening, for Joule's paddle-wheel of 1849. A falling weight stirs water;
the paddle's drag turns the weight's work into heat Q (Tier 9 counts it, A9.18), and the water
and its vessel, of heat capacity C = sum m_i c_i, warm by

    Delta T = Q / C.

It is the first law for a closed bath that does no work, dU = dQ, with U = C T while C is
constant over the rise. Water's specific heat changes by about 0.3 % between 10 and 30 deg C
(IAPWS-95, as NIST's Chemistry WebBook gives it; a figure not re-read for this module), some
5e-5 of itself over the 0.3 K of Joule's rise, so a constant C is the limit stated here, and no heat leaves the bath: its exchange with the room is a correction the
experimenter measures, as Joule did with the weights at rest.

Derivation: docs/notes/tier_notes/tier3.md, "Joule's paddle-wheel".
"""

TIER = (3, "")  # the tier that introduced this module

from mathematics.core.quantity import require
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.core.units_energy import JOULE, JOULE_PER_KELVIN, JOULE_PER_KILOGRAM_KELVIN


def heat_capacity(mass, specific_heat):
    """C = m c, in J/K, of a mass of one substance (A3.12)."""
    require(mass, KILOGRAM, "a bath's mass")
    if mass.lower <= 0.0:  # A3.12: a bath has positive mass
        raise ValueError(f"a bath's mass is surely positive, not {mass!r} (A3.12)")
    require(specific_heat, JOULE_PER_KILOGRAM_KELVIN, "a specific heat")
    if specific_heat.lower <= 0.0:  # A3.12: a heat capacity is surely positive
        raise ValueError(f"a specific heat is surely positive, not {specific_heat!r} (A3.12)")
    return mass * specific_heat


def warming(heat, capacity):
    """Delta T = Q / C: the rise of a closed bath of constant heat capacity C that takes the
    heat Q and does no work (A3.12)."""
    require(heat, JOULE, "a heat")
    require(capacity, JOULE_PER_KELVIN, "a heat capacity")
    if capacity.lower <= 0.0:  # A3.12: a bath that warms has a surely positive capacity
        raise ValueError(f"a bath's heat capacity is surely positive, not {capacity} (A3.12)")
    return heat / capacity
