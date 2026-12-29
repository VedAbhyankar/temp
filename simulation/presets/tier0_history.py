"""History's examples of numbers and small mechanics, each with the figures its source gives.

The Patriot's clock at Dhahran, Galileo's folio 107v, Sagredo's rule of a speed in proportion to the distance
fallen, and Leibniz's two bodies of 1686 and the Mars Climate Orbiter (Tiers 3 and 2). The three of Tier 0 are built from their programs, worlds/tier0/KEY.scene
(language_spec.md 11.4); the Patriot's evidence stays a Python function, found by its key (evidence_kept.py).
Derivation and sources: docs/notes/tier_notes/tier0.md, "Methods and proofs", `tier0_history.py`.
"""

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from simulation.datasets.timed_falls import TIMED_FALLS
from simulation.datasets.patriot import GAO_TABLE, MILE, PATRIOT, SCUD_MILES_PER_HOUR
from simulation.presets.preset import Preset
from simulation.presets.programs import from_programs

HOUR = decimal("3600", SECOND)
POUND = decimal("0.45359237", KILOGRAM)  # exact by definition (1959)
FOOT = decimal("0.3048", METRE)  # exact by definition (1959)
STANDARD_GRAVITY = decimal(
    "9.80665", METRE_PER_SECOND_SQUARED
)  # exact by definition (1901)
POUND_FORCE = POUND * STANDARD_GRAVITY  # 4.4482216152605 N, exact by definition
NEWTON_SECOND = decimal("1", NEWTON * SECOND)
POUND_FORCE_SECOND = POUND_FORCE * decimal("1", SECOND)
CRAFT = decimal("1000", KILOGRAM)  # chosen: the board's report gives no mass
FILE_IMPULSES = (
    "1",
    "1",
    "1",
    "1",
)  # chosen: the report gives no count or size of the events


def scud_speed():
    """3750 miles an hour, the GAO's figure for Mach 5, in m/s: 1676.4 m/s."""
    return decimal(SCUD_MILES_PER_HOUR, DIMENSIONLESS) * decimal(MILE, METRE) / HOUR


def _patriot_evidence(scene):
    """The register's lag n x 0.1 x 2^-20 s, and the gate's shift at the GAO's Scud speed,
    beside each row of Appendix II (statements: undecided, A0.40)."""
    lost = decimal("0.1", SECOND) - scene.clock_register()[1]
    rows = []
    for hours, _, _ in GAO_TABLE:
        ticks = int(hours) * 36000
        lag = ticks * lost
        rows.append(
            (f"24-bit tenth, {hours} h", lag, PATRIOT[f"Time lost after {hours} hours"])
        )
        rows.append(
            (
                f"Gate shift at 3750 mph, {hours} h",
                lag * scud_speed(),
                PATRIOT[f"Range gate shift after {hours} hours"],
            )
        )
    return rows


def unmodelled_share():
    """The share of each impulse the navigation left out: 1 - 1/4.4482216152605."""
    return 1.0 - NEWTON_SECOND / POUND_FORCE_SECOND


TIER0_HISTORY_PRESETS = (
    from_programs(
        0,
        (
            "PATRIOT_CLOCK",
            "GALILEOS_FOLIO_107V",
            "SPEED_PROPORTIONAL_TO_DISTANCE",
        ),
    )
    + from_programs(3, ("LEIBNIZ_LIVING_FORCE",))
    + from_programs(2, ("MARS_CLIMATE_ORBITER",))
)
