"""Tier 1's family members built at Stop 1 (docs/project/stops/stop01_specs.md, section 4). Only
TWO_NORMS_AT_ONCE is registered; the build functions of the other five (T1-09 to T1-13) are drafts,
unregistered until their explainers, notes and tests are written. Each build function calls the Scene's
public methods and nothing else. Derivations: docs/notes/tier_notes/tier1.md, entries of Stop 1.
"""

from mathematics.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, Quantity, decimal
from mathematics.vector import Vector, Vector2
from physics.kinematics import curvilinear, helix as helix_module
from physics.kinematics.polygon import polygon_path
from simulation.presets.preset import Preset

ZERO = 0.0 * METRE


def two_norms_at_once(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.bend("A1.26", "manhattan")  # A1.26 bent: a velocity's length is |v_x| + |v_y|; the distance stays Euclid's (A1.3)
    a = scene.add_object(
        "A",
        x=Vector2(ZERO, ZERO),
        v=Vector2(decimal("6", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    b = scene.add_object(
        "B",
        x=Vector2(decimal("30", METRE), decimal("40", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("-8", METRE_PER_SECOND)),
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    scene.watch_position(a.id, decimal("30", METRE), axis=0)
    scene.watch_position(b.id, 0.0 * METRE, axis=1)
    scene.stop_at_time(decimal("5", SECOND))


def taxicab_circle(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.bend("A1.3", "manhattan")  # A1.3 bent: distances are the taxicab ones
    scene.bend("A1.26", "manhattan")  # A1.26 bent: a speed is |v_x| + |v_y|
    centre = Vector.zero(2, METRE)
    stone = polygon_path(centre, decimal("10", METRE), decimal("8", SECOND), 4)
    scene.add_path("Stone", stone, pole=centre)
    scene.stop_at_time(decimal("8", SECOND))


def _turning(scene, name, radius, rate):
    centre = Vector.zero(2, METRE)
    path = curvilinear.circle(centre, decimal(radius, METRE), Quantity(0.0), decimal(rate, SECOND**-1))
    scene.add_path(name, path, pole=centre)


def huygens_theorems_on_circles(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    for radius, rate in (("1", "3"), ("2", "1.5"), ("4", "0.75")):  # one speed, 3 m/s: omega = 3 / radius
        _turning(scene, f"3 m/s on radius {radius} m", radius, rate)
    for rate in ("0.5", "1", "1.5", "2"):  # one radius, 2 m: omega = speed / 2
        _turning(scene, f"2 m on speed {float(rate) * 2:g} m/s", "2", rate)
    for radius in ("1", "2", "4"):  # one period, 2 pi s: omega = 1 rad/s, speed = radius
        _turning(scene, f"period 2 pi s, radius {radius} m", radius, "1")
    _turning(scene, "Ball, radius 2 m at 3 rad/s", "2", "3")  # Theorem V's circle: speed 6 m/s
    faller = scene.add_object(
        "Faller",
        x=Vector2(decimal("5", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-18", METRE_PER_SECOND_SQUARED)),
    )
    scene.watch_velocity(faller.id, decimal("-6", METRE_PER_SECOND), axis=1)
    scene.stop_when(scene.watch_position(faller.id, decimal("-1", METRE), axis=1))


def acceleration_off_centre(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    centre = Vector.zero(2, METRE)
    rim = curvilinear.circle(
        centre, decimal("2", METRE), Quantity(0.0), 0.0 * SECOND**-1, decimal("1", SECOND**-2)
    )
    scene.add_path("Rim", rim, pole=centre)
    scene.stop_at_time(decimal("3", SECOND))


def cycloid_evolute(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    rim = curvilinear.cycloid(Vector.zero(2, METRE), decimal("1", METRE), decimal("1", SECOND**-1))
    scene.add_path("Rim", rim)
    scene.stop_at_time(decimal("3.1416", SECOND))


def handedness_sweep(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.001", SECOND))
    for rate in ("2", "-2", "4", "-4"):  # radius 0.5 m, no climb: the valves turn both ways at two rates
        valve = helix_module.helix(decimal("0.5", METRE), decimal(rate, SECOND**-1), 0.0 * METRE_PER_SECOND)
        scene.add_path(f"Valve, {rate} rad/s", valve)
    scene.stop_at_time(decimal("0.7854", SECOND))


def _preset(key, name, description, build, *, focus, view, strobe=None, shows=(), no_evidence=None):
    return Preset(key, name, description, build, focus=focus, view=view,
                  strobe=None if strobe is None else decimal(strobe, SECOND), tier=1,
                  shows=shows, no_evidence=no_evidence)  # fmt: skip


TIER1_FAMILY_PRESETS = [
    _preset("TWO_NORMS_AT_ONCE", "Two norms at once",
            "Two bodies 50 m apart closing at 10 m/s: the taxicab norm of their relative velocity reads 14 m/s, "
            "the Euclid distance falls at 10 m/s, and both are at (30, 0) m at 5 s.",
            two_norms_at_once, focus="A", view="plane", strobe="1",
            shows=("position", "velocity", "displacement"), no_evidence="a method case of geometry on the scenario's own numbers: no measured motion is modelled"),
    _preset("TAXICAB_CIRCLE", "A circle in a taxicab world",
            "A circle of radius 10 m in the taxicab metric is a diamond of circumference 80 m, four times its "
            "diameter; a body round it, kicked at its corners every 2 s, moves at 10 m/s taxicab on every side "
            "and has no acceleration between the corners.",
            taxicab_circle, focus="Stone", view="plane", strobe="0.5",
            shows=("position", "velocity", "acceleration"), no_evidence="a method case of geometry on the scenario's own numbers: no measured motion is modelled"),
    _preset("HUYGENS_THEOREMS_ON_CIRCLES", "Huygens: the fall through half the radius",
            "Eleven circles in three sweeps (a = 9, 4.5 and 2.25 m/s^2 at one speed; 0.5 to 8 m/s^2 at one "
            "radius; 1, 2 and 4 m/s^2 at one period), and a body falling 1 m: at 6 m/s and 1 m down after 1/3 s, the "
            "speed of the ball on the circle of radius 2 m at 3 rad/s, where a = 18 m/s^2.",
            huygens_theorems_on_circles, focus="Ball, radius 2 m at 3 rad/s", view="plane", strobe="0.25",
            shows=("position", "velocity", "acceleration"), no_evidence="a method case of geometry on the scenario's own numbers: no measured motion is modelled"),
    _preset("ACCELERATION_OFF_CENTRE", "A wheel spun up: the pull is not toward the centre",
            "A wheel of radius 2 m spun up from rest at 1 rad/s^2: at 3 s its acceleration is 6 degrees off the "
            "centre line, its normal part 18 m/s^2 and its tangential part 2 m/s^2.",
            acceleration_off_centre, focus="Rim", view="plane", strobe="0.25",
            shows=("position", "velocity", "acceleration", "components"), no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled"),
    _preset("CYCLOID_EVOLUTE", "The cycloid's radius of curvature",
            "The arch of a cycloid of radius 1 m: its radius of curvature is 4 sin(theta / 2) m, zero at the "
            "cusp, 2.8287 m at pi / 2, and 4 m at the top, where the centre of curvature is 2 m below the arch.",
            cycloid_evolute, focus="Rim", view="plane", strobe="0.25",
            shows=("position", "velocity", "acceleration"), no_evidence="a method case of geometry on the scenario's own numbers: no measured motion is modelled"),
    _preset("HANDEDNESS_SWEEP", "Valves on wheels turning both ways",
            "Four valves on 0.5 m wheels turning at +2, -2, +4 and -4 rad/s: the speeds are 1 and 2 m/s, the "
            "accelerations 2 and 8 m/s^2 toward the hub, and a quarter turn at 2 rad/s puts the +2 and -2 valves "
            "at +y and -y with the same x velocity.",
            handedness_sweep, focus="Valve, 2 rad/s", view="solid", strobe="0.25",
            shows=("position", "velocity", "handedness"), no_evidence="a method case of vector algebra on the scenario's own numbers: no measured motion is modelled"),
]
