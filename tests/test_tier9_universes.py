"""Tier 9's alternate universes: a spring whose stiffness is below zero (A9.1 bent), and a
chain whose speed of sound outruns light (A9.26 bent). Each is refused in our universe by
the check that cites its id, and runs where the scene bends it (A0.43)."""

import math

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.core.units_oscillation import LIGHT, STIFFNESS
from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene

STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)


def _block(scene, stiffness):
    """1 kg nudged 1 mm off the rest length of a 1 m spring to the origin, on the x axis."""
    block = scene.add_body("Block", x=Vector2(decimal("1.001", METRE), 0.0 * METRE), v=STILL,
                           mass=decimal("1", KILOGRAM))  # fmt: skip
    scene.add_spring("Spring", block.id, decimal(stiffness, STIFFNESS),
                     anchor=Vector2(0.0 * METRE, 0.0 * METRE), rest_length=decimal("1", METRE))  # fmt: skip
    return block


def test_a_negative_stiffness_is_refused_in_our_universe_and_runs_away_as_cosh_in_one_that_bends_a9_1():
    scene = Scene()
    scene.set_axes(2)
    with pytest.raises(ValueError, match=r"A9\.1"):
        _block(scene, "-100")
    scene.bend("A9.1", "either sign")
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_integrator("velocity verlet")
    block = _block(scene, "-100")
    scene.stop_at_time(decimal("0.5", SECOND))
    scene.run()
    # The law: x - 1 m = 1 mm cosh(lambda t), lambda = sqrt(|k|/m) = 10 per second, 74.2099 mm
    # at t = 0.5 s. Velocity Verlet on x'' = lambda^2 x from rest gives exactly
    # x_n = x_0 cosh(n theta), cosh theta = 1 + (lambda h)^2 / 2, so theta = lambda h (1 -
    # (lambda h)^2 / 24 + ...) and the run falls short of the law by at most
    # x_0 sinh(lambda t) lambda t (lambda h)^2 / 24 = 0.0742 * 5 * 1e-6 / 24 = 1.5e-8 m.
    stretch = block.particle.x[0].value - 1.0
    # Each of the 5000 steps rounds a place near 1 m by at most 1.1e-16 m, which grows by at
    # most cosh 5 = 74.2 after it: 5000 * 1.1e-16 * 74.2 = 4.1e-11 m in all.
    theta = 2.0 * math.asinh(10.0 * 1e-4 / 2.0)  # cosh theta = 1 + 2 sinh^2(theta / 2)
    assert abs(stretch - 0.001 * math.cosh(5000 * theta)) < 4.1e-11
    assert abs(stretch - 0.001 * math.cosh(5.0)) < 0.001 * math.sinh(5.0) * 5.0 * 1e-6 / 24.0 * 1.01
    with pytest.raises(ValueError, match=r"A9\.1"):
        scene.unbend("A9.1")


def test_a_chain_whose_sound_outruns_light_is_refused_in_our_universe_and_runs_in_one_that_bends_a9_26():
    def chain(scene):
        # 5 beads of 1 kg over 4 m: a = 1 m, and a sqrt(k/m) = 10 c needs k = m (10 c / a)^2.
        bead, spacing = decimal("1", KILOGRAM), decimal("1", METRE)
        stiffness = bead * (LIGHT * 10.0 / spacing) * (LIGHT * 10.0 / spacing)
        end = Vector2(decimal("4", METRE), 0.0 * METRE)
        return scene.add_chain("Rod", 5, Vector2(0.0 * METRE, 0.0 * METRE), end, bead, stiffness)

    scene = Scene()
    scene.set_axes(2)
    with pytest.raises(ValueError, match=r"A9\.26"):
        chain(scene)
    scene = Scene()
    scene.set_axes(2)
    scene.bend("A9.26", "any speed")
    ids = chain(scene)
    assert len(ids) == 5
    with pytest.raises(ValueError, match=r"A9\.26"):
        scene.unbend("A9.26")


def test_the_rod_to_the_moon_moves_its_far_end_before_light_could_reach_it():
    scene = presets.load(presets.find_preset("SOUND_FASTER_THAN_LIGHT"))
    assert scene.bends() == {"A9.26": "any speed"}
    scene.run()
    (row,) = readings.event_rows(scene)
    window = row["window"]
    # L / (10 c) = 0.128222 s; a chain of 20 beads spreads the blow, so 1 m comes a little early.
    assert 0.1 < window["value"] - window["radius"]
    assert window["value"] + window["radius"] < 0.128222 + 0.001
    assert window["value"] + window["radius"] < 384400000.0 / LIGHT.value  # before light


def test_springs_dashpots_and_contacts_read_the_bent_distance_of_a_taxicab_world():
    """A1.3 bent to manhattan reaches Tier 9's bonds (re-opening of Tier 9, 2026-12-14): a spring of rest length 0.5 m
    between ends 0.3 m and 0.4 m apart is stretched by |dx| + |dy| - 0.5 = 0.2 m (Euclid gives 0) and pulls along
    the length's gradient, the signs (1, 1); a zero-rest-length spring pulls with k |s|_1 along it and stores
    1/2 k |s|_1^2; a contact of reach 0.8 m is pressed 0.1 m (by Euclid's 0.3 m); a dashpot resists the rate of the taxicab length."""
    from mathematics.geometry.metric import MANHATTAN
    from physics.oscillation.spring import ContactSpring, Dashpot, Spring, measured
    from physics.oscillation.system import SpringSystem

    here, there = Vector2(0.0 * METRE, 0.0 * METRE), Vector2(decimal("0.3", METRE), decimal("0.4", METRE))
    length, along = measured(there - here, MANHATTAN)
    assert abs(length.value - 0.7) < 1e-15 and [c.value for c in along] == [1.0, 1.0]
    spring = Spring(decimal("100", STIFFNESS), decimal("0.5", METRE))
    assert spring.pull(here, there).magnitude().value == pytest.approx(0.0, abs=1e-12)  # Euclid's: at rest
    bent = spring.pull(here, there, MANHATTAN)
    assert [c.value for c in bent] == pytest.approx([20.0, 20.0])  # 100 N/m x 0.2 m along (1, 1)
    zero = Spring(decimal("100", STIFFNESS), 0.0 * METRE)
    assert [c.value for c in zero.pull(here, there, MANHATTAN)] == pytest.approx([70.0, 70.0])
    system = SpringSystem([decimal("1", KILOGRAM)] * 2)
    system.add_spring("Zero", zero, 0, 1)
    system.metric = MANHATTAN
    assert system.energy([here, there]).value == pytest.approx(0.5 * 100.0 * 0.7 ** 2)
    contact = ContactSpring.hooke(decimal("1000", STIFFNESS), decimal("0.8", METRE))
    assert [c.value for c in contact.pull(here, there, MANHATTAN)] == pytest.approx([-100.0, -100.0])
    assert contact.pull(here, there).magnitude().value == pytest.approx(300.0)  # Euclid's 0.5 m: pressed 0.3 m
    damper = Dashpot(decimal("2", KILOGRAM / SECOND))
    moving = Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    push = damper.pull(here, there, Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND), moving, MANHATTAN)
    assert [c.value for c in push] == pytest.approx([2.0, 2.0])  # b (dL/dt) (1, 1), dL/dt = 1 m/s
    along_axis = measured(Vector2(decimal("0.3", METRE), 0.0 * METRE), MANHATTAN)[1]
    assert [c.value for c in along_axis] == [1.0, 0.0]  # at the kink |0|: the bond pulls along its axis alone
