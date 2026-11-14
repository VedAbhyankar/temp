"""Tier 3 re-opened: mechanical energy lost to a fluid warms it at its heat capacity (A3.12,
A3.13), written before the code, and Joule's paddle-wheel of 1849 run on it."""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier3_energy import heat
from engine.tier3_energy.units import JOULE, JOULE_PER_KILOGRAM_KELVIN, KELVIN
from simulation.scene import Scene

KG_PER_SECOND = Dimension(0, -1, mass=1)


def test_a_kilojoule_into_a_kilogram_of_water_warms_it_by_heat_over_m_c():
    capacity = heat.heat_capacity(
        decimal("1", KILOGRAM), decimal("4186", JOULE_PER_KILOGRAM_KELVIN)
    )
    rise = heat.warming(decimal("4186", JOULE), capacity)
    assert rise.dimension == KELVIN
    assert rise.lower <= 1.0 <= rise.upper and rise.radius < 1e-12


def test_a_bath_refuses_a_capacity_that_is_not_surely_positive():
    with pytest.raises(ValueError, match="A3.12"):
        heat.warming(decimal("1", JOULE), decimal("0", JOULE / KELVIN))


def test_a_weight_falling_through_drag_warms_the_bath_by_the_heat_the_drag_made():
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    still = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    weight = scene.add_body("Weight", Vector2(0.0 * METRE, decimal("0.1", METRE)), still,
                            mass=decimal("1", KILOGRAM))  # fmt: skip
    scene.set_drag(weight.id, decimal("100", KG_PER_SECOND))
    with pytest.raises(ValueError, match="A3.13"):
        scene.bath_warming()
    capacity = heat.heat_capacity(decimal("0.001", KILOGRAM),
                                  decimal("4186", JOULE_PER_KILOGRAM_KELVIN))  # fmt: skip
    scene.set_heat_bath(capacity)
    scene.stop_when(scene.watch_position(weight.id, 0.0 * METRE, axis=1))
    assert scene.run()
    made = scene.spring_heat()
    rise = scene.bath_warming()
    assert rise.dimension == KELVIN
    assert abs(rise.value - made.value / capacity.value) < 1e-12
    assert 0.2 < rise.value < 0.25  # m g h less 1/2 m v^2, about 0.98 J, over 4.186 J/K


@pytest.mark.slow  # about 90 s: 52079 steps of the fall
def test_joules_paddle_stands_in_tension_with_the_rise_he_measured_and_caloric_fails():
    from simulation import presets
    from simulation.data import compare
    from simulation.presets import tier3_history

    scene = presets.load(presets.find_preset("JOULES_PADDLE"))
    assert scene.run()
    rows = tier3_history._joule_evidence(scene)
    verdicts = {theory: compare(theory, prediction, m).verdict for theory, prediction, m in rows}
    work, caloric = list(verdicts.values())
    assert work == "in tension" and caloric == "disagrees"  # the calculator: 3.14 sigma


SECTIONS = ("### The question", "### The calculator's answer", "### In the scene",
            "### Look", "### What it shows", "### Try", "### Build it yourself",
            "### Sources")  # fmt: skip


def test_each_history_explainer_has_its_sections_and_its_code_builds_the_same_scene():
    import re

    from engine.tier0_kinematics_scalar import quantity
    from simulation import presets, readings
    from simulation.presets import tier3_history

    for preset in tier3_history.TIER3_HISTORY_PRESETS:
        text = preset.explainer
        positions = [text.find(section) for section in SECTIONS]
        assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
        [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
        by_hand = Scene()
        namespace = {name: getattr(quantity, name) for name in quantity.__all__}
        namespace.update(vars(tier3_history), scene=by_hand)
        exec(code, namespace)
        assert readings.snapshot(by_hand) == readings.snapshot(presets.load(preset))


def test_a_heat_capacity_is_surely_positive():
    """Rigour sweep, docs/rigor/tier2_4_audit.md sprint 6 (D6): a mass or a specific heat
    whose range reaches zero or below is refused, naming A3.12."""
    from engine.tier0_kinematics_scalar.quantity import Quantity

    water = decimal("4186", JOULE_PER_KILOGRAM_KELVIN)
    for mass in (decimal("-1", KILOGRAM), Quantity(0.5, KILOGRAM, 1.0)):
        with pytest.raises(ValueError, match="A3.12"):
            heat.heat_capacity(mass, water)
    with pytest.raises(ValueError, match="A3.12"):
        heat.heat_capacity(decimal("1", KILOGRAM), decimal("-4186", JOULE_PER_KILOGRAM_KELVIN))
