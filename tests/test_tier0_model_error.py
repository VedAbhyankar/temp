"""The uniform field's model error near a planet's surface (P4; A0.14, A0.15; item 72).

The first omitted term of the planet's pull over a height span Δh is 2 g_R Δh / R. For the
20 m drop of BALL_DROP on the Earth it is 6.16557e-5 m/s^2 (the run's figure, with the planet
record's G M and R), against the 9.82022 m/s^2 surface pull it expands about.
"""

import pytest

from mathematics.core.quantity import METRE, Quantity, agrees
from physics.gravitation.units import EARTH_RADIUS
from simulation.mechanics.uniform_field import surface_pull, uniform_field_model_error


def test_the_earths_surface_pull_is_read_from_the_planet_record():
    g = surface_pull("earth")
    assert abs(g.value - 9.82022) < 1e-5 and g.radius < 1e-4


def test_the_drop_from_20_m_carries_its_model_error_of_6_16557e_minus_5_m_per_s_squared():
    error = uniform_field_model_error(Quantity(20.0, METRE), "earth")
    assert abs(error.value - 6.16557e-5) < 1e-9
    assert error.radius < 1e-10  # the planet record's ranges, carried


def test_the_error_is_two_g_delta_h_over_r():
    span = Quantity(20.0, METRE)
    error = uniform_field_model_error(span, "earth")
    expansion = 2.0 * surface_pull("earth").value * span.value / EARTH_RADIUS.value
    assert abs(error.value - expansion) < 1e-12


def test_a_span_reaching_the_radius_is_refused_at_its_line():
    with pytest.raises(ValueError, match="A0.14"):
        uniform_field_model_error(Quantity(EARTH_RADIUS.value, METRE), "earth")


def test_an_unknown_planet_is_refused():
    with pytest.raises(ValueError, match="no planet"):
        uniform_field_model_error(Quantity(20.0, METRE), "mars")


FALLS_ON_THE_EARTH = [
    "BALL_DROP",
    "HALVING_THE_STEP",
    "TIMES_SQUARED",
    "ODD_NUMBERS",
    "THROWN_UP",
    "LEDGE_THROW",
    "ADDED_ACCELERATION",
    "DROPPED_AND_THROWN",
    "ROCKET",
]  # every Tier 0 fall whose world is the Earth (P5; A0.14)


@pytest.mark.parametrize("key", FALLS_ON_THE_EARTH)
def test_every_fall_on_the_earth_carries_the_uniform_fields_model_error(key):
    from simulation import presets

    errors = presets.load(presets.find_preset(key)).model_errors()
    [label] = [label for label in errors if label.startswith("the uniform field")]
    error = errors[label]
    assert error.basis == "first omitted term" and error.size.value > 0.0


def test_no_fall_on_the_earth_is_given_minus_9_8_in_the_tier_0_presets():
    from pathlib import Path

    from simulation.presets.tier0 import TIER0_PRESETS

    pulled = 0
    for preset in TIER0_PRESETS:  # the programs of the family (Tier 0 is cut over)
        lines = Path(preset.program).read_text(encoding="utf-8").splitlines()
        body = [line for line in lines if line.startswith(("  acceleration ", "accelerate "))]  # ROCKET's pull is scheduled
        assert not any("-9.8 m/s^2" in line for line in body), preset.key
        pulled += any("-surface_pull(earth)" in line for line in body)
    assert pulled == 8  # one name for the Earth's pull (A0.14)


def test_the_falls_share_one_pull_so_two_bodies_fall_at_one_rate():
    from simulation import presets

    first, second = presets.load(presets.find_preset("DROPPED_AND_THROWN")).objects()
    assert first.particle.a is second.particle.a  # one object: the relative acceleration is zero
