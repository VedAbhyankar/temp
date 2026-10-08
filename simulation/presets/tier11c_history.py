"""Tier 11c's historical presets (B11): light's speed and the grid.

Fizeau's toothed wheel of 1849, its 720 teeth and its 8633 m, the light's round trip run as two
bodies at c and the wheel as a Tier 6 body turning at his 12.6 turns a second; the Courant
blow-up of 1928 on a grid stepped past 1/sqrt(d), in a universe that bends A11.36; and
Maxwell's charging capacitor. Each build function calls the Scene's public methods and nothing
else, so its explainer can show the very same code.
"""


from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector, Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier6_rotation.units import RADIAN_PER_SECOND
from engine.tier11c_fields_that_move.unbounded import growth_per_step
from engine.tier11c_fields_that_move.units import AMPERE, VOLT_PER_METRE
from simulation import grid_loops, light_history
from simulation.datasets.light_speed import (
    FIZEAU_DISTANCE,
    FIZEAU_FIRST_ECLIPSE,
    FIZEAU_TEETH,
    LIGHT_SPEED,
)
from simulation.presets.preset import Preset

TIER = "11c"
FIZEAU_TURNS = decimal(FIZEAU_FIRST_ECLIPSE, DIMENSIONLESS)  # turns a second, as printed


def _metres(x, y):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def _speed(x, y):
    return Vector2(decimal(x, METRE_PER_SECOND), decimal(y, METRE_PER_SECOND))


def fizeaus_wheel(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0000001", SECOND))
    two_pi = decimal("6.283185307179586", DIMENSIONLESS)  # 2 pi, to the float's radius
    scene.add_rigid_body(
        "Wheel",
        x=_metres("0", "-0.05"),
        v=_speed("0", "0"),
        mass=decimal("0.2", KILOGRAM),
        shape=shapes.Disc(decimal("0.05", METRE)),
        omega=two_pi * FIZEAU_TURNS * decimal("1", RADIAN_PER_SECOND),
    )
    still = Vector2(decimal("0", METRE_PER_SECOND_SQUARED), decimal("0", METRE_PER_SECOND_SQUARED))
    going = scene.add_object("Light going", x=_metres("0", "0"), v=_speed("299792458", "0"), a=still)
    coming = scene.add_object(
        "Light coming back", x=_metres("17266", "0"), v=_speed("-299792458", "0"), a=still
    )
    scene.watch_meeting(going.id, coming.id, axis=0)
    scene.watch_position(coming.id, decimal("0", METRE), axis=0)
    scene.stop_at_time(decimal("0.00006", SECOND))


def fizeau_evidence(scene):
    """Maxwell's c beside Fizeau's figure as Maxwell quoted it (D11c.2; docs/DATA.md)."""
    found = LIGHT_SPEED.measurements["Fizeau 1849, as Maxwell quoted it"]
    return [("Maxwell: 1 / sqrt(mu0 eps0)", scene.speed_of_light, found)]


def fizeau_reading(scene):
    """(the wheel's turn when the light is back, its range; the share let back; the rate of
    the first eclipse at c, turns a second): theta = omega t over the window of the event."""
    turning = scene.turning_of(scene.objects()[0].id)
    back = scene.occurrences()[-1].window
    theta = turning["omega"] * back
    teeth = int(FIZEAU_TEETH)
    eclipse = light_history.first_eclipse_rate(
        teeth, decimal(FIZEAU_DISTANCE, METRE), scene.speed_of_light
    )
    return theta, light_history.light_let_back(theta, teeth), eclipse


def courant_blows_up(scene):
    scene.bend("A11.36", "allowed")
    scene.set_step_size(decimal("0.00000000001", SECOND))
    for name, courant in (("S = 1.1", 1.1), ("S = 0.99", 0.99)):
        scene.add_field_grid(name, cells=(200,), cell=decimal("0.01", METRE), courant=courant)
        scene.paint_field(name, "E", 1, (1.0,), 0.04, decimal("1", VOLT_PER_METRE))
        scene.release_field(name)
        scene.add_probe(f"1.5 m at {name}", name, (1.5,))
    scene.add_object(
        "Probe charge",
        x=decimal("1.5", METRE),
        v=decimal("0", METRE_PER_SECOND),
        a=decimal("0", METRE_PER_SECOND_SQUARED),
    )
    scene.stop_at_time(decimal("0.000000003", SECOND))


def courant_growth(scene):
    """{grid: (S, the growth per step 1/sqrt(d) allows or passes, the largest value now)}."""

    return {
        name: (grid.courant, growth_per_step(grid.courant, grid.axes), grid.largest())
        for name, grid in scene.moving_fields.grids.items()
    }


def the_charging_capacitor(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.0000000001", SECOND))
    scene.add_field_grid(
        "box", cells=(20, 20, 20), cell=decimal("0.01", METRE), courant=0.5,
        boundary="conducting",
    )  # fmt: skip
    for k in range(20):
        if k in (9, 10):  # the gap between the plates, 2 cm
            continue
        scene.add_field_source(
            f"wire {k}", "box", "oscillating", (0.1, 0.1, 0.005 + 0.01 * k), 2,
            decimal("0.01", AMPERE * METRE),
            angular_frequency=decimal("314159265.3589793", SECOND**-1),
        )  # fmt: skip
    scene.add_object(
        "Gap",
        x=Vector(decimal("0.1", METRE), decimal("0.1", METRE), decimal("0.1", METRE)),
        v=Vector(*(decimal("0", METRE_PER_SECOND) for _ in range(3))),
        a=Vector(*(decimal("0", METRE_PER_SECOND_SQUARED) for _ in range(3))),
    )
    scene.stop_at_time(decimal("0.000000005", SECOND))


WIRE_LOOP = (4, (10, 10), 3)  # the plane k = 4, z = 4.5 cm, round the wire, 7 cm a side
GAP_LOOP = (9, (10, 10), 3)  # the plane k = 9, z = 9.5 cm, in the gap


def capacitor_loops(scene):
    """{"wire", "gap"}: each loop's circulation of B beside Ampere's and Maxwell's laws."""
    return {
        name: grid_loops.loop_reading(scene, "box", *loop)
        for name, loop in (("wire", WIRE_LOOP), ("gap", GAP_LOOP))
    }


TIER11C_HISTORY_PRESETS = [
    Preset(
        "FIZEAUS_WHEEL",
        "Fizeau's toothed wheel, 1849",
        "Fizeau's 720 teeth and 8633 m: light out and back in 57.594 us while the wheel turns "
        "at his 12.6 turns a second, so a tooth all but covers the returning light; at c the "
        "first eclipse falls at 12.06 turns a second.",
        fizeaus_wheel,
        focus="Light coming back",
        view="plane",
        tier=TIER,
        evidence=fizeau_evidence,
    ),
    Preset(
        "THE_CHARGING_CAPACITOR",
        "Maxwell's charging capacitor",
        "A wire with a 2 cm gap in a conducting box, its current 1 A at 50 MHz: round the gap, "
        "where no current passes, B still curls, 9.31e-7 T m at 5 ns. Ampere's law asks zero "
        "there; with Maxwell's eps0 dE/dt it asks the grid's value.",
        the_charging_capacitor,
        focus="Gap",
        view="solid",
        tier=TIER,
    ),
    Preset(
        "COURANT_BLOWS_UP",
        "Past the Courant limit the grid blows up",
        "A universe that bends A11.36: one pulse on two lines, at S = 0.99 and at S = 1.1. "
        "Under the limit it runs at c; past it the two-cell wave grows 2.43 times a step out "
        "of the rounding until it swamps the field.",
        courant_blows_up,
        focus="Probe charge",
        view="horizontal",
        tier=TIER,
    ),
]

