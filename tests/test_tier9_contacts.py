"""Tier 9's contact springs: a push between bodies that touch, by Hooke's law or Hertz's.

A contact of 10^6 N/m pressed 1 mm pushes its two ends apart with 1000 N and stores 0.5 J;
apart it gives nothing, and it never pulls. Hertz's contact of modulus 10^9 Pa and radius
5 mm pressed 0.1 mm pushes with (4/3) E sqrt(R d) d = 94.28 N. Where the distance's range
holds the moment of touching, the force's range runs from zero (A9.12).

Two equal balls on a contact spring exchange their velocities exactly, as Tier 4's elastic
collision does. Three do not: a push travels through the middle ball and the first ball
rebounds, so three part at (-0.130, 0.150, 0.980) v under Hooke's law, momentum and energy
kept, whatever the stiffness or the mass.
"""

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity, agrees, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.core.units_energy import JOULE
from physics.oscillation.spring import ContactSpring
from physics.oscillation.stepping import SpringWorld
from physics.oscillation.system import SpringSystem
from mathematics.core.units_oscillation import STIFFNESS

PASCAL = NEWTON / (METRE * METRE)
REACH = decimal("0.02", METRE)


def at(x):
    return Vector2(decimal(x, METRE), 0.0 * METRE)


def test_a_contact_spring_pushes_while_pressed_gives_nothing_apart_and_never_pulls():
    contact = ContactSpring.hooke(decimal("1000000", STIFFNESS), REACH)
    push = contact.pull(at("0"), at("0.019"))
    assert agrees(push[0], decimal("-1000", NEWTON))
    assert agrees(contact.energy(decimal("0.019", METRE)), decimal("0.5", JOULE))
    assert contact.pull(at("0"), at("0.021"))[0].value == 0.0
    assert contact.energy(decimal("0.03", METRE)).value == 0.0
    touching = contact.push(Quantity(0.02, METRE, 1e-6))
    assert touching.lower <= 0.0 and touching.upper >= 1.0  # A9.12: from zero to k d
    with pytest.raises(ValueError, match="A9.12"):
        ContactSpring.hooke(decimal("-1", STIFFNESS), REACH)
    with pytest.raises(ValueError, match="A9.12"):
        ContactSpring("glue", REACH, decimal("1", STIFFNESS))


def test_hertzs_contact_pushes_with_four_thirds_e_root_r_d_times_d():
    contact = ContactSpring.hertz(decimal("1000000000", PASCAL), decimal("0.005", METRE), REACH)
    push = contact.push(decimal("0.0199", METRE))
    assert abs(push.value - 94.2809) < 1e-3 and push.radius < 1e-9
    stored = contact.energy(decimal("0.0199", METRE))
    assert abs(stored.value - 3.77124e-3) < 1e-8


def cradle(count, law, steps):
    """`count` balls of 0.1 kg in a row on contact springs, the first arriving at 1 m/s."""
    system = SpringSystem([decimal("0.1", KILOGRAM)] * count)
    for j in range(count - 1):
        if law == "hooke":
            contact = ContactSpring.hooke(decimal("1000000", STIFFNESS), REACH)
        else:
            contact = ContactSpring.hertz(
                decimal("1000000000", PASCAL), decimal("0.005", METRE), REACH
            )
        system.add_contact(f"contact {j + 1}", contact, j, j + 1)
    still = Vector2(0.0 * NEWTON, 0.0 * NEWTON)
    world = SpringWorld(system, "velocity verlet", lambda x, v, t: [still] * count)
    places = [at("-0.0002")] + [Vector2(REACH * float(j), 0.0 * METRE) for j in range(1, count)]
    rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    speeds = [Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)] + [rest] * (
        count - 1
    )
    world.restart(places, speeds)
    time, dt = Quantity(0.0, SECOND), decimal("0.000005", SECOND)
    for _ in range(steps):
        places, speeds, _ = world.step(time, dt)
        time = time + dt
    return system, places, speeds


def test_two_equal_balls_on_a_contact_spring_exchange_their_velocities():
    _, _, speeds = cradle(2, "hooke", 260)
    assert agrees(speeds[0][0], 0.0 * METRE_PER_SECOND)
    assert agrees(speeds[1][0], decimal("1", METRE_PER_SECOND))


def test_three_balls_part_at_minus_0_130_0_150_0_980_keeping_momentum_and_energy():
    system, places, speeds = cradle(3, "hooke", 500)
    for speed, expected in zip(speeds, (-0.1303, 0.1502, 0.9800)):
        assert abs(speed[0].value - expected) < 5e-4 and speed[0].radius < 1e-4
    momentum = sum(v[0].value for v in speeds) * 0.1
    kinetic = Quantity(0.0, JOULE)
    for v in speeds:
        kinetic = kinetic + v.dot(v) * decimal("0.05", KILOGRAM)
    assert abs(momentum - 0.1) < 1e-9 and agrees(kinetic, decimal("0.05", JOULE))
    assert system.energy(places).value == 0.0  # A9.12: apart, nothing is stored


def test_a_ball_on_a_soft_floor_stays_in_contact_0_105593_s_in_the_scene():
    from simulation import presets
    from simulation.observables import readings

    scene = presets.load(presets.find_preset("SOFT_FLOOR"))
    scene.stop_at_time(decimal("0.45", SECOND))
    assert scene.run()
    crossings = [row for row in readings.event_rows(scene) if row["watch"].endswith("y = 0 m")]
    assert len(crossings) == 2
    first, second = (row["window"]["value"] for row in crossings)
    assert abs(second - first - 0.105593) < 0.0005 + 1e-9  # the two windows' half-widths
    assert readings.system(scene)["energy_kept"] is True


def test_friction_at_a_contact_is_at_most_mu_n_against_the_sliding_and_creeps_below_v_c():
    """A contact of 10^4 N/m pressed 1 cm pushes with N = 100 N; with mu = 0.5 and v_c = 1 mm/s, ends sliding past
    each other at 1 m/s across the normal rub with mu N w / sqrt(w^2 + v_c^2) = 49.99998 N against the sliding, and at
    0.1 mm/s with 4.975 N, a creep; a sliding along the normal gives none, and apart nothing (A9.33)."""
    from mathematics.core.quantity import DIMENSIONLESS

    mu, creep = Quantity(0.5, DIMENSIONLESS), decimal("0.001", METRE_PER_SECOND)
    contact = ContactSpring("hooke", REACH, stiffness=decimal("10000", STIFFNESS), friction=mu, creep=creep)
    here, there = at("0"), at("0.01")
    still = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)

    def across(speed):
        return Vector2(0.0 * METRE_PER_SECOND, decimal(speed, METRE_PER_SECOND))

    rub = contact.rub(here, there, still, across("1"))
    assert rub[0].value == pytest.approx(0.0, abs=1e-12) and rub[1].value == pytest.approx(50.0 / (1 + 1e-6) ** 0.5)
    assert contact.rub(here, there, still, across("0.0001"))[1].value == pytest.approx(50.0 * 0.1 / 1.01 ** 0.5)
    along = Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    assert contact.rub(here, there, still, along).magnitude().value == pytest.approx(0.0, abs=1e-12)
    assert contact.rub(here, at("0.03"), still, across("1")).magnitude().value == 0.0
    with pytest.raises(ValueError, match="A9.33"):
        ContactSpring("hooke", REACH, stiffness=decimal("1", STIFFNESS), friction=Quantity(-0.1, DIMENSIONLESS),
                      creep=creep)
    with pytest.raises(ValueError, match="A9.33"):
        ContactSpring("hooke", REACH, stiffness=decimal("1", STIFFNESS), friction=mu)


def _ledger(world, system, masses):
    """Kinetic + stored energy of a SpringWorld's nominal state, in J (floats)."""
    xs, vs = world.main
    kinetic = sum(0.5 * m * v.dot(v).value for m, v in zip(masses, vs))
    return kinetic + system.energy(xs).value


def _pair_rubbing(metric=None):
    """Two bodies on a spring and dashpot, the second pressed sideways onto a third by a contact with friction."""
    from mathematics.core.quantity import DIMENSIONLESS
    from mathematics.geometry.metric import METRICS
    from physics.oscillation.spring import Dashpot, Spring
    from mathematics.core.units_oscillation import DAMPING

    masses = [0.5, 0.2, 0.3]
    system = SpringSystem([Quantity(m, KILOGRAM) for m in masses])
    system.metric = None if metric is None else METRICS[metric]
    system.add_spring("bond", Spring(decimal("2000", STIFFNESS), decimal("0.1", METRE)), 0, 1)
    system.add_dashpot("damper", Dashpot(decimal("0.5", DAMPING)), 0, 1)
    contact = ContactSpring("hooke", decimal("0.06", METRE), stiffness=decimal("3000", STIFFNESS),
                            friction=Quantity(0.4, DIMENSIONLESS), creep=decimal("0.1", METRE_PER_SECOND))
    system.add_contact("touch", contact, 1, 2)
    still = Vector2(0.0 * NEWTON, 0.0 * NEWTON)
    v = lambda x, y: Vector2(decimal(x, METRE_PER_SECOND), decimal(y, METRE_PER_SECOND))  # noqa: E731
    p = lambda x, y: Vector2(decimal(x, METRE), decimal(y, METRE))  # noqa: E731
    places = [p("0", "0.013"), p("0.1", "0.021"), p("0.15", "0.071")]
    speeds = [v("0.3", "0.8"), v("-0.4", "-1.1"), v("0.2", "0.5")]
    return system, masses, places, speeds, lambda x, vv, t: [still] * 3


def test_the_split_closes_the_energy_ledger_of_a_bonded_pair_rubbing_on_a_third():
    """Under the Stormer-Verlet split a bonded pair, one of them pressed and sliding on a third body, keeps
    kinetic + stored + heat at its start within 1e-5 J over 0.1 s at dt = 0.2 ms (0.1 J moves between them); the heat
    each flow books is at least zero, and momentum is kept (A9.34)."""
    from physics.oscillation.stepping import SPLIT

    drifts = {}
    for method in (SPLIT,):
        system, masses, places, speeds, outside = _pair_rubbing()
        world = SpringWorld(system, method, outside)
        world.restart(places, speeds)
        start, heat, dt = _ledger(world, system, masses), 0.0, Quantity(0.0002, SECOND)
        for n in range(500):
            world.step(Quantity(n * 0.0002, SECOND), dt)
            if method == SPLIT:
                assert world.heat is None or world.heat.value >= 0.0  # A9.34
                heat += 0.0 if world.heat is None else world.heat.value
        drifts[method] = (_ledger(world, system, masses) + heat - start, heat)
        momentum = sum((v * m for m, v in zip(masses[1:], world.main[1][1:])), world.main[1][0] * masses[0])
        assert momentum[0].value == pytest.approx(0.3 * 0.5 - 0.4 * 0.2 + 0.2 * 0.3, abs=1e-12)
    assert abs(drifts[SPLIT][0]) < 1e-5 and drifts[SPLIT][1] > 0.01


def test_cutting_the_step_at_taxicab_kinks_makes_the_energy_error_fall_as_dt_squared():
    """In a taxicab world (A1.3 bent to manhattan) the same pair with no damping and no friction keeps its energy:
    the exact flow of a potential with kinks keeps it. The split cuts each step at the kinks of |dx| + |dy| and its
    energy error over 0.1 s falls about fourfold when dt halves; the pieces it cut are counted (A9.34)."""
    from physics.oscillation.stepping import SPLIT

    errors = []
    for dt in (0.0004, 0.0002):
        system, masses, places, speeds, outside = _pair_rubbing("manhattan")
        system.dashpots.clear()
        system.contacts["touch"].element.friction = None
        system.contacts["touch"].element.creep = None
        world = SpringWorld(system, SPLIT, outside)
        world.restart(places, speeds)
        start, worst = _ledger(world, system, masses), 0.0
        for n in range(round(0.1 / dt)):
            world.step(Quantity(n * dt, SECOND), Quantity(dt, SECOND))
            worst = max(worst, abs(_ledger(world, system, masses) - start))
        assert world.crossed > 0
        errors.append(worst)
    assert errors[1] < errors[0] / 3.0
