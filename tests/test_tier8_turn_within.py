"""Tier 8: the ranges per axis hold the true motion of every joint kind and a contact (A8.8).

Each test runs a scene with its error kept per axis and checks, at every step, that each
range of place, velocity, orientation and spin holds the true motion, integrated beside the
run by fourth-order Runge-Kutta at a tenth of the step in the Earth's own pull. The true
body is held by its joint's force, the Lagrange multiplier that keeps the anchor's
acceleration on the joint. Derivation: docs/tier_notes/tier8.md, "The impulse's turn within
the step".
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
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
from simulation.presets import tier8 as presets
from simulation.scene import Scene, ValidationError

GM, R = EARTH_GM.value, EARTH_RADIUS.value  # the scene's planet: its centre at (0, -R)
ZERO_V = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)


def _pull(x, y):
    """The Earth's pull per mass at (x, y): G M / r^2 toward its centre."""
    r3 = (x * x + (y + R) ** 2) ** 1.5
    return -GM * x / r3, -GM * (y + R) / r3


def _accelerations(state, mass, inertia, local, pivot, kind):
    """(a_x, a_y, alpha) of a body held at `local` (its own frame) to the fixed `pivot`.

    The anchor p = x + r, r = R(theta) local, has p'' = a + alpha k x r - omega^2 r. A pin
    holds p'' = 0, two equations for the force F; a rod or a taut rope holds d . p'' +
    (|p'|^2 - (d . p')^2) / |p - pivot| = 0 for the force lambda d along its line.
    """
    x, y, theta, vx, vy, omega = state
    c, s = math.cos(theta), math.sin(theta)
    rx, ry = c * local[0] - s * local[1], s * local[0] + c * local[1]
    gx, gy = _pull(x, y)
    if kind == "revolute":
        a11, a12, a22 = 1.0 / mass + ry * ry / inertia, -rx * ry / inertia, 1.0 / mass + rx * rx / inertia
        b1, b2 = omega * omega * rx - gx, omega * omega * ry - gy
        det = a11 * a22 - a12 * a12
        fx, fy = (a22 * b1 - a12 * b2) / det, (a11 * b2 - a12 * b1) / det
    else:
        px, py = x + rx - pivot[0], y + ry - pivot[1]
        span = math.hypot(px, py)
        dx, dy = px / span, py / span
        ux, uy = vx - omega * ry, vy + omega * rx  # p', the anchor's velocity
        along = dx * ux + dy * uy
        arm = rx * dy - ry * dx  # r x d
        lam = -(dx * gx + dy * gy - omega * omega * (dx * rx + dy * ry)
                + (ux * ux + uy * uy - along * along) / span) / (1.0 / mass + arm * arm / inertia)
        fx, fy = lam * dx, lam * dy
    return gx + fx / mass, gy + fy / mass, (rx * fy - ry * fx) / inertia


def _true_motion(start, mass, inertia, local, pivot, kind, steps, dt=0.001, per_step=10):
    """(x, y, theta, v_x, v_y, omega) at each step's end, by RK4 at dt / per_step."""
    state, h = list(start), dt / per_step
    found = []

    def rate(z):
        ax, ay, alpha = _accelerations(z, mass, inertia, local, pivot, kind)
        return [z[3], z[4], z[5], ax, ay, alpha]

    for _ in range(steps):
        for _ in range(per_step):
            k1 = rate(state)
            k2 = rate([z + 0.5 * h * k for z, k in zip(state, k1)])
            k3 = rate([z + 0.5 * h * k for z, k in zip(state, k2)])
            k4 = rate([z + h * k for z, k in zip(state, k3)])
            state = [z + h / 6.0 * (a + 2.0 * b + 2.0 * c + d)
                     for z, a, b, c, d in zip(state, k1, k2, k3, k4)]  # fmt: skip
        found.append(tuple(state))
    return found


def _held(scene, body, truth):
    """Steps the scene against the truth; returns the steps whose every range held it, and
    the largest true error of the place."""
    worst = 0.0
    for n, exact in enumerate(truth):
        scene.step()
        p = body.particle
        here = list(p.x) + [p.orientation] + list(p.v) + [p.omega]
        for q, e in zip(here, exact):
            if abs(q.value - e) > q.radius:
                return n, worst
        worst = max(worst, abs(here[0].value - exact[0]), abs(here[1].value - exact[1]))
    return len(truth), worst


def _scene():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_position_correction("projection")  # A8.7
    return scene


def _held_until_refused(scene, body, truth):
    """_held, or the steps held before the scene refused, and the time it refused at."""
    try:
        held, _ = _held(scene, body, truth)
    except ValidationError:  # the step that refused is the one after the last held
        return round(scene.time.value / 0.001) - 1, scene.time.value
    return held, None


def test_a_bar_pinned_at_its_end_keeps_the_true_swing_in_its_ranges():
    """A8.8: a 1 kg bar 1 m by 0.1 m pinned at its left end, released level. At the first
    step its lever arm turns by alpha dt^2 / 2 = 7.35e-6 rad within the step, and the true
    centre moves inward at omega |r| that angle, 5.4e-8 m/s, where the range was 0. With the
    pin's turn within the step every range holds the true bar for 0.3 s."""
    scene = _scene()
    bar = scene.add_rigid_body("Bar", Vector2(decimal("0.5", METRE), 0.0 * METRE), ZERO_V,
                               decimal("1", KILOGRAM),
                               shapes.Box(decimal("1", METRE), decimal("0.1", METRE)))  # fmt: skip
    scene.add_revolute_joint("Hinge", bar.id, Vector2(0.0 * METRE, 0.0 * METRE))
    truth = _true_motion((0.5, 0.0, 0.0, 0.0, 0.0, 0.0), 1.0, (1.0 + 0.01) / 12.0, (-0.5, 0.0),
                         (0.0, 0.0), "revolute", 300)  # fmt: skip
    held, worst = _held(scene, bar, truth)
    assert held == 300
    assert max(c.radius for c in bar.particle.x) < 10.0 * worst  # 3.9 mm against 0.89 mm


def test_a_bob_on_a_taut_rope_keeps_the_true_swing_in_its_ranges():
    """A8.8, A8.13: a 1 kg disc on a 1 m rope let go at 60 degrees, taut all the swing, its
    tension m (v^2 / L + g cos theta) above zero; every range holds the true swing for 0.3 s."""
    scene = _scene()
    theta = math.radians(60.0)
    start = (math.sin(theta), -math.cos(theta))
    bob = scene.add_rigid_body("Bob", Vector2(Quantity(start[0], METRE), Quantity(start[1], METRE)),
                               ZERO_V, decimal("1", KILOGRAM), shapes.Disc(decimal("0.05", METRE)))  # fmt: skip
    scene.add_rope("Rope", bob.id, bob.particle.x, anchor_second=Vector2(0.0 * METRE, 0.0 * METRE))
    truth = _true_motion(start + (0.0, 0.0, 0.0, 0.0), 1.0, 0.5 * 0.05**2, (0.0, 0.0),
                         (0.0, 0.0), "rope", 300)  # fmt: skip
    held, worst = _held(scene, bob, truth)
    assert held == 300
    assert max(c.radius for c in bob.particle.x) < 10.0 * worst  # 2.3 mm against 0.93 mm


def test_a_disc_hung_by_its_rim_keeps_the_true_motion_until_its_ranges_refuse():
    """A8.8: a 1 kg disc of radius 0.2 m on a 1 m rod fixed to its rim, released level. At
    the first step the rod turns within the step and the true disc spins at 1.4e-12 rad/s,
    where the range was 1.8e-13; with the turn, every range holds the true motion until the
    ranges per axis refuse at 0.25 s, as a joint's ranges per axis do (A8.22)."""
    scene = _scene()
    disc = scene.add_rigid_body("Disc", Vector2(decimal("1.2", METRE), 0.0 * METRE), ZERO_V,
                                decimal("1", KILOGRAM), shapes.Disc(decimal("0.2", METRE)))  # fmt: skip
    scene.add_distance_joint("Rod", disc.id, Vector2(decimal("1", METRE), 0.0 * METRE),
                             anchor_second=Vector2(0.0 * METRE, 0.0 * METRE))  # fmt: skip
    truth = _true_motion((1.2, 0.0, 0.0, 0.0, 0.0, 0.0), 1.0, 0.5 * 0.2**2, (-0.2, 0.0),
                         (0.0, 0.0), "distance", 300)  # fmt: skip
    held, refused = _held_until_refused(scene, disc, truth)
    assert refused is not None and 0.24 < refused < 0.26
    assert held >= 249


def test_a_bob_on_a_rod_kept_per_axis_keeps_the_true_swing_in_its_ranges():
    """A8.8, A8.22: the bob on a 1 m rod from level, its error kept per axis; every range
    holds the true swing for 0.3 s, and on to 0.643 s, where the ranges per axis refuse."""
    scene = _scene()
    scene.set_error_frame("axes")
    bob = scene.add_rigid_body("Bob", Vector2(decimal("1", METRE), 0.0 * METRE), ZERO_V,
                               decimal("1", KILOGRAM), shapes.Disc(decimal("0.05", METRE)))  # fmt: skip
    scene.add_distance_joint("Rod", bob.id, bob.particle.x,
                             anchor_second=Vector2(0.0 * METRE, 0.0 * METRE))  # fmt: skip
    truth = _true_motion((1.0, 0.0, 0.0, 0.0, 0.0, 0.0), 1.0, 0.5 * 0.05**2, (0.0, 0.0),
                         (0.0, 0.0), "distance", 300)  # fmt: skip
    held, _ = _held(scene, bob, truth)
    assert held == 300


def _true_slide(start, tilt, kinetic, steps, dt=0.001, per_step=10):
    """A block sliding down a fixed slope from rest: s'' = g . down - mu_k (-g . out), the
    pull at its centre, by RK4 at dt / per_step; (x, y, theta, v_x, v_y, omega) each step."""
    down = (-math.cos(tilt), -math.sin(tilt))
    out = (-math.sin(tilt), math.cos(tilt))

    def accel(s):
        gx, gy = _pull(start[0] + s * down[0], start[1] + s * down[1])
        return gx * down[0] + gy * down[1] + kinetic * (gx * out[0] + gy * out[1])

    s, v, h = 0.0, 0.0, dt / per_step
    found = []
    for _ in range(steps):
        for _ in range(per_step):
            k1 = (v, accel(s))
            k2 = (v + 0.5 * h * k1[1], accel(s + 0.5 * h * k1[0]))
            k3 = (v + 0.5 * h * k2[1], accel(s + 0.5 * h * k2[0]))
            k4 = (v + h * k3[1], accel(s + h * k3[0]))
            s += h / 6.0 * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
            v += h / 6.0 * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        found.append((start[0] + s * down[0], start[1] + s * down[1], tilt, v * down[0],
                      v * down[1], 0.0))  # fmt: skip
    return found


def test_a_block_sliding_down_a_slope_keeps_the_true_slide_in_its_ranges():
    """A8.1, A8.8: a 1 kg steel block on a 40 degree steel slope slides at g (sin 40 - 0.57
    cos 40); its two corners' rows turn with the block within the step, and every range
    holds the true slide for 0.2 s."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    tilt = math.radians(40.0)
    angle = Quantity(tilt, DIMENSIONLESS)
    across = (-math.sin(tilt), math.cos(tilt))
    slope = scene.add_static_body("Slope", Vector2(0.0 * METRE, 0.0 * METRE),
                                  shapes.Box(decimal("4", METRE), decimal("1", METRE)),
                                  orientation=angle)  # fmt: skip
    start = (0.55 * across[0], 0.55 * across[1])
    block = scene.add_rigid_body("Block", Vector2(Quantity(start[0], METRE), Quantity(start[1], METRE)),
                                 ZERO_V, decimal("1", KILOGRAM),
                                 shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)),
                                 orientation=angle)  # fmt: skip
    scene.set_surface(slope.id, "mild steel")
    scene.set_surface(block.id, "mild steel")
    scene.set_friction("mild steel", "mild steel", decimal("0.74", DIMENSIONLESS),
                       decimal("0.57", DIMENSIONLESS))  # fmt: skip
    truth = _true_slide(start, tilt, 0.57, 200)
    held, _ = _held(scene, block, truth)
    assert held == 200


def test_a_turn_with_no_bound_refuses_the_step():
    """A8.8: ten boxes stacked, solved by ten passes; their ranges grow until the rows' turn
    within the step has no bound, and the scene refuses the step at 0.014 s, naming A8.8."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    presets.stack_of_ten(scene)
    scene.set_iterations(10)
    with pytest.raises(ValidationError, match="A8.8"):
        for _ in range(30):
            scene.step()
    assert 0.0135 < scene.time.value < 0.0145
