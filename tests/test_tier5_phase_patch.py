"""A patch of starting states carried by each integrator's map (A5.44): its area at every
stage, beside the step's determinant derived in docs/notes/tier_notes/tier5.md, "Phase space: a
step as a map of the plane"."""

import re

import pytest

from mathematics.core import quantity
from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.core.units_oscillation import STIFFNESS
from simulation.mixins import phase_patch
from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene

MOMENTUM = KILOGRAM * METRE_PER_SECOND


def glider(method, steps=25, step="0.025"):
    """1 kg on a 100 N/m spring of zero rest length to the origin, 0.1 m out at rest: w = 10
    rad/s; the patch 0.04 m by 0.4 kg m/s, h = 0.025 s, h w = 0.25."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_integrator("velocity verlet")
    body = scene.add_body(
        "Glider", x=Vector2(decimal("0.1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND), mass=decimal("1", KILOGRAM),
    )  # fmt: skip
    scene.add_spring("Spring", body.id, decimal("100", STIFFNESS),
                     anchor=Vector2(0.0 * METRE, 0.0 * METRE), rest_length=0.0 * METRE)  # fmt: skip
    scene.show_phase_patch(body.id, decimal("0.02", METRE), decimal("0.2", MOMENTUM),
                           method=method, step=decimal(step, SECOND), steps=steps)  # fmt: skip
    return scene, body


def test_euler_grows_the_area_by_one_plus_h_squared_omega_squared_a_step():
    found = readings.phase_patch(glider("explicit euler")[0])
    assert found["linear"] and found["flags"] == []
    assert found["per_step"] == pytest.approx(1.0625, rel=1e-15)
    last = found["patches"][-1]
    assert last["ratio"] == pytest.approx(1.0625**25, rel=1e-13)  # 4.5522
    start, drift, kick, step = (s["area"] for s in found["stages"])
    assert drift == pytest.approx(start, rel=1e-13) and kick == pytest.approx(start, rel=1e-13)
    assert step == pytest.approx(1.0625 * start, rel=1e-13)


@pytest.mark.parametrize("method", ["symplectic euler", "velocity verlet"])
def test_every_shear_and_the_whole_step_keep_the_area(method):
    found = readings.phase_patch(glider(method)[0])
    start = found["patches"][0]["area"]
    for stage in found["stages"]:
        assert stage["area"] == pytest.approx(start, rel=1e-13)
    assert found["patches"][-1]["ratio"] == pytest.approx(1.0, abs=1e-13)


def test_rk4_shrinks_the_area_by_its_determinant():
    found = readings.phase_patch(glider("rk4")[0])
    theta = 0.25
    assert found["per_step"] == pytest.approx(1 - theta**6 / 72 + theta**8 / 576, rel=1e-15)
    assert 1.0 - found["patches"][-1]["ratio"] == pytest.approx(8.41054e-5, rel=1e-4)


def test_the_leapfrog_is_the_worlds_velocity_verlet_and_keeps_the_modified_energy():
    """K(1/2) D(1) K(1/2) gives x' = x + h v + h^2 a / 2 and v' = v + h (a + a') / 2, and keeps
    p^2 / 2m + k x^2 (1 - (h w)^2 / 4) / 2 exactly."""
    force = lambda x: -100.0 * x  # noqa: E731
    x, p, h = 0.1, 0.3, 0.025
    label, moved = phase_patch.stages("velocity verlet", [(x, p)], force, 1.0, h)[-1]
    assert label == "half kick"
    ((x1, p1),) = moved
    a, a1 = force(x), force(x + h * p + 0.5 * h * h * force(x))
    assert x1 == pytest.approx(x + h * p + 0.5 * h * h * a, rel=1e-15)
    assert p1 == pytest.approx(p + 0.5 * h * (a + a1), rel=1e-15)
    modified = lambda x, p: 0.5 * p * p + 50.0 * x * x * (1 - 0.0625 / 4)  # noqa: E731
    assert modified(x1, p1) == pytest.approx(modified(x, p), rel=1e-14)


def test_a_force_besides_the_springs_flags_the_patch_and_it_is_drawn_still():
    scene, body = glider("velocity verlet")
    scene.set_force(body.id, "push", Vector2(decimal("1", NEWTON), 0.0 * NEWTON))
    found = readings.phase_patch(scene)
    assert any("left out" in flag for flag in found["flags"])
    assert len(found["patches"]) == 26


def test_the_stages_shown_follow_the_scenes_clock():
    scene, _ = glider("velocity verlet")
    assert readings.phase_patch(scene)["now"] == 0
    for _ in range(60):  # 0.06 s, past two steps of 0.025 s
        scene.step()
    assert readings.phase_patch(scene)["now"] == 2
    scene.hide_phase_patch()
    assert readings.phase_patch(scene) is None


def test_a_stiffening_spring_curves_the_edges_and_the_chords_shortfall_falls_as_one_over_n_squared():
    """The leapfrog keeps the area for any force; the polygon through the edge points falls
    short of the curved patch by a strip that shrinks as the square of the spacing."""
    scene = presets.load(presets.find_preset("PHASE_PATCH_STIFFENING_SPRING"))
    found = readings.phase_patch(scene)
    assert not found["linear"] and found["per_step"] is None
    coarse = 1.0 - found["patches"][12]["ratio"]
    assert coarse == pytest.approx(1.1118e-4, rel=1e-3)
    force = phase_patch.spring_force(scene, scene.phase_patch().body, 0)
    points = phase_patch.square(0.1, 0.0, 0.02, 0.2, side=160)
    start = phase_patch.area(points)
    for _ in range(12):
        points = phase_patch.stages("velocity verlet", points, force, 1.0, 0.025)[-1][1]
    fine = 1.0 - phase_patch.area(points) / start
    assert coarse / fine == pytest.approx(16.0, rel=0.05)


SECTIONS = ("### The question", "### The calculator's answer", "### In the scene", "### Look",
            "### What it shows", "### Try", "### Build it yourself", "### Sources")  # fmt: skip
PHASE = [p for p in presets.ALL if p.key.startswith("PHASE_PATCH_")]


@pytest.mark.parametrize("preset", PHASE, ids=lambda preset: preset.key)
def test_every_phase_explainer_builds_the_same_patch(preset):
    text = preset.explainer
    positions = [text.find(section + "\n") for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions)
    assert re.search(r"^At t = [0-9.]+", text, re.MULTILINE)
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    exec(code, {"scene": by_hand, **{n: getattr(quantity, n) for n in quantity.__all__}})
    a, b = readings.phase_patch(by_hand), readings.phase_patch(presets.load(preset))
    assert a["method"] == b["method"] and a["patches"][-1]["area"] == b["patches"][-1]["area"]


def test_the_presets_read_the_areas_their_explainers_quote():
    quoted = {"PHASE_PATCH_EULER": 4.5522223642, "PHASE_PATCH_RK4": 0.999915895,
              "PHASE_PATCH_LEAPFROG": 1.0, "PHASE_PATCH_STIFFENING_SPRING": 0.99988217}  # fmt: skip
    for key, ratio in quoted.items():
        found = readings.phase_patch(presets.load(presets.find_preset(key)))
        assert found["patches"][25]["ratio"] == pytest.approx(ratio, abs=1e-8)
