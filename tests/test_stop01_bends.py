"""The bends Stop 1 opened (A1.13: velocities add): the refusals that keep our universe's rule."""

import pytest

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from mathematics.geometry.vector import Vector, Vector2
from physics.relativity.special.lorentz import FasterThanLightError
from simulation.observables import readings
from simulation.scene import Scene


def _two_ships(speed):
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    zero = 0.0 * METRE_PER_SECOND
    a = scene.add_object("A", x=Vector.zero(2, METRE), v=Vector2(decimal(speed, METRE_PER_SECOND), zero),
                         a=Vector.zero(2, METRE_PER_SECOND_SQUARED))  # fmt: skip
    b = scene.add_object("B", x=Vector2(decimal("500", METRE), decimal("30", METRE)),
                         v=Vector2(-decimal(speed, METRE_PER_SECOND), zero),
                         a=Vector.zero(2, METRE_PER_SECOND_SQUARED))  # fmt: skip
    return scene, a, b


def test_in_our_universe_velocities_subtract_with_no_limit_on_the_result():
    scene, a, b = _two_ships("60")
    assert readings.relative(scene, a.id, b.id)["speed"]["value"] == pytest.approx(120.0)
    assert scene.bends() == {}


def test_a_limiting_speed_that_may_be_zero_or_negative_is_refused_by_the_bend():
    scene, _, _ = _two_ships("60")
    for text in ("-1", "-100"):
        with pytest.raises(ValueError, match="A1.13"):
            scene.bend("A1.13", decimal(text, METRE_PER_SECOND))


def test_under_a_limit_two_velocities_add_to_less_and_a_speed_at_the_limit_is_refused():
    scene, a, b = _two_ships("60")
    scene.bend("A1.13", decimal("100", METRE_PER_SECOND))
    assert readings.relative(scene, a.id, b.id)["speed"]["value"] == pytest.approx(120 / 1.36)
    scene.unbend("A1.13")  # the limiting speed 0 m/s is ours: Galileo's subtraction again
    assert readings.relative(scene, a.id, b.id)["speed"]["value"] == pytest.approx(120.0)
    scene.bend("A1.13", decimal("50", METRE_PER_SECOND))  # the ships move at 60: faster than this universe allows
    with pytest.raises(FasterThanLightError, match="reaches the speed of light"):
        readings.relative(scene, a.id, b.id)


# --- Tier 0: A0.2 (a lattice), A0.17 (time backward), A0.44 (a register that rounds or keeps) ---

from simulation.scene import Scene as _Scene  # noqa: E402


def _line(step="0.001"):
    scene = _Scene()
    scene.set_step_size(decimal(step, SECOND))
    return scene


def _body(scene, name, x, v):
    return scene.add_object(name, x=decimal(x, METRE), v=decimal(v, METRE_PER_SECOND),
                            a=0.0 * METRE_PER_SECOND_SQUARED)  # fmt: skip


def test_our_space_is_continuous_and_a_cell_that_may_be_zero_is_refused():
    scene = _line()
    _body(scene, "Slow", "0.0005", "0.5")  # A0.2: ours admits any real place and speed
    for text in ("0", "-0.001"):
        if text == "0":
            scene.bend("A0.2", decimal(text, METRE))  # 0 m is our universe, no bend
            assert scene.bends() == {}
        else:
            with pytest.raises(ValueError, match="A0.2"):
                scene.bend("A0.2", decimal(text, METRE))


def test_on_a_lattice_a_half_cell_a_tick_is_refused_at_the_call_and_whole_cells_run():
    scene = _line()
    scene.bend("A0.2", decimal("0.001", METRE))
    with pytest.raises(ValueError, match="A0.2 bent"):
        _body(scene, "Half", "0", "0.5")
    with pytest.raises(ValueError, match="A0.2 bent"):
        _body(scene, "Off", "0.0005", "1")
    _body(scene, "Slow", "0", "1")
    for _ in range(3):
        scene.step()
    assert scene.objects()[0].particle.x.lower <= 0.003 <= scene.objects()[0].particle.x.upper


def test_a_lattice_step_that_leaves_the_lattice_is_refused_on_the_steps_line():
    scene = _line()
    scene.bend("A0.2", decimal("0.001", METRE))
    _body(scene, "Slow", "0", "1")
    scene.set_step_size(decimal("0.0015", SECOND))  # 1.5 cells a tick: off the lattice
    with pytest.raises(ValueError, match="A0.2"):
        scene.step()


def test_our_time_steps_forward_and_a_bent_universe_refuses_a_forward_step():
    scene = _line()
    with pytest.raises(ValueError, match="surely positive"):
        scene.set_step_size(decimal("-0.001", SECOND))  # A0.17: ours
    scene.bend("A0.17", "backward")
    assert scene.step_size.value < 0.0  # the step takes the universe's sign, its size kept
    with pytest.raises(ValueError, match="negative"):
        scene.set_step_size(decimal("0.001", SECOND))
    scene.unbend("A0.17")
    assert scene.step_size.value > 0.0


def test_a_backward_euler_run_misses_its_start_by_twice_the_forward_truncation():
    scene = _line()
    scene.bend("A0.17", "backward")
    scene.add_object("Ball", x=decimal("20.36938", METRE), v=decimal("0.35956", METRE_PER_SECOND),
                     a=-9.82022 * METRE_PER_SECOND_SQUARED)  # fmt: skip
    scene.stop_at_time(decimal("-2", SECOND))
    assert scene.run()
    ball = scene.objects()[0].particle
    assert ball.v.lower <= 20.0 <= ball.v.upper
    assert ball.x.value == pytest.approx(9.82022 * 2.0 * 0.001, abs=1e-4)  # a T h = 0.01964 m


def test_a_register_chops_ours_rounds_to_the_nearest_or_keeps_the_tenth():
    from mathematics.core import register

    tenth = decimal("0.1", SECOND)
    cut = tenth - register.held(tenth, 23, "chop")
    assert cut.value == pytest.approx(0.8 * 2.0**-23)
    ahead = tenth - register.held(tenth, 23, "nearest")
    assert ahead.value == pytest.approx(-0.2 * 2.0**-23)
    assert (cut.value / ahead.value) == pytest.approx(-4.0)
    assert register.held(tenth, 23, "exact") is tenth
    with pytest.raises(ValueError, match="cuts, rounds"):
        register.held(tenth, 23, "ceiling")


def test_the_scenes_register_follows_the_universes_rule_and_ours_is_the_cut():
    scene = _line("360")
    scene.set_clock_register(decimal("0.1", SECOND), 23)
    assert scene.clock_register()[1].value == 838860 / 2.0**23  # A0.44: ours cuts
    scene.bend("A0.44", "nearest")
    assert scene.clock_register()[1].value == 838861 / 2.0**23
    scene.bend("A0.44", "exact")
    assert scene.clock_register()[1].value == pytest.approx(0.1)
    with pytest.raises(ValueError, match="A0.44"):
        scene.bend("A0.44", "ceiling")


def test_our_ranges_hold_the_exact_answer_and_a_world_without_outward_rounding_misses_it():
    from fractions import Fraction

    def thirteen_steps(rounded_out):
        scene = _line("0.1")
        if not rounded_out:
            scene.bend("A0.8", False)
        _body(scene, "Body", "0", "1")
        scene.stop_at_time(decimal("1.3", SECOND))
        assert scene.run()
        return scene.objects()[0].particle.x

    exact = Fraction("1.3")
    ours, bent = thirteen_steps(True), thirteen_steps(False)
    assert Fraction(ours.lower) <= exact <= Fraction(ours.upper)  # A0.8: ours holds the truth
    assert Fraction(bent.lower) > exact  # A0.8 bent: the range excludes it
    assert bent.radius < ours.radius


def test_a_bent_world_that_misses_the_truth_refuses_a_correct_motion_and_ours_does_not():
    scene = _line("0.1")
    scene.bend("A0.8", False)
    _body(scene, "Body", "0", "1")
    with pytest.raises(Exception, match="do not overlap"):
        for _ in range(40):
            scene.step()
    ours = _line("0.1")
    _body(ours, "Body", "0", "1")
    for _ in range(40):
        ours.step()
    with pytest.raises(ValueError, match="A0.8"):
        ours.bend("A0.8", "maybe")


def test_coupled_axes_shorten_the_range_by_the_closed_forms_amount_and_ours_is_unchanged():
    from physics.kinematics.rate_law import PER_SECOND
    from mathematics.geometry.vector import Vector2 as V2

    def landing_range(k):
        scene = _Scene()
        scene.set_axes(2)
        scene.set_step_size(decimal("0.001", SECOND))
        if k != "0":
            scene.bend("A1.5", decimal(k, PER_SECOND))
        speed = decimal("14.142135623730951", METRE_PER_SECOND)
        ball = scene.add_object("Ball", x=V2(0.0 * METRE, 0.0 * METRE), v=V2(speed, speed),
                                a=V2(0.0 * METRE_PER_SECOND_SQUARED, -9.82022 * METRE_PER_SECOND_SQUARED))  # fmt: skip
        watch = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
        scene.stop_when(watch)
        assert scene.run()
        return scene.time.value, ball.particle.x.components[0].value

    ours_t, ours_x = landing_range("0")
    bent_t, bent_x = landing_range("0.1")
    assert bent_t == ours_t  # the flight is the vertical motion's alone
    assert ours_x - bent_x == pytest.approx(0.1 * 19.5553 * (ours_t / 2.8802065) ** 2, rel=0.02)
    scene = _Scene()
    scene.set_axes(2)
    with pytest.raises(ValueError, match="A1.5"):
        scene.bend("A1.5", decimal("0.1", METRE))  # a coupling is a rate, per second


def test_coupled_axes_act_on_a_body_with_a_mass_and_a_step_that_knows_no_coupling_refuses_the_bend():
    """A1.5 bent: the coupling is an acceleration of the space, so a 2 kg body pushed by (0, -19.64) N lands where
    a body with no mass given (0, -9.82) m/s^2 lands; the World's integrator refuses the bend explicitly."""
    from physics.kinematics.rate_law import PER_SECOND
    from mathematics.geometry.vector import Vector2 as V2
    from mathematics.core.units_dynamics import KILOGRAM, NEWTON

    def landing(massive, integrator=None):
        scene = _Scene()
        scene.set_axes(2)
        scene.set_step_size(decimal("0.001", SECOND))
        scene.bend("A1.5", decimal("0.1", PER_SECOND))
        speed = decimal("14.142135623730951", METRE_PER_SECOND)
        x, v = V2(0.0 * METRE, 0.0 * METRE), V2(speed, speed)
        if massive:
            ball = scene.add_body("Ball", x=x, v=v, mass=2.0 * KILOGRAM)
            scene.set_force(ball.id, "push", V2(0.0 * NEWTON, -19.64044 * NEWTON))
        else:
            ball = scene.add_object("Ball", x=x, v=v,
                                    a=V2(0.0 * METRE_PER_SECOND_SQUARED, -9.82022 * METRE_PER_SECOND_SQUARED))
        if integrator:
            scene.set_integrator(integrator)
        scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
        assert scene.run()
        return scene.time.value, ball.particle.x.components[0].value

    given_t, given_x = landing(False)
    massive_t, massive_x = landing(True)
    assert massive_t == given_t
    assert massive_x == pytest.approx(given_x, rel=1e-9)
    assert massive_x < 14.142135623730951 * given_t - 1.0  # the coupling shortened the range
    with pytest.raises(ValueError, match="A1.5"):
        landing(True, "velocity verlet")


def test_coupled_axes_act_on_the_action_step_of_bodies_with_a_mass_in_the_earths_pull():
    """A1.5 bent in the language's general path: a 1 kg and a 1000 kg ball land together, 38.77 m out, where the
    body given its acceleration lands at 38.777 m (A_WORLD_WHERE_THE_AXES_TALK) and ours at 40.732 m."""
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    out = subprocess.run([sys.executable, "tools/world.py", "run",
                          "worlds/tier2/A_WORLD_WHERE_THE_AXES_TALK_WITH_MASSES.scene"],
                         cwd=root, capture_output=True, text=True, timeout=600)
    assert out.returncode == 0, out.stdout + out.stderr
    answers = [line.split() for line in out.stdout.splitlines() if line.startswith("#")]
    light, heavy = (float(a[1]) for a in answers)
    assert light == heavy
    assert light == pytest.approx(38.777, abs=0.02)
