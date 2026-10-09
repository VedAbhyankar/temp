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
    capacity = heat.heat_capacity(decimal("1", KILOGRAM), decimal("4186", JOULE_PER_KILOGRAM_KELVIN))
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


def test_joules_paddle_predicts_the_rise_he_measured_within_three_sigma_and_caloric_fails():
    from simulation import presets
    from simulation.data import compare
    from simulation.presets import tier3_history

    scene = presets.load(presets.find_preset("JOULES_PADDLE"))
    assert scene.run()
    rows = tier3_history._joule_evidence(scene)
    verdicts = {theory: compare(theory, prediction, m).verdict for theory, prediction, m in rows}
    work, caloric = list(verdicts.values())
    assert work in ("agrees", "in tension") and caloric == "disagrees"
