"""Tier 11c's presets: fields that move.

A sheet of current switched on, its field reaching a sheet 1 m away exactly when light
can; a bump of B painted on a plane, a ring of E made round it by Ampere-Maxwell's law and
a ring of B outside that by Faraday's; a flash on a plane that leaves a wake; a line
antenna radiating at 100 MHz; and a universe whose light crawls at 10 m/s. Each build
function calls the Scene's public methods and nothing else, so its explainer can show the
very same code. Each scene holds one body where the field is read, a charge that the field
would push, held still.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector
from engine.tier11c_fields_that_move.retarded import LIGHT, Rest, Starting, Uniform
from engine.tier11c_fields_that_move.units import AMPERE, COULOMB, VOLT_PER_METRE
from simulation.datasets.light_speed import LIGHT_SPEED, across_the_orbit
from simulation.presets.preset import Preset

TIER = "11c"


def _still(scene, name, *place):
    """A body held where the field is read: it marks the place and moves with nothing."""
    zero_v, zero_a = decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND_SQUARED)
    if len(place) == 1:
        return scene.add_object(name, x=decimal(place[0], METRE), v=zero_v, a=zero_a)
    return scene.add_object(
        name,
        x=Vector(*(decimal(p, METRE) for p in place)),
        v=Vector(*(zero_v for _ in place)),
        a=Vector(*(zero_a for _ in place)),
    )


def sheets_in_one_dimension(scene):
    scene.set_step_size(decimal("0.0000000001", SECOND))
    scene.add_field_grid(
        "line",
        cells=(1024,),
        cell=decimal("0.0078125", METRE),
        courant=1.0,
        origin=(decimal("-4.00390625", METRE),),
    )
    scene.add_field_source("sheet", "line", "switched", (0.0,), 1, decimal("1", AMPERE / METRE))
    scene.add_probe("far sheet", "line", (1.0,))
    _still(scene, "Far sheet", "1")
    scene.stop_at_time(decimal("0.000000005", SECOND))


def speed_of_light_evidence(scene):
    """Maxwell's 1/sqrt(mu0 eps0), the scene's c (exact in our universe, a what if's when
    bent), beside every measurement of light's speed and the bench's ratio of units: in vacuum
    c, across the Earth's orbit 2 au / c (D11c.1 to D11c.5, D11c.7; docs/DATA.md). LIGHT_SPEED
    holds speeds alone; the apparatus beside them is LIGHT_SPEED_APPARATUS, which is no evidence.
    Foucault's 1862 figure is the speed in space (C. R. 55, p. 501 and p. 796), so it meets c
    itself (re-opened for Tier 11d's reading of his pages)."""
    c = scene.speed_of_light
    rows = []
    for measurement in LIGHT_SPEED.measurements.values():
        if measurement.label.startswith("Rømer"):
            rows.append(("Maxwell: 2 au / c", across_the_orbit(c), measurement))
        else:
            rows.append(("Maxwell: 1 / sqrt(mu0 eps0)", c, measurement))
    return rows


def paint_b_watch_e(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.00000000005", SECOND))
    scene.add_field_grid(
        "plane", cells=(60, 60), cell=decimal("0.01", METRE), boundary="conducting"
    )
    scene.paint_field("plane", "B", 2, (0.3, 0.3), 0.03, decimal("1", VOLT_PER_METRE))
    scene.add_probe("probe", "plane", (0.45, 0.3))
    _still(scene, "Probe charge", "0.45", "0.3")
    scene.stop_at_time(decimal("0.000000001", SECOND))


def flash_in_flatland(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.00000000005", SECOND))
    scene.add_field_grid(
        "plane", cells=(80, 80), cell=decimal("0.01", METRE), polarization="across"
    )
    scene.paint_field("plane", "E", 2, (0.4, 0.4), 0.02, decimal("1", VOLT_PER_METRE))
    scene.release_field("plane")
    scene.add_probe("probe", "plane", (0.6, 0.4))
    _still(scene, "Probe charge", "0.6", "0.4")
    scene.stop_at_time(decimal("0.0000000012", SECOND))


def radio_antenna_radiates(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0000000005", SECOND))
    scene.add_field_grid(
        "plane",
        cells=(140, 140),
        cell=decimal("0.06", METRE),
        polarization="across",
        boundary="absorbing",
        origin=(decimal("-4.2", METRE), decimal("-4.2", METRE)),
    )
    scene.add_field_source(
        "antenna", "plane", "oscillating", (0.0, 0.0), 2, decimal("1", AMPERE),
        angular_frequency=decimal("628318530.7179586", SECOND**-1), phase=1.5707963267948966,
    )  # fmt: skip
    scene.add_probe("2 m away", "plane", (2.0, 0.0))
    _still(scene, "Probe charge", "2", "0")
    scene.stop_at_time(decimal("0.00000004", SECOND))


def slow_light_universe(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_speed_of_light(decimal("10", METRE_PER_SECOND))
    scene.add_field_grid(
        "line", cells=(400,), cell=decimal("0.05", METRE), origin=(decimal("-10.025", METRE),)
    )
    scene.add_field_source("sheet", "line", "switched", (0.0,), 1, decimal("1", AMPERE / METRE))
    scene.add_probe("5 m away", "line", (5.0,))
    _still(scene, "Charge 5 m away", "5")
    scene.stop_at_time(decimal("1", SECOND))


def third_law_fails_and_the_field_pays(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0000000001", SECOND))
    scene.set_field_formulation("retarded")
    half_c = 0.5 * LIGHT  # m/s
    scene.add_driven_charge(
        "one", decimal("0.000001", COULOMB), Uniform((-1.0, 0.0, 0.0), (half_c, 0.0, 0.0))
    )
    scene.add_driven_charge(
        "two", decimal("0.000001", COULOMB), Uniform((0.0, 0.0, 0.0), (0.0, half_c, 0.0))
    )
    v = decimal("149896229", METRE_PER_SECOND)  # c / 2, exactly
    zero_v, zero_a = decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND_SQUARED)
    scene.add_object(
        "Charge one",
        x=Vector(decimal("-1", METRE), decimal("0", METRE)),
        v=Vector(v, zero_v),
        a=Vector(zero_a, zero_a),
    )
    scene.add_object(
        "Charge two",
        x=Vector(decimal("0", METRE), decimal("0", METRE)),
        v=Vector(zero_v, v),
        a=Vector(zero_a, zero_a),
    )
    scene.stop_at_time(decimal("0.000000001", SECOND))


def without_displacement_current(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0000000001", SECOND))
    scene.bend("A11.33", "no displacement current")
    one_nC = decimal("0.000000001", COULOMB)
    scene.add_driven_charge(
        "mover", one_nC, Starting((0.0, 0.0, 0.0), (0.0, 0.1 * LIGHT, 0.0), 1e-9)
    )
    scene.add_driven_charge("watcher", one_nC, Rest((1.0, 0.0, 0.0)))
    _still(scene, "Watcher", "1", "0")
    scene.stop_at_time(decimal("0.000000001", SECOND))


TIER11C_PRESETS = [
    Preset(
        "SHEETS_IN_ONE_DIMENSION",
        "A sheet's field reaches 1 m away at 3.33564 ns",
        "A sheet of current switched on at t = 0 on a line at S = 1: nothing 1 m away until "
        "1 m / c, then -K / (2 eps0 c) = -188.365 V/m, exact on every node.",
        sheets_in_one_dimension,
        focus="Far sheet",
        view="horizontal",
        tier=TIER,
        evidence=speed_of_light_evidence,
    ),
    Preset(
        "PAINT_B_WATCH_E",
        "Paint B, watch E",
        "A bump of B painted on a plane: Ampere-Maxwell's half-step makes a ring of E round "
        "it, Faraday's a ring of B outside that, and the rings spread at c.",
        paint_b_watch_e,
        focus="Probe charge",
        view="plane",
        tier=TIER,
    ),
    Preset(
        "FLASH_IN_FLATLAND",
        "A flash in Flatland leaves a wake",
        "A flash of E released on a plane: behind its front the field never quite returns "
        "to zero, falling as 1 / sqrt(t^2 - r^2 / c^2); in space a flash leaves nothing.",
        flash_in_flatland,
        focus="Probe charge",
        view="plane",
        tier=TIER,
    ),
    Preset(
        "RADIO_ANTENNA_RADIATES",
        "A line antenna radiates at 100 MHz",
        "A current of 1 A oscillating at 100 MHz along a line across the plane: a wave of "
        "wavelength 2.998 m leaves it at c and is drunk by the absorbing edge.",
        radio_antenna_radiates,
        focus="Probe charge",
        view="plane",
        tier=TIER,
    ),
    Preset(
        "SLOW_LIGHT_UNIVERSE",
        "What if light crawled at 10 m/s",
        "A what if: light at 10 m/s. A sheet switched on at t = 0 is felt 5 m away at 0.5 s, "
        "the delay seen at human scale.",
        slow_light_universe,
        focus="Charge 5 m away",
        view="horizontal",
        tier=TIER,
    ),
    Preset(
        "THIRD_LAW_FAILS_AND_THE_FIELD_PAYS",
        "The third law fails and the field pays",
        "Two 1 uC charges driven at c/2 at right angles, 1 m apart: the forces on them do not "
        "cancel, and the field's momentum changes at minus their sum, its rate estimated by "
        "refinement with no proven range.",
        third_law_fails_and_the_field_pays,
        focus="Charge two",
        view="plane",
        tier=TIER,
    ),
    Preset(
        "WITHOUT_DISPLACEMENT_CURRENT",
        "What if Maxwell had not added his current",
        "A what if: Ampere's law without eps0 dE/dt. A charge 1 m away starts to move, and "
        "the watcher feels it at once, 2.3 ns before light could have told it.",
        without_displacement_current,
        focus="Watcher",
        view="plane",
        tier=TIER,
    ),
]
