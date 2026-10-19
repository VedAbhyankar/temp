"""Robins's deduced musket-ball speed as a dataset record (rigour sprint P5, Tier 4).

The record holds 1641 feet per second, the figure Robins prints for the ball his pendulum gives,
with the international foot of 0.3048 m and the least count of a whole foot per second.
"""

from fractions import Fraction

from simulation.datasets.robins import ROBINS_1742, ROBINS_DEDUCED_SPEED


def test_robins_speed_range_encloses_1641_feet_per_second():
    exact = Fraction(1641) * Fraction("0.3048")  # m/s, exact
    value = ROBINS_DEDUCED_SPEED.value
    assert Fraction(value.lower) <= exact <= Fraction(value.upper)


def test_robins_speed_range_is_half_a_foot_per_second_either_side():
    value = ROBINS_DEDUCED_SPEED.value
    half_width = (Fraction(value.upper) - Fraction(value.lower)) / 2
    assert abs(float(half_width) - 0.1524) < 1e-6


def test_robins_speed_is_printed_without_an_uncertainty():
    assert ROBINS_DEDUCED_SPEED.sigma is None


def test_robins_source_names_the_reprint_and_its_page():
    assert "1742" in ROBINS_1742.citation and "1761" in ROBINS_1742.citation
    assert "p. 98" in ROBINS_1742.where


def test_robins_preset_ball_starts_at_the_record_speed_with_its_range():
    """The Tier 4 preset reads the ball's speed from the record, range and all (rigour sprint P5)."""
    from simulation import presets

    scene = presets.load(presets.find_preset("ROBINS_PENDULUM"))
    ball = next(body for body in scene.objects() if body.name == "Ball")
    speed = ball.particle.v[0]
    assert speed.value == ROBINS_DEDUCED_SPEED.value.value
    assert speed.lower == ROBINS_DEDUCED_SPEED.value.lower
    assert speed.upper == ROBINS_DEDUCED_SPEED.value.upper
