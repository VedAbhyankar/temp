"""Tier 4 re-opened: a body that sheds mass, and the rocket built from it (A4.13 to A4.15).

A rocket that burns half its mass gains its exhaust speed times ln 2: the stepped gain is the
left sum of dm / m, the right sum bounds the logarithm from above, and their gap halves with
the step. A parcel keeps the momentum of body and parcel; a dropped stage keeps the momentum
and the centre of mass; a scene's rocket keeps the system's momentum with its exhaust booked.
"""

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    agrees,
    decimal,
)
from mathematics.geometry.vector import Vector2
from mathematics.geometry.vector import agrees as vectors_agree
from mathematics.core.units_dynamics import KILOGRAM
from physics.momentum import momentum, rocket
from mathematics.special.functions import log
from simulation.mixins import rockets
from simulation.scene import Scene

MS = METRE_PER_SECOND
FLOW = rocket.KILOGRAM_PER_SECOND


def kg(text):
    return decimal(text, KILOGRAM)


def velocity(x, y="0"):
    return Vector2(decimal(x, MS), decimal(y, MS))


def test_a_rocket_that_burns_half_its_mass_gains_its_exhaust_speed_times_ln_2():
    c = decimal("2000", MS)
    exhaust = Vector2(-c, 0.0 * MS)
    mass, v = kg("100"), velocity("0")
    masses = [mass]
    for _ in range(500):  # 50 kg in parcels of 0.1 kg
        mass, v = rocket.shed(mass, v, kg("0.1"), exhaust)
        masses.append(mass)
    lower, upper = rocket.log_bracket(masses)
    ln2 = log(Quantity(2.0, DIMENSIONLESS))
    assert lower.upper < ln2.lower and ln2.upper < upper.lower  # A4.13: the sums hold ln 2
    assert agrees(upper - lower, Quantity(0.001, DIMENSIONLESS))  # dm (1/m_N - 1/m_0)
    assert agrees(v.components[0], c * lower)  # the stepped gain is the left sum


def test_one_parcel_keeps_the_momentum_of_body_and_parcel():
    m, v, dm = kg("10"), velocity("3", "1"), kg("0.5")
    u = velocity("-200", "0")
    rest, after = rocket.shed(m, v, dm, u)
    before = momentum.of(m, v)
    total = momentum.of(rest, after) + momentum.of(dm, after + u)
    assert vectors_agree(before, total)
    with pytest.raises(ValueError, match="A4.13"):
        rocket.shed(m, v, kg("10"), u)
    with pytest.raises(ValueError, match="A4.13"):
        rocket.thrust(decimal("-1", FLOW), u)


def test_a_dropped_stage_leaves_momentum_and_centre_of_mass_unchanged():
    m, v = kg("1000"), velocity("120", "40")
    (rest, v_rest), (stage, v_stage) = rocket.dropped(m, v, kg("300"))
    assert vectors_agree(momentum.of(m, v), momentum.of(rest, v_rest) + momentum.of(stage, v_stage))
    assert agrees(rest + stage, m)  # one place: the centre of mass stays where the body was
    with pytest.raises(ValueError, match="A4.14"):
        rocket.dropped(m, v, kg("1000"))


def _one_stage(step):
    scene = Scene(axes=2)
    scene.set_step_size(decimal(step, SECOND))
    body = scene.add_rocket(
        "Rocket",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=velocity("0"),
        payload=kg("40"),
        direction=Vector2(decimal("1", DIMENSIONLESS), 0.0 * DIMENSIONLESS),
    )
    scene.add_stage(body.id, kg("10"), kg("50"), decimal("10", FLOW), decimal("2000", MS))
    scene.stop_at_time(decimal("1", SECOND))
    return scene, body


def test_a_rockets_stepped_gain_closes_on_tsiolkovskys_as_the_step_shrinks():
    gaps = []
    for step in ("0.02", "0.01"):
        scene, body = _one_stage(step)
        scene.run()
        held = scene.rocket(body.id)
        stepped, continuous, (lower, upper) = rockets.speed_gain(held)
        assert lower.lower <= continuous.upper and continuous.lower <= upper.upper  # A4.13
        assert agrees(scene.get_object(body.id).particle.v.components[0], stepped)
        assert agrees(scene.get_object(body.id).mass, kg("90"))
        gaps.append((upper - lower).value)
    assert gaps[1] == pytest.approx(gaps[0] / 2, rel=1e-3)  # the gap is first order in h


def test_a_mass_changes_during_a_run_only_by_an_engine():
    scene, body = _one_stage("0.05")
    scene.step()
    with pytest.raises(ValueError, match="A4.15"):
        scene.set_mass(body.id, kg("1"))
    with pytest.raises(ValueError, match="A4.15"):
        scene.add_stage(body.id, kg("1"), kg("1"), decimal("1", FLOW), decimal("1", MS))
    scene.reset()
    assert agrees(scene.get_object(body.id).mass, kg("100"))


def test_two_stages_drop_their_dry_masses_and_keep_the_systems_momentum():
    scene = Scene(axes=2)
    scene.set_step_size(decimal("0.05", SECOND))
    body = scene.add_rocket(
        "Rocket",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=velocity("0"),
        payload=kg("10"),
        direction=Vector2(0.0 * DIMENSIONLESS, decimal("1", DIMENSIONLESS)),
    )
    scene.add_stage(body.id, kg("20"), kg("60"), decimal("30", FLOW), decimal("1000", MS))
    scene.add_stage(body.id, kg("2"), kg("8"), decimal("4", FLOW), decimal("1000", MS))
    scene.stop_at_time(decimal("5", SECOND))
    scene.run()
    held = scene.rocket(body.id)
    assert [m.value for _, m, _, _ in held.drops] == [20.0, 2.0]
    assert agrees(scene.get_object(body.id).mass, kg("10"))
    assert "momentum" not in scene.law_breaks()  # A4.13, A4.14: exhaust and stages booked
    assert scene.laws()["momentum"][0]


def test_the_logarithms_bracket_takes_positive_masses_only():
    """Rigour sweep, docs/notes/rigor/archive/tier2_4_audit.md sprint 5 (D5): (2 kg, -1 kg) and a last
    mass whose range reaches zero are refused, naming A4.13 and A2.2; (2 kg, 1 kg) still
    holds ln 2."""
    with pytest.raises(ValueError, match="A4.13, A2.2"):
        rocket.log_bracket([decimal("2", KILOGRAM), decimal("-1", KILOGRAM)])
    with pytest.raises(ValueError, match="A4.13"):
        rocket.log_bracket([decimal("2", KILOGRAM), Quantity(0.5, KILOGRAM, 0.6)])
    lower, upper = rocket.log_bracket([decimal("2", KILOGRAM), decimal("1", KILOGRAM)])
    assert lower.lower <= 0.6931471805599453 <= upper.upper


def test_the_bracket_terms_hold_each_mass_once_and_its_lower_term_is_narrower():
    """Sprint 11 (G4, A4.13): for (2 ± 0.01 kg, 1 ± 0.01 kg) the lower term 1 - m1/m0 has width
    about 0.0150 (on main, drop/before, 0.0250, with m0 taken twice); the bracket still holds
    ln 2 = 0.69314718055994530942 (exact to 60 digits). Proof: docs/notes/rigor/archive/tier2_4_audit.md
    section 4.5."""
    masses = [Quantity(2.0, KILOGRAM, 0.01), Quantity(1.0, KILOGRAM, 0.01)]
    lower, upper = rocket.log_bracket(masses)
    assert upper.upper - lower.lower < 0.5428
    assert lower.upper - lower.lower < 0.0200
    assert lower.lower <= 0.6931471805599453 <= upper.upper
