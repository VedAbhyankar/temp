"""Tier 5 - capture into orbit: with two bodies alone a visitor keeps its energy, angular
momentum and eccentricity vector and leaves; a verdict of bound or unbound is given only where
the energy's range proves it; a drag takes the energy to heat and binds the visitor; each
explainer's code builds its preset's scene (A5.51, A9.3)."""

import math
import re

import pytest

from mathematics.core import quantity
from mathematics.core.quantity import METRE, METRE_PER_SECOND, Quantity
from mathematics.geometry import vector
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation import units
from simulation import presets
from simulation.observables import readings
from simulation.observables.orbit_readings import e_from_identity, kepler_state
from simulation.presets.tier5_capture import TIER5_CAPTURE_PRESETS
from simulation.scene import Scene

SECTIONS = ("### The question", "### The calculator's answer", "### In the scene", "### Look",
            "### What it shows", "### Try", "### Build it yourself", "### Sources")  # fmt: skip


def _ids(scene):
    return {obj.name: obj.id for obj in scene.objects()}


@pytest.mark.parametrize("preset", TIER5_CAPTURE_PRESETS, ids=lambda p: p.key)
def test_each_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert "**" not in text and "TODO" not in text
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    namespace = {"scene": by_hand, "Vector2": Vector2, "KILOGRAM": KILOGRAM,
                 "EARTH_GM": units.EARTH_GM, "EARTH_RADIUS": units.EARTH_RADIUS,
                 "MOON_GM": units.MOON_GM, "MOON_RADIUS": units.MOON_RADIUS,
                 **{n: getattr(quantity, n) for n in quantity.__all__}}  # fmt: skip
    exec(code, namespace)
    assert readings.snapshot(by_hand) == readings.snapshot(presets.load(preset))


def test_a_flyby_keeps_its_energy_and_its_conic_and_leaves():
    # A5.51: with the two bodies alone eps, h and e hold their start within their ranges
    scene = presets.load(presets.find_preset("FLYBY_CANNOT_CAPTURE"))
    ids = _ids(scene)
    start = kepler_state(scene, ids["Earth"], ids["Visitor"])
    assert start["verdict"] == "unbound"
    assert abs(start["e"].value - 1.171477) < 1e-6
    assert abs(start["energy"].value - 739515) < 1  # J/kg: 2000^2/2 - mu/|r|
    assert quantity.agrees(e_from_identity(start), start["e"])  # |e|^2 = 1 + 2 eps h^2/mu^2
    distances = []
    for _ in range(700):  # past the nearest point, near t = 150 000 s
        scene.step()
        distances.append(kepler_state(scene, ids["Earth"], ids["Visitor"])["distance"].value)
    now = kepler_state(scene, ids["Earth"], ids["Visitor"])
    assert now["verdict"] == "unbound"
    assert quantity.agrees(now["energy"], start["energy"])
    assert quantity.agrees(now["e"], start["e"])
    assert vector.agrees(now["e_vector"], start["e_vector"])
    nearest = min(distances)
    assert abs(nearest - 4.6213e7) < 2e4  # p / (1 + e) = 46 213 km
    assert distances[-1] > distances[-2] > nearest  # leaving


def _pair(speed):
    scene = Scene()
    scene.set_axes(2)
    scene.set_gravitation(True)
    earth = scene.add_body("Earth", x=Vector2(0.0 * METRE, 0.0 * METRE),
                           v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                           gm=units.EARTH_GM)  # fmt: skip
    body = scene.add_body("Body", x=Vector2(quantity.decimal("1e7", METRE), 0.0 * METRE),
                          v=Vector2(0.0 * METRE_PER_SECOND, speed), mass=1.0 * KILOGRAM)  # fmt: skip
    return kepler_state(scene, earth.id, body.id)


def test_the_verdict_is_given_only_where_the_range_proves_it():
    # A5.51: bound where the whole range of eps is below zero, unbound at or above, else undecided
    escape = math.sqrt(2 * units.EARTH_GM.value / 1e7)
    assert _pair(Quantity(escape - 10.0, METRE_PER_SECOND))["verdict"] == "bound"
    assert _pair(Quantity(escape + 10.0, METRE_PER_SECOND))["verdict"] == "unbound"
    straddling = _pair(Quantity(escape, METRE_PER_SECOND, 1.0))
    assert straddling["verdict"] == "undecided" and straddling["a"] is None
    circle = _pair(Quantity(math.sqrt(units.EARTH_GM.value / 1e7), METRE_PER_SECOND))
    assert circle["e"].upper < 1e-6 and abs(circle["a"].value - 1e7) < 1.0


def test_a_drag_turns_the_visitors_energy_to_heat_and_binds_it():
    # A9.3: dE/dt = -b v.v; the energy lost is the heat, and eps crosses zero on the pass
    scene = presets.load(presets.find_preset("CAPTURE_BY_DRAG"))
    [visitor] = scene.objects()
    centre = Vector2(0.0 * METRE, -1.0 * units.EARTH_RADIUS)

    def eps():
        found = scene.reading(visitor.id)
        r = (found.x - centre).magnitude()
        return found.v.dot(found.v) * 0.5 - units.EARTH_GM * (1.0 / r)

    first = eps()
    for _ in range(1500):  # to t = 180 000 s
        scene.step()
    assert first.value > 7e5 and eps().upper < -6e5
    lost = (first - eps()) * (1000.0 * KILOGRAM)
    assert abs(lost.value - scene.spring_heat().value) < 1e-6 * lost.value
