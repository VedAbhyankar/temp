"""Tier 0: a scheduled change adds to the body's acceleration; it does not replace it.

A body set to -9.8 m/s^2 from t = 0, with +6 m/s^2 added at t = 3 s, moves at -9.8 until 3 s
and at -3.8 after: at 5 s its velocity is -37.0 m/s and its place -110.5 m, the closed form of
the two stretches. A change with an end adds only until that end: from 4 s the body is back at
-9.8 m/s^2, and at 5 s its velocity is -43.0 m/s, its place -113.5 m. Re-opening 12 of Tier 0
(A0.26) made the sum the rule.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from simulation.scene import Scene

MS = METRE_PER_SECOND
MS2 = METRE_PER_SECOND_SQUARED


def test_a_change_of_6_added_at_3_s_acts_on_top_of_minus_9_8_m_per_s2():
    scene = Scene(step_size=decimal("0.01", SECOND))
    body = scene.add_object("Body", x=0.0 * METRE, v=0.0 * MS, a=decimal("-9.8", MS2))
    scene.schedule_acceleration(body.id, decimal("3", SECOND), decimal("6", MS2))

    scene.run(limit=decimal("3", SECOND))
    reading = scene.reading(body.id)
    assert reading.a.lower <= -3.8 <= reading.a.upper  # the change lands at 3 s
    assert reading.v.lower <= -29.4 <= reading.v.upper  # -9.8 m/s^2 for 3 s
    assert reading.x.lower <= -44.1 <= reading.x.upper  # 4.9 m/s^2 · 9 s^2

    scene.run(limit=decimal("5", SECOND))
    reading = scene.reading(body.id)
    assert reading.v.lower <= -37.0 <= reading.v.upper  # -29.4 - 3.8 · 2
    assert reading.x.lower <= -110.5 <= reading.x.upper  # -44.1 - 29.4 · 2 - 1.9 · 4
    assert reading.calculator_x.lower <= -110.5 <= reading.calculator_x.upper


def test_a_change_with_an_end_adds_only_until_its_end():
    scene = Scene(step_size=decimal("0.01", SECOND))
    body = scene.add_object("Body", x=0.0 * METRE, v=0.0 * MS, a=decimal("-9.8", MS2))
    scene.schedule_acceleration(
        body.id, decimal("3", SECOND), decimal("6", MS2), until=decimal("4", SECOND)
    )

    scene.run(limit=decimal("3.5", SECOND))
    assert -3.8 - 1e-9 <= scene.acceleration_now(body.id).value <= -3.8 + 1e-9

    scene.run(limit=decimal("5", SECOND))
    reading = scene.reading(body.id)
    assert -9.8 - 1e-9 <= scene.acceleration_now(body.id).value <= -9.8 + 1e-9
    assert reading.v.lower <= -43.0 <= reading.v.upper  # -29.4 - 3.8 - 9.8
    assert reading.x.lower <= -113.5 <= reading.x.upper  # -75.4 - 33.2 - 4.9
