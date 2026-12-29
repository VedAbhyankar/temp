"""Tier 0: every assumption is stated, enforced in code, and checked.

Physics rests on assumptions usually left unsaid: one clock for everything, nothing
pushing in from outside, no length added to a time. Tier 0's registry writes each one
down with the code that enforces it and the test that checks it, and these tests hold
it to that. They also check what no other test covers. A particle:

- keeps no clock of its own (A0.1);
- steps from its own state alone (A0.3), to the same bits on every run (A0.4);
- is a point with a position, a velocity and an acceleration, and nothing more (A0.13, A0.14);
- is never moved by the calculator (A0.18).
"""

import ast
import inspect
from fractions import Fraction

import pytest

from registry_checks import ROOT, missing_tests, uncited_enforcers

from physics.kinematics.line_particle import Particle1D
from physics.assumptions.tier0 import ASSUMPTIONS
from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)

ENGINE_TIER0 = ROOT / "physics" / "kinematics"


def test_ids_are_unique_and_every_entry_says_something():
    ids = [assumption.id for assumption in ASSUMPTIONS]
    assert len(ids) == len(set(ids))
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")
        assert assumption.enforced_by and assumption.checked_by


def test_every_assumption_names_code_that_exists_and_cites_it_back():
    assert uncited_enforcers(ASSUMPTIONS) == []


def test_every_assumption_names_a_test_that_exists():
    assert missing_tests(ASSUMPTIONS) == []


def test_the_spec_registry_entries_in_force_at_tier_0_are_all_here():
    ids = {assumption.id for assumption in ASSUMPTIONS}
    # The spec: A0.1 first holds at Tier 0; A0.2, A0.3, A0.4 hold at every tier.
    assert {"A0.1", "A0.2", "A0.3", "A0.4"} <= ids
    # A1.1-A1.3 (a vector space, its dimension, its metric) enter at Tier 1, A5.1 at
    # Tier 5. A2.1 (mass conserved apart from energy) needs mass, which enters at Tier 2.
    assert not {"A1.1", "A1.2", "A1.3", "A5.1", "A2.1"} & ids


def test_a_particle_keeps_no_clock_of_its_own():
    # A0.1: one clock for every object means no object holds its own.
    ball = Particle1D(x=20.0 * METRE, v=0.0 * METRE_PER_SECOND, a=-9.8 * METRE_PER_SECOND_SQUARED)
    assert set(Particle1D.__slots__) == {"_x", "_v", "_a"}
    assert not any(hasattr(ball, name) for name in ("t", "time", "clock", "age"))
    # the step takes the universe's two bends, A0.17's direction and A0.2's cell (Stop 1), and no clock
    assert list(inspect.signature(Particle1D.step).parameters) == ["self", "dt", "backward", "cell"]


def test_a_particles_motion_depends_on_its_own_state_alone():
    # A0.3: stepping other particles, in any order, between its steps changes nothing.
    def ball():
        return Particle1D(
            x=20.0 * METRE, v=1.5 * METRE_PER_SECOND, a=-9.8 * METRE_PER_SECOND_SQUARED
        )

    alone, crowded = ball(), ball()
    others = [
        Particle1D(x=k * METRE, v=-k * METRE_PER_SECOND, a=k * METRE_PER_SECOND_SQUARED)
        for k in range(5)
    ]
    dt = 0.01 * SECOND
    for n in range(200):
        alone.step(dt)
        for other in others[n % 5 :] + others[: n % 5]:
            other.step(dt)
        crowded.step(dt)
    for name in ("x", "v"):
        a, b = getattr(alone, name), getattr(crowded, name)
        assert (a.value, a.radius) == (b.value, b.radius)  # bit for bit


def test_the_same_drop_run_twice_gives_identical_numbers():
    # A0.4: no randomness, no hidden state: the same start and steps, the same bits.
    def run():
        ball = Particle1D(
            x=decimal("20", METRE),
            v=0.0 * METRE_PER_SECOND,
            a=decimal("-9.8", METRE_PER_SECOND_SQUARED),
        )
        trail = []
        for _ in range(2021):
            ball.step(0.001 * SECOND)
            trail.append((ball.x.value, ball.x.radius, ball.v.value, ball.v.radius))
        return trail

    assert run() == run()


def test_a_particle_is_a_point_with_position_velocity_and_acceleration_alone():
    # A0.13: no size, no shape, no second axis; A0.14: nothing that could make
    # two bodies fall differently. A cannonball and a feather, here, are the same.
    with pytest.raises(TypeError):
        Particle1D(
            x=0.0 * METRE, v=0.0 * METRE_PER_SECOND, a=0.0 * METRE_PER_SECOND_SQUARED, mass=1.0
        )
    with pytest.raises(AttributeError):
        Particle1D(x=0.0 * METRE, v=0.0 * METRE_PER_SECOND, a=0.0 * METRE_PER_SECOND_SQUARED).y = (
            0.0
        )
    cannonball, feather = (
        Particle1D(
            x=decimal("20", METRE),
            v=0.0 * METRE_PER_SECOND,
            a=decimal("-9.8", METRE_PER_SECOND_SQUARED),
        )
        for _ in range(2)
    )
    for _ in range(1000):
        cannonball.step(0.001 * SECOND)
        feather.step(0.001 * SECOND)
    assert (cannonball.x.value, cannonball.v.value) == (feather.x.value, feather.v.value)


def test_the_calculator_never_moves_a_particle():
    # A0.18: closed_form names no particle and calls no step; the particle never consults it.
    calculator = ast.parse((ENGINE_TIER0 / "line_closed_form.py").read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(calculator) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(calculator) if isinstance(node, ast.Attribute)}
    assert "Particle1D" not in names and "step" not in attributes
    assert "closed_form" not in (ENGINE_TIER0 / "line_particle.py").read_text(encoding="utf-8")


def test_an_acceleration_changed_between_steps_holds_the_exact_motion():
    # A0.15: a rocket burns at +20 m/s^2 for 1 s, then coasts at -9.8 m/s^2. At every
    # step the exact piecewise motion lies inside the particle's ranges.
    rocket = Particle1D(
        x=0.0 * METRE, v=0.0 * METRE_PER_SECOND, a=decimal("20", METRE_PER_SECOND_SQUARED)
    )
    dt = 0.01 * SECOND
    step = Fraction(dt.value)
    exact_x, exact_v = Fraction(0), Fraction(0)
    for n in range(400):
        if n == 100:
            rocket.a = decimal("-9.8", METRE_PER_SECOND_SQUARED)
        a = Fraction(20) if n < 100 else Fraction("-9.8")
        exact_x, exact_v = exact_x + exact_v * step + a * step * step / 2, exact_v + a * step
        rocket.step(dt)
        assert abs(Fraction(rocket.x.value) - exact_x) <= Fraction(rocket.x.radius)
        assert abs(Fraction(rocket.v.value) - exact_v) <= Fraction(rocket.v.radius)


# --- creative mode, sprint C3: which assumptions can be lifted (A0.49) -------------------------

# docs/project/plans/creative_mode.md, section 2: the Tier 0 ids no mode lifts, each with what it protects
NEVER_LIFTED = (
    "A0.2", "A0.4", "A0.5", "A0.6", "A0.7", "A0.8", "A0.9", "A0.10", "A0.11", "A0.12", "A0.15",
    "A0.16", "A0.20", "A0.21", "A0.41", "A0.42", "A0.44", "A0.48", "A0.49",
)  # fmt: skip


def test_an_assumption_is_liftable_only_once_a_sprint_has_classified_it():
    by_id = {a.id: a for a in ASSUMPTIONS}
    assert all(a.liftable is False for a in ASSUMPTIONS if a.id in NEVER_LIFTED)
    for assumption_id in NEVER_LIFTED:
        assert assumption_id in by_id, assumption_id
    for a in ASSUMPTIONS:  # the slot's default keeps every unclassified id held
        assert a.liftable in (True, False)
    from physics.assumptions.tier0 import Assumption

    assert Assumption("A0.99", "t", "s", [], []).liftable is False
    assert Assumption("A0.99", "t", "s", [], [], liftable=True).liftable is True


def test_the_one_named_check_and_the_one_thread_are_assumption_a0_49():
    by_id = {a.id: a for a in ASSUMPTIONS}
    check = by_id["A0.49"]
    assert any(code.endswith("enforcement.enforce") for code in check.enforced_by)
    assert any("enforcement.lifting" in code for code in check.enforced_by)
    assert any("test_tier0_enforcement.py" in test for test in check.checked_by)
    assert any("no_module_imports_a_thread_or_process_library" in test for test in check.checked_by)
    assert "one thread" in check.statement and "regime" in check.statement
    # A0.4 keeps its sentence and gains the regime, its one state between calls
    assert "enforcement regime" in by_id["A0.4"].statement
    assert "bit for bit" in by_id["A0.4"].statement


def test_a0_2_names_both_steps_and_the_passages_table():
    """A0.2 is enforced by each stepped motion (its declared error is A0.16's or A0.45's), and the
    notes carry the table of the passages from the discrete to the continuous (discrete_to_continuous.md,
    section 1): the criterion and the model error of each."""
    from pathlib import Path

    from physics.assumptions.tier0 import ASSUMPTIONS

    [a2] = [a for a in ASSUMPTIONS if a.id == "A0.2"]
    assert any(name.endswith("Particle1D.step") for name in a2.enforced_by)
    assert any(name.endswith("RateParticle1D.step") for name in a2.enforced_by)
    notes = (Path(__file__).resolve().parents[1] / "docs" / "notes" / "tier_notes" / "tier0.md").read_text(
        encoding="utf-8"
    )
    assert "#### Passages from the discrete to the continuous" in notes
    assert "T₀ rⁿ / (1 − r)" in notes  # Zeno's tail after n steps
