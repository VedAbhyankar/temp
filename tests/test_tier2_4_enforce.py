"""Tiers 2 to 4: every refusal the audit's D9 lists goes through enforce, with its id (A0.49).

One table: each refusal with the assumption it enforces, its kind and its error class. Each is
called in our universe, where its message ends with the id in parentheses and its assumption_ids
is that id; and inside `lifting` with a ledger that lifts every id, where a HELD call still
raises and an INPUT call goes on. Plan: docs/plans/creative_mode.md section 5; audit:
docs/rigor/tier2_4_audit.md, sprint 1.
"""

from types import SimpleNamespace

import pytest

from engine.tier0_kinematics_scalar.enforcement import HELD, INPUT, IndeterminateError, lifting
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    DimensionError,
    Quantity,
)
from engine.tier1_vectors.vector import AxisCountError, Vector2, Vector3
from engine.tier2_dynamics import closed_form, frames, pairs
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier4_momentum import descartes, momentum
from simulation import scene as scene_module
from simulation.readings import assumptions_behind


class LiftsEverything:
    """A ledger that lifts every id for every kind but HELD."""

    def __init__(self):
        self.rows = []

    def lifts(self, assumption_id, kind):
        return kind != HELD

    def record(self, assumption_id, kind, message):
        self.rows.append((assumption_id, kind))


KG = KILOGRAM
ZERO_KG = Quantity(0.0, KG)
FORCE = Vector2(Quantity(1.0, NEWTON), Quantity(0.0, NEWTON))
LEAST = (Quantity(1e-3, METRE_PER_SECOND), Quantity(1e-3, KG))
MS = METRE_PER_SECOND


def _particle(x=None):
    return Particle(x or Vector2(Quantity(0.0, METRE), Quantity(0.0, METRE)),
                    Vector2(Quantity(0.0, MS), Quantity(0.0, MS)), Quantity(1.0, KG))  # fmt: skip


def _set_acceleration():
    _particle().a = 1


def _bodies_at_one_place():
    here = Vector2(Quantity(0.0, METRE), Quantity(0.0, METRE))
    still = Vector2(Quantity(0.0, MS), Quantity(0.0, MS))
    body = SimpleNamespace(particle=SimpleNamespace(x=here, v=still), mass=Quantity(1.0, KG))
    scene_module._descartes_after(body, body, *LEAST)


def _mm(value, radius=0.0):
    return Quantity(value, KG, radius)


# (what, call, id, kind, error class, error class under UNDECIDED or None)
CASES = [
    ("a negative resistance", lambda: closed_form.checked_resistance(Quantity(-1.0, closed_form.RESISTANCE)), "A2.3", INPUT, ValueError),
    ("a resistance past the thickest", lambda: closed_form.checked_resistance(Quantity(2e6, closed_form.RESISTANCE)), "A2.3", INPUT, ValueError),
    ("a resistance that may be zero", lambda: closed_form.checked_resistance(Quantity(0.0, closed_form.RESISTANCE, 0.5)), "A2.3", HELD, IndeterminateError),
    ("a force with no medium", lambda: closed_form.aristotle_velocity(FORCE * 1.0, Quantity(0.0, closed_form.RESISTANCE)), "A2.3", HELD, ValueError),
    ("a sign setting outside the list", lambda: closed_form.checked_signs("sideways"), "A2.2", HELD, ValueError),
    ("an anisotropy of minus one", lambda: closed_form.checked_anisotropy(Quantity(-1.0)), "A2.21", HELD, ValueError),
    ("an anisotropy below minus one", lambda: closed_form.checked_anisotropy(Quantity(-1.5)), "A2.21", INPUT, ValueError),
    ("an anisotropy of minus a half or less", lambda: closed_form.checked_anisotropy(Quantity(-0.75)), "A2.21", INPUT, ValueError),
    ("an anisotropy above one", lambda: closed_form.checked_anisotropy(Quantity(2.0)), "A2.21", INPUT, ValueError),
    ("a mass surely not positive", lambda: closed_form.checked_mass(_mm(-1.0), closed_form.POSITIVE), "A2.2", INPUT, ValueError),
    ("a mass that may be zero", lambda: closed_form.checked_mass(_mm(0.0, 0.1), "either"), "A2.2", HELD, IndeterminateError),
    ("a mass of exactly zero", lambda: closed_form.checked_mass(_mm(0.0), "either"), "A2.2", HELD, ValueError),
    ("a negative mass with no meaning", lambda: closed_form.checked_mass(_mm(-1.0), "either", "a speed needs a size"), "A2.2", HELD, ValueError),
    ("masses that sum to zero", lambda: closed_form.checked_total(_mm(0.0), "the pair"), "A2.2", HELD, ValueError),
    ("a vector that is no vector", lambda: closed_form.checked_vector(5.0, NEWTON, "a force", "A2.4"), "A2.4", HELD, TypeError),
    ("a vector of the wrong dimension", lambda: closed_form.checked_vector(FORCE, METRE, "a place", "A1.2"), "A1.2", HELD, DimensionError),
    ("a position that is no vector", lambda: _particle(5.0), "A1.2", HELD, TypeError),
    ("an acceleration set on a massive body", _set_acceleration, "A2.8", HELD, AttributeError),
    ("a force on the wrong number of axes", lambda: _particle().apply_force(Vector3(*(Quantity(0.0, NEWTON),) * 3)), "A2.4", HELD, AxisCountError),
    ("frame vectors of two dimensions", lambda: frames.seen(Vector2(Quantity(0.0, METRE), Quantity(0.0, METRE)), Vector2(Quantity(0.0, MS), Quantity(0.0, MS))), "A2.20", HELD, DimensionError),
    ("a frame reads a non-vector", lambda: frames.holds(5.0), "A1.1", HELD, TypeError),
    ("a pair reads a non-vector", lambda: pairs._checked(5.0, "a force"), "A1.1", HELD, TypeError),
    ("an empty total momentum", lambda: momentum.total_momentum([]), "A4.2", HELD, ValueError),
    ("a force acting for a negative time", lambda: momentum.impulse(Vector2(Quantity(1.0, NEWTON), Quantity(0.0, NEWTON)), Quantity(-1.0, SECOND)), "A4.2", INPUT, ValueError),
    ("bodies that are not closing", lambda: descartes.collide(_mm(1.0), Quantity(1.0, MS), _mm(1.0), Quantity(2.0, MS), *LEAST), "A4.16", HELD, descartes.NotInTheRules),
    ("a collision no rule decides", lambda: descartes.collide(_mm(1.0), Quantity(2.0, MS), _mm(2.0), Quantity(-1.0, MS), *LEAST), "A4.16", HELD, descartes.NotInTheRules),
    ("two centres at one place", _bodies_at_one_place, "A4.16", HELD, ValueError),
]  # fmt: skip


@pytest.mark.parametrize("what,call,assumption,kind,error", CASES, ids=[c[0] for c in CASES])
def test_a_refusal_ends_with_its_id_and_carries_it(what, call, assumption, kind, error):
    with pytest.raises(error) as refused:
        call()
    failure = refused.value
    if error is IndeterminateError:
        assert f"({assumption})" in str(failure) and "(A0.11)" in str(failure)
        assert failure.assumption_ids == (assumption, "A0.11")
    else:
        assert str(failure).endswith(f"({assumption})"), str(failure)
        assert failure.assumption_ids == (assumption,)
    assert assumptions_behind(failure)[0] == assumption


@pytest.mark.parametrize("what,call,assumption,kind,error", CASES, ids=[c[0] for c in CASES])
def test_inside_lifting_a_held_refusal_still_raises_and_an_input_refusal_goes_on(
    what, call, assumption, kind, error
):
    ledger = LiftsEverything()
    with lifting(ledger):
        if kind == HELD or error is IndeterminateError:
            with pytest.raises(error):
                call()
            assert ledger.rows == []
        else:
            call()  # the check is recorded and the function goes on
            assert ledger.rows and ledger.rows[0] == (assumption, INPUT)


def test_a_mass_of_either_sign_without_the_bend_is_one_input_row():
    """creative_mode.md section 3, example 1: -1 kg with signs 'positive' is the INPUT row;
    the nonzero and meaning checks hold."""
    ledger = LiftsEverything()
    with lifting(ledger):
        assert closed_form.checked_mass(_mm(-1.0), closed_form.POSITIVE).value == -1.0
    assert ledger.rows == [("A2.2", INPUT)]
