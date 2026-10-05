"""Tier 0 - every assumption is stated, enforced in code, and checked.

Physics rests on assumptions usually left unsaid: that time is one clock for
everything, that nothing outside the system pushes in, that a length is never
added to a time, that the computer rounds the way the error bounds assume.
Tier 0 writes each one down in engine/tier0_kinematics_scalar/assumptions.py,
names the code that enforces it and the test that checks it, and the enforcing
code cites the assumption back by its id. These tests hold the registry to
that: an entry that names missing code, a missing test, or code that does not
cite it fails the build.

They also check the assumptions that have no other test: a particle keeps no
clock of its own (A4); its next state comes from its own state and the time
step alone (A7); the same run gives the same numbers, bit for bit (A8); a
particle is a point with a position, a velocity and an acceleration and nothing
else, so two bodies dropped together fall together whatever they are (T0.9,
T0.10); and the calculator never moves a particle (T0.14).
"""

import ast
import importlib
import inspect
from fractions import Fraction
from pathlib import Path

import pytest

from engine.tier0_kinematics_scalar import Particle1D
from engine.tier0_kinematics_scalar.assumptions import ASSUMPTIONS
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)

ROOT = Path(__file__).resolve().parents[1]
ENGINE_TIER0 = ROOT / "engine" / "tier0_kinematics_scalar"


def resolve(dotted):
    """The object a dotted name names: the longest importable module prefix,
    then attributes."""
    parts = dotted.split(".")
    for cut in range(len(parts), 0, -1):
        try:
            found = importlib.import_module(".".join(parts[:cut]))
        except ModuleNotFoundError:
            continue
        for attribute in parts[cut:]:
            found = getattr(found, attribute)
        return found
    raise ModuleNotFoundError(dotted)


def test_ids_are_unique_and_every_entry_says_something():
    ids = [assumption.id for assumption in ASSUMPTIONS]
    assert len(ids) == len(set(ids))
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")
        assert assumption.enforced_by and assumption.checked_by


def test_every_assumption_names_code_that_exists_and_cites_it_back():
    for assumption in ASSUMPTIONS:
        for dotted in assumption.enforced_by:
            source = inspect.getsource(resolve(dotted))
            assert assumption.id in source, f"{dotted} enforces {assumption.id} without citing it"


def test_every_assumption_names_a_test_that_exists():
    for assumption in ASSUMPTIONS:
        for reference in assumption.checked_by:
            path, _, name = reference.partition("::")
            tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
            defined = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
            assert name in defined, f"{assumption.id} names a missing test {reference}"


def test_the_spec_registry_entries_in_force_at_tier_0_are_all_here():
    ids = {assumption.id for assumption in ASSUMPTIONS}
    # The spec: A4 first holds at Tier 0; A6, A7, A8 hold at every tier.
    assert {"A4", "A6", "A7", "A8"} <= ids
    # A1-A3 (a vector space, its dimension, its metric) enter at Tier 1, A5 at
    # Tier 5. A9 (mass conserved apart from energy) needs mass, which enters at Tier 2.
    assert not {"A1", "A2", "A3", "A5", "A9"} & ids


def test_a_particle_keeps_no_clock_of_its_own():
    # A4: one clock for every object means no object holds its own.
    ball = Particle1D(x=20.0 * METRE, v=0.0 * METRE_PER_SECOND, a=-9.8 * METRE_PER_SECOND_SQUARED)
    assert set(Particle1D.__slots__) == {"_x", "_v", "_a"}
    assert not any(hasattr(ball, name) for name in ("t", "time", "clock", "age"))
    assert list(inspect.signature(Particle1D.step).parameters) == ["self", "dt"]


def test_a_particles_motion_depends_on_its_own_state_alone():
    # A7: stepping other particles, in any order, between its steps changes nothing.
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
    # A8: no randomness, no hidden state: the same start and steps, the same bits.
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
    # T0.9: no size, no shape, no second axis; T0.10: nothing that could make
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
    # T0.14: closed_form names no particle and calls no step; the particle never consults it.
    calculator = ast.parse((ENGINE_TIER0 / "closed_form.py").read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(calculator) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(calculator) if isinstance(node, ast.Attribute)}
    assert "Particle1D" not in names and "step" not in attributes
    assert "closed_form" not in (ENGINE_TIER0 / "particle.py").read_text(encoding="utf-8")


def test_an_acceleration_changed_between_steps_holds_the_exact_motion():
    # T0.11: a rocket burns at +20 m/s^2 for 1 s, then coasts at -9.8 m/s^2. At
    # every step the exact piecewise motion, in rationals, lies inside the
    # particle's ranges: Euler's bound holds step by step whatever a was then.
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
