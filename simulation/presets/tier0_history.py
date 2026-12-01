"""History's examples of numbers and small mechanics, each with the figures its source gives.

The Patriot's clock at Dhahran, Galileo's folio 107v, Sagredo's rule of a speed in proportion to the distance
fallen, and Leibniz's two bodies of 1686. Each build function calls the Scene's public methods only.
Derivation and sources: docs/notes/tier_notes/tier0.md, "Methods and proofs", `tier0_history.py`.
"""

from mathematics.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from physics.kinematics.rate_law import PER_SECOND
from mathematics.vector import Vector2
from mathematics.units_dynamics import KILOGRAM, NEWTON
from simulation.datasets.galileo import (
    DISTANCES_107V,
    GALILEO,
    PUNTO,
    TEMPO,
    TIMES_107V,
    folio_107v_acceleration,
)
from simulation.datasets.mars_climate_orbiter import MARS_CLIMATE_ORBITER
from simulation.datasets.timed_falls import TIMED_FALLS
from simulation.datasets.patriot import GAO_TABLE, MILE, PATRIOT, SCUD_MILES_PER_HOUR
from simulation.presets.preset import Preset

HOUR = decimal("3600", SECOND)
POUND = decimal("0.45359237", KILOGRAM)  # exact by definition (1959)
FOOT = decimal("0.3048", METRE)  # exact by definition (1959)
STANDARD_GRAVITY = decimal("9.80665", METRE_PER_SECOND_SQUARED)  # exact by definition (1901)
POUND_FORCE = POUND * STANDARD_GRAVITY  # 4.4482216152605 N, exact by definition
NEWTON_SECOND = decimal("1", NEWTON * SECOND)
POUND_FORCE_SECOND = POUND_FORCE * decimal("1", SECOND)
CRAFT = decimal("1000", KILOGRAM)  # chosen: the board's report gives no mass
FILE_IMPULSES = ("1", "1", "1", "1")  # chosen: the report gives no count or size of the events


def scud_speed():
    """3750 miles an hour, the GAO's figure for Mach 5, in m/s: 1676.4 m/s."""
    return decimal(SCUD_MILES_PER_HOUR, DIMENSIONLESS) * decimal(MILE, METRE) / HOUR


def patriot_clock(scene):
    scene.set_step_size(decimal("360", SECOND))
    scene.set_clock_register(decimal("0.1", SECOND), 23)
    speed = scud_speed()
    scene.add_object("Scud", x=0.0 * METRE, v=speed, a=0.0 * METRE_PER_SECOND_SQUARED)
    held = scene.clock_register()[1] / decimal("0.1", SECOND)
    scene.add_object(
        "Range gate", x=0.0 * METRE, v=speed * held, a=0.0 * METRE_PER_SECOND_SQUARED
    )
    scene.stop_at_time(decimal("100", DIMENSIONLESS) * HOUR)


def _patriot_evidence(scene):
    """The register's lag n x 0.1 x 2^-20 s, and the gate's shift at the GAO's Scud speed,
    beside each row of Appendix II (statements: undecided, A0.40)."""
    lost = decimal("0.1", SECOND) - scene.clock_register()[1]
    rows = []
    for hours, _, _ in GAO_TABLE:
        ticks = int(hours) * 36000
        lag = ticks * lost
        rows.append((f"24-bit tenth, {hours} h", lag, PATRIOT[f"Time lost after {hours} hours"]))
        rows.append(
            (
                f"Gate shift at 3750 mph, {hours} h",
                lag * scud_speed(),
                PATRIOT[f"Range gate shift after {hours} hours"],
            )
        )
    return rows


def galileos_folio_107v(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    k = folio_107v_acceleration() * PUNTO / (TEMPO * TEMPO)
    ball = scene.add_object("Ball", x=0.0 * METRE, v=0.0 * METRE_PER_SECOND, a=k)
    for distance in DISTANCES_107V:
        scene.watch_position(ball.id, decimal(distance, DIMENSIONLESS) * PUNTO)
    scene.stop_at_time(decimal("8", DIMENSIONLESS) * TEMPO)


def _folio_107v_evidence(scene):
    """Each of the folio's eight distances beside 1/2 k n^2 punti, k fitted to all eight; and
    the power of the time beside the law of squares and a uniform speed (A0.40)."""
    k = folio_107v_acceleration()
    rows = [
        (
            f"d = k n^2 / 2, n = {n}",
            0.5 * k * int(n) ** 2,
            GALILEO[f"Folio 107v, distance in time {n}"],
        )
        for n in TIMES_107V
    ]
    power = GALILEO["Folio 107v, the power of the time"]
    rows.append(("Uniform acceleration: d as n^2", decimal("2", DIMENSIONLESS), power))
    rows.append(("Uniform speed: d as n^1", decimal("1", DIMENSIONLESS), power))
    return rows


def speed_proportional_to_distance(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    rate = decimal("1", PER_SECOND)
    scene.add_rate_object("Sagredo's ball, from rest", x=0.0 * METRE, rate=rate)
    scene.add_rate_object("Sagredo's ball, nudged 1 mm", x=decimal("0.001", METRE), rate=rate)
    scene.add_object(
        "Galileo's ball", x=0.0 * METRE, v=0.0 * METRE_PER_SECOND, a=decimal("1", METRE_PER_SECOND_SQUARED)
    )
    scene.stop_at_time(decimal("3", SECOND))


def leibniz_living_force(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_planet("earth")
    zero = 0.0 * METRE_PER_SECOND
    light = scene.add_body(
        "A: one pound from four feet",
        x=Vector2(0.0 * METRE, decimal("4", DIMENSIONLESS) * FOOT),
        v=Vector2(zero, zero),
        mass=POUND,
    )
    heavy = scene.add_body(
        "B: four pounds from one foot",
        x=Vector2(decimal("0.5", METRE), FOOT),
        v=Vector2(zero, zero),
        mass=decimal("4", DIMENSIONLESS) * POUND,
    )
    scene.watch_position(heavy.id, 0.0 * METRE, axis=1)
    scene.stop_when(scene.watch_position(light.id, 0.0 * METRE, axis=1))


def mars_climate_orbiter(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    zero = 0.0 * METRE_PER_SECOND
    for name, unit, y in (
        ("As flown: the file's figures in lbf s", POUND_FORCE_SECOND, "0"),
        ("As navigated: the same figures read as N s", NEWTON_SECOND, "-1"),
    ):
        craft = scene.add_body(
            name, x=Vector2(0.0 * METRE, decimal(y, METRE)), v=Vector2(zero, zero), mass=CRAFT
        )
        for n, figure in enumerate(FILE_IMPULSES):
            start = decimal(str(2 * n + 1), SECOND)
            thrust = decimal(figure, DIMENSIONLESS) * unit / decimal("1", SECOND)
            scene.schedule_force(craft.id, start, "thrusters", Vector2(thrust, 0.0 * NEWTON))
            scene.schedule_force(craft.id, start + decimal("1", SECOND), "thrusters", None)
    scene.stop_at_time(decimal("10", SECOND))


def unmodelled_share():
    """The share of each impulse the navigation left out: 1 - 1/4.4482216152605."""
    return 1.0 - NEWTON_SECOND / POUND_FORCE_SECOND


def _living_force_evidence(scene):
    """'s Gravesande's balls in clay (Physices elementa mathematica, 1742, p. 244): the power of the
    speed in the effect m v^n, beside Leibniz's living force m v^2 and the quantity of motion m v of
    Descartes and the Newtonians (A0.40)."""
    power = TIMED_FALLS["'s Gravesande 1742, the power of the speed in the effect m v^n"]
    return [
        ("Living force: the effect as m v^2", decimal("2", DIMENSIONLESS), power),
        ("Quantity of motion: the effect as m v", decimal("1", DIMENSIONLESS), power),
    ]


def _mco_evidence(scene):
    """The exact scale of a pound-force second beside the board's printed 4.45 (A0.40)."""
    return [
        (
            "1 lbf s / 1 N s, exact",
            POUND_FORCE_SECOND / NEWTON_SECOND,
            MARS_CLIMATE_ORBITER["Factor the impulses were low"],
        )
    ]


TIER0_HISTORY_PRESETS = [
    Preset(
        "PATRIOT_CLOCK",
        "The Patriot's clock at Dhahran",
        "A tenth of a second held in 23 binary places loses 0.1 x 2^-20 s a tick: 0.3433 s "
        "after 100 hours, every row of the GAO's table to the digit printed; a Scud at "
        "3750 mph moves 575.5 m in that time.",
        patriot_clock,
        focus="Range gate",
        view="horizontal",
        evidence=_patriot_evidence,
    ),
    Preset(
        "GALILEOS_FOLIO_107V",
        "Galileo's folio 107v, in punti",
        "A ball rolls down Galileo's groove for eight beats of 0.55 s at 65.94 punti per beat "
        "squared, fitted to the folio: it passes 32, 130, ..., 2104 punti near the ends of "
        "the eight beats.",
        galileos_folio_107v,
        focus="Ball",
        view="horizontal",
        strobe=TEMPO,
        evidence=_folio_107v_evidence,
    ),
    Preset(
        "SPEED_PROPORTIONAL_TO_DISTANCE",
        "A speed in proportion to the distance",
        "Sagredo's rule v = k x: a ball let go from rest never moves, a ball nudged 1 mm "
        "grows as e^(k t), and a ball under Galileo's constant acceleration falls.",
        speed_proportional_to_distance,
        focus="Sagredo's ball, from rest",
        view="horizontal",
        no_evidence="a claim argued in the dialogue and tested by its consequence (a ball let go from rest never moves); no measurement of it is held or was made",
    ),
    Preset(
        "LEIBNIZ_LIVING_FORCE",
        "Leibniz's living force",
        "One pound fallen four feet and four pounds fallen one foot, in the Earth's pull: "
        "their m v stand as 1 : 2, their m v^2 are equal.",
        leibniz_living_force,
        focus="A: one pound from four feet",
        view="plane",
        tier=3,
        evidence=_living_force_evidence,
    ),
    Preset(
        "MARS_CLIMATE_ORBITER",
        "Mars Climate Orbiter: pounds read as newtons",
        "Thruster impulses written in lbf s and read as N s pass every dimension check, since "
        "both are impulses: the craft as navigated gains 1/4.448 of the velocity the craft as "
        "flown gains.",
        mars_climate_orbiter,
        focus="As flown: the file's figures in lbf s",
        view="plane",
        tier=2,
        evidence=_mco_evidence,
    ),
]
