"""History's rolling and dissipation, each with the figures its source gives (batch B2).

Joule's paddle-wheel of 1849: a falling weight held to a steady speed by the drag of paddles in
water, its work turned to heat, and the water warmed at its heat capacity. Each build function
calls the Scene's public methods and nothing else, written out in full so its explainer can
show the very same code.

Derivation: docs/notes/tier_notes/tier3.md, "Joule's paddle-wheel".
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from physics.energy import heat
from mathematics.core.units_energy import KELVIN
from simulation.datasets.joule import (
    BTU_59F,
    FAHRENHEIT_DEGREE,
    FALL_INCHES,
    FALLS,
    FOOT,
    GRAIN,
    INCH,
    JOULE,
    POUND,
    SPEED_INCHES_PER_SECOND,
    TABLE_IX,
    WATER_GRAINS,
    WORK_FOOT_POUNDS,
    manchester_gravity,
)
from simulation.presets.programs import from_programs

STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
ONE_KELVIN = decimal("1", KELVIN)
# Joule's own reduction of the water's weight in air to its mass in vacuo, the ratio of
# Table IX's water series in air to in vacuo: 773.640 / 772.692 = 1.0012269.
TO_VACUUM = decimal(TABLE_IX[0][2], DIMENSIONLESS) / decimal(TABLE_IX[0][3], DIMENSIONLESS)
# Water's specific heat at 59 deg F from the British thermal unit: 1054.80 J per pound per
# 5/9 K, 4185.80 J/(kg K).
WATER_SPECIFIC_HEAT = BTU_59F / (POUND * FAHRENHEIT_DEGREE * ONE_KELVIN)


def _joule_evidence(scene):
    """Joule's rise in twenty falls beside the run's: each fall warms the bath alike, so the
    twenty warm it twenty times as much, read in degrees Fahrenheit (A3.12, A3.13). Caloric,
    a heat that is a substance conserved, T = Q_c / C, has no source for a rise: the closed
    vessel lets none in, and stirring leaves the water's capacity C unchanged."""
    if scene.heat_bath() is None or scene.spring_heat().value == 0.0:
        return []
    rise = scene.bath_warming() * FALLS / (FAHRENHEIT_DEGREE * ONE_KELVIN)
    measured = JOULE["Joule 1849, the water's rise in twenty falls, deg F"]
    return [
        ("Work becomes heat, W = M c ΔT (the run, twenty falls)", rise, measured),
        ("Caloric: stirring makes no heat", decimal("0", DIMENSIONLESS), measured),
    ]


TIER3_HISTORY_PRESETS = from_programs(3, ("JOULES_PADDLE",))
