"""Tier 8: a pendulum's ranges follow its true error in Lohner's turned frame (A8.21, A8.22).

The ranges per axis of a disc on a 1 m joint grew far faster than its true error: a 5 degree
swing refused at 2.114 s, one period, its x range 0.295 m at 2 s; with each row's turn within
the step it refuses at 1.944 s. Each test runs the swing and checks every step's place and
velocity against the true swing, integrated beside it by fourth-order Runge-Kutta at a tenth
of the step, in the Earth's own pull. The frame's ranges are first-order estimates (A8.21).
Derivation: docs/tier_notes/tier8.md, "Why the joints' ranges grew".
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier6_rotation import shapes
from simulation.scene import Scene, ValidationError

GM, R = EARTH_GM.value, EARTH_RADIUS.value  # the scene's planet: its centre at (0, -R)


def _pendulum(degrees, frame="lohner"):
    """A 1 kg disc on a 1 m distance joint to the origin, let go `degrees` from the vertical."""
    theta = math.radians(degrees)
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    bob = scene.add_rigid_body(
        "Bob", Vector2(Quantity(math.sin(theta), METRE), Quantity(-math.cos(theta), METRE)),
        Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND), decimal("1", KILOGRAM),
        shapes.Disc(decimal("0.05", METRE)),
    )  # fmt: skip
    scene.add_distance_joint("Rod", bob.id, bob.particle.x,
                             anchor_second=Vector2(0.0 * METRE, 0.0 * METRE))  # fmt: skip
    scene.set_position_correction("projection")  # A8.7
    scene.set_error_frame(frame)  # A8.22
    return scene, bob


def _true_swing(degrees, steps, dt=0.001, per_step=10):
    """The swing's place and velocity at each step's end: theta'' = (a(x) . t) / L, a the pull
    G M / r^2 toward the planet's centre, by RK4 at dt / per_step (its error below 1e-12 m)."""

    def turn(th):
        x, y = math.sin(th), -math.cos(th)
        r3 = (x * x + (y + R) ** 2) ** 1.5
        return -GM * x / r3 * math.cos(th) - GM * (y + R) / r3 * math.sin(th)

    th, om, h = math.radians(degrees), 0.0, dt / per_step
    found = []
    for _ in range(steps):
        for _ in range(per_step):
            k1 = (om, turn(th))
            k2 = (om + 0.5 * h * k1[1], turn(th + 0.5 * h * k1[0]))
            k3 = (om + 0.5 * h * k2[1], turn(th + 0.5 * h * k2[0]))
            k4 = (om + h * k3[1], turn(th + h * k3[0]))
            th += h / 6.0 * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
            om += h / 6.0 * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        found.append((math.sin(th), -math.cos(th), om * math.cos(th), om * math.sin(th)))
    return found


def _run_against_truth(degrees, steps):
    """Steps the swing, checking at each step that every range holds the true value; returns
    (the largest true error over the run, each step's ranges)."""
    scene, bob = _pendulum(degrees)
    truth = _true_swing(degrees, steps)
    worst, ranges = 0.0, []
    for exact in truth:
        scene.step()
        p = bob.particle
        here = list(p.x) + list(p.v)
        for q, e in zip(here, exact):
            assert abs(q.value - e) <= q.radius  # the range holds the true swing
        worst = max(worst, abs(here[0].value - exact[0]), abs(here[1].value - exact[1]))
        ranges.append(max(p.x[0].radius, p.x[1].radius))
    return worst, ranges


def test_the_bob_from_level_keeps_the_true_swing_in_its_range():
    """A8.21: released from level, the bob reaches the bottom 3.7 mm from the true swing, the
    integrator's own error at 1 ms; its estimated range there is 9.8 mm, where the ranges per axis
    declared 59 mm, and every step's range holds the true place and velocity."""
    worst, ranges = _run_against_truth(90.0, 620)
    assert 3e-3 < worst < 4e-3
    assert ranges[-1] < 4.0 * worst  # the range follows the true error, within a factor of 4
    assert ranges[0] == pytest.approx(4.910112e-6, rel=1e-6)  # Euler's g dt^2 / 2, the truth's


def test_a_5_degree_swing_keeps_the_true_swing_past_one_period():
    """A8.21, A8.22: per axis, the 5 degree swing refuses at 1.944 s, its rows' turn within the
    step declared (A8.8); in Lohner's frame it runs on past 2.5 s, its estimated range holding
    the true swing at every step."""
    scene, _ = _pendulum(5.0, "axes")
    with pytest.raises(ValidationError):
        for _ in range(2200):
            scene.step()
    assert 1.94 < scene.time.value < 1.95
    worst, ranges = _run_against_truth(5.0, 2500)
    assert max(ranges) < 0.01


def test_the_error_frame_is_chosen_before_a_run():
    """A8.22: "lohner" or "axes", before the first step."""
    scene, _ = _pendulum(5.0)
    assert scene.error_frame() == "lohner"
    with pytest.raises(ValueError):
        scene.set_error_frame("boxes")
    scene.step()
    with pytest.raises(ValueError):
        scene.set_error_frame("axes")
