"""Where the uniform field comes from, in the scene: two 1 kg balls dropped side by
side from 490 m, one in a uniform field built from the Earth's mass and radius,
the other pulled by Newton's law from an Earth body 6371 km below the ground.

The uniform ball is checked against its calculator every step and lands, its
event validated, at the calculator's 9.99021 ± 0.0029 s. Newton's ball has no
calculator; the radial fall's closed form lands it at 9.990465 s, inside the
uniform ball's calculated moment and in both windows, and at 10 s it is 2.5 cm
above the uniform ball, inside the calculator's ± 0.071 m. The World carries g's
range into the uniform ball's and G's into Newton's ball's, ± 0.033 m at 10 s
(A5.23, A5.26). A field built from the pull at the ground alone, 9.819973 ±
0.00066 m/s², leaves Newton's ball, at G's middle, 6.3 cm above its whole range.
The explainer's code builds the very same scene.
"""

import re

from engine.tier0_kinematics_scalar import quantity
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
)
from engine.tier1_vectors import vector
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation import gravity
from simulation import presets, readings
from simulation.scene import Scene

PRESET = presets.find_preset("UNIFORM_FIELD_FROM_NEWTON")
EARTH_MASS, EARTH_RADIUS = decimal("5.972e24", KILOGRAM), decimal("6371000", METRE)
RADIAL_LANDING = 9.990465  # sqrt(r0^3 / 2GM) [sqrt(x(1 - x)) + arcsin sqrt(1 - x)], x = R / r0
SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Build it yourself",
    "### Sources",
)


def bodies(scene):
    named = {o.name: o for o in scene.objects()}
    return named["Earth"], named["Ball in the uniform field"], named["Ball pulled by the Earth"]


def test_each_ball_is_in_one_field_and_newtons_ball_lands_inside_the_uniform_balls_range():
    scene = presets.load(PRESET)
    earth, uniform, newton = bodies(scene)
    assert scene.members("uniform field") == [uniform.id]
    assert scene.members("gravitation") == [earth.id, newton.id]
    g = scene.field("uniform field")["g"][1]
    assert abs(g.value + 9.819218) < 1e-6 and abs(g.radius - 0.001417) < 1e-6  # G's 3 sigma
    pull = scene.net_force(newton.id)[1]  # G M m / (R + 490 m)^2, on 1 kg
    top = gravity.surface_gravity(EARTH_MASS, EARTH_RADIUS + decimal("490", METRE))
    assert abs(pull.value + 9.818463) < 1e-6 and agrees(pull, -(top * decimal("1", KILOGRAM)))
    while scene.time.value < 5.0 - 1e-9:
        scene.step()
    at_five_uniform, at_five_newton = scene.reading(uniform.id), scene.reading(newton.id)
    assert agrees(at_five_uniform.calculator_x[1], at_five_newton.x[1])
    assert abs(at_five_newton.x[1].value - at_five_uniform.x[1].value - 0.008) < 0.001
    assert scene.run()
    assert agrees(scene.time, decimal("10", SECOND))
    [on_uniform, on_newton] = readings.event_rows(scene)
    assert on_uniform["validated"] is True and on_newton["validated"] is None
    moment = on_uniform["calculator"]
    assert abs(moment["value"] - 9.99021) < 1e-5 and abs(moment["radius"] - 0.0029) < 1e-4
    # g's range, carried through the run, widens the uniform ball's window to two steps
    for row, middle, half in ((on_uniform, 9.99, 0.01), (on_newton, 9.995, 0.005)):
        window = row["window"]
        assert abs(window["value"] - middle) < 1e-9 and abs(window["radius"] - half) < 1e-9
        assert abs(RADIAL_LANDING - window["value"]) < window["radius"]
    assert abs(RADIAL_LANDING - moment["value"]) < moment["radius"]
    end_uniform, end_newton = scene.reading(uniform.id), scene.reading(newton.id)
    assert abs(end_uniform.calculator_x[1].radius - 0.0709) < 0.001  # G's 3 sigma
    assert agrees(end_uniform.calculator_x[1], end_newton.x[1])
    assert abs(end_newton.x[1].value + 0.935763) < 1e-6
    assert abs(end_newton.x[1].radius - 0.0331) < 0.001  # G's 3 sigma, through the World
    assert abs(end_uniform.x[1].value + 0.960915) < 1e-6
    assert readings.system(scene)["energy_kept"] is True


def test_a_field_from_the_pull_at_the_ground_alone_leaves_newtons_ball_above_its_range():
    scene = presets.load(PRESET)
    earth, uniform, newton = bodies(scene)
    surface = gravity.surface_gravity(EARTH_MASS, EARTH_RADIUS)
    scene.set_gravity(Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface))
    assert scene.members("uniform field") == [uniform.id]
    assert scene.run()
    calculated, newtons = scene.reading(uniform.id).calculator_x[1], scene.reading(newton.id).x[1]
    assert abs(calculated.value + 0.998671) < 1e-6 and abs(calculated.radius - 0.033) < 0.001
    # Newton's ball at G's middle lies 6.3 cm above the whole calculated range. Its own range,
    # G's three standard uncertainties carried through the World on their own (A5.23), reaches
    # into the calculator's, which carries G's range through g.
    assert (
        newtons.value > calculated.upper and abs(newtons.value - calculated.value - 0.0629) < 1e-3
    )
    assert abs(newtons.radius - 0.0331) < 0.001 and agrees(calculated, newtons)
    on_uniform = readings.event_rows(scene)[0]
    assert on_uniform["validated"] is True and abs(on_uniform["window"]["value"] - 9.99) < 1e-9


def test_the_explainer_has_its_sections_and_its_code_builds_the_same_scene():
    text = PRESET.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions)
    assert re.search(r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE)
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    built_by_hand = Scene()
    namespace = {
        "scene": built_by_hand,
        **{name: getattr(quantity, name) for name in quantity.__all__},
        **{name: getattr(vector, name) for name in ("Vector", "Vector2", "Vector3")},
        "KILOGRAM": KILOGRAM,
    }
    exec(code, namespace)
    built_by_preset = presets.load(PRESET)
    assert readings.snapshot(built_by_hand) == readings.snapshot(built_by_preset)
    assert readings.environment(built_by_hand) == readings.environment(built_by_preset)
    assert [readings.watch_label(built_by_hand, w) for w in built_by_hand.watches()] == [
        readings.watch_label(built_by_preset, w) for w in built_by_preset.watches()
    ]
