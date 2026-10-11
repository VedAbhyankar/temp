"""Tier 8 re-opened for rolling (A8.23): a round body rolling down a slope keeps its ranges.

A disc rolling without slipping down a slope tilted theta accelerates at
a = g sin theta / (1 + k), k = I / (m r^2): (2/3) g sin theta for a disc, g sin theta / 2 for a
ring, (5/7) g sin theta for a ball (docs/tier_notes/tier8.md, "Rolling"). Before the
re-opening the disc's ranges grew until the step refused at 0.098 s: the friction row's lever
arm was the contact point less the centre, both carrying the centre's range, so the arm's
range was twice the place's, and that range times the spin fed the velocity's range, which
fed the place's. The truth here is the rolling motion under the scene's planet, its pull at
the centre, by RK4 at a tenth of the step.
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
from simulation.scene import Scene

GM, R_EARTH = EARTH_GM.value, EARTH_RADIUS.value  # the scene's planet: its centre at (0, -R)
ZERO_V = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
TILT = math.radians(30.0)
DOWN = (-math.cos(TILT), -math.sin(TILT))
ACROSS = (-math.sin(TILT), math.cos(TILT))
RADIUS = 0.1


def _pull(x, y):
    """The Earth's pull per mass at (x, y): G M / r^2 toward its centre."""
    r3 = (x * x + (y + R_EARTH) ** 2) ** 1.5
    return -GM * x / r3, -GM * (y + R_EARTH) / r3


def _true_roll(start, k, steps, dt=0.001, per_step=10):
    """Rolling from rest: s'' = (g . down) / (1 + k), the pull at the centre, omega = s' / r,
    by RK4 at dt / per_step; (x, y, v_x, v_y, omega) at the end of each step."""

    def accel(s):
        gx, gy = _pull(start[0] + s * DOWN[0], start[1] + s * DOWN[1])
        return (gx * DOWN[0] + gy * DOWN[1]) / (1.0 + k)

    s, v, h = 0.0, 0.0, dt / per_step
    found = []
    for _ in range(steps):
        for _ in range(per_step):
            k1 = (v, accel(s))
            k2 = (v + 0.5 * h * k1[1], accel(s + 0.5 * h * k1[0]))
            k3 = (v + 0.5 * h * k2[1], accel(s + 0.5 * h * k2[0]))
            k4 = (v + h * k3[1], accel(s + h * k3[0]))
            s += h / 6.0 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            v += h / 6.0 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        found.append((start[0] + s * DOWN[0], start[1] + s * DOWN[1], v * DOWN[0], v * DOWN[1],
                      v / RADIUS))  # fmt: skip
    return found


def _rolling(shape):
    """A 1 kg round body of radius 0.1 m set at rest on a 30 degree slope whose surfaces grip
    with mu_s = 0.6 and mu_k = 0.5, above tan 30 k / (1 + k) for every k up to 1."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    angle = Quantity(TILT, DIMENSIONLESS)
    slope = scene.add_static_body("Slope", Vector2(0.0 * METRE, 0.0 * METRE),
                                  shapes.Box(decimal("40", METRE), decimal("1", METRE)),
                                  orientation=angle)  # fmt: skip
    start = (0.6 * ACROSS[0], 0.6 * ACROSS[1])
    body = scene.add_rigid_body("Roller", Vector2(Quantity(start[0], METRE), Quantity(start[1], METRE)),
                                ZERO_V, decimal("1", KILOGRAM), shape(decimal("0.1", METRE)))  # fmt: skip
    scene.set_surface(slope.id, "rubber")
    scene.set_surface(body.id, "rubber")
    scene.set_friction("rubber", "rubber", decimal("0.6", DIMENSIONLESS),
                       decimal("0.5", DIMENSIONLESS))  # fmt: skip
    return scene, body, start


def _held(scene, body, truth, every=50):
    """Steps the scene against the truth; returns the steps whose ranges held it, read every
    `every` steps and at the last, and the last step's body."""
    for n, exact in enumerate(truth):
        scene.step()
        if (n + 1) % every and n + 1 != len(truth):
            continue
        p = body.particle
        here = list(p.x) + list(p.v) + [p.omega]
        if any(abs(q.value - e) > q.radius for q, e in zip(here, exact)):
            return n
    return len(truth)


def test_a_disc_rolls_down_30_degrees_at_two_thirds_g_sin_theta_within_its_ranges():
    """A8.23, A8.8: a disc (k = 1/2) rolls at (2/3) g sin 30 = 3.27 m/s^2; every range holds
    the true roll for 1 s, and the speed's range stays below 0.01 m/s."""
    scene, disc, start = _rolling(shapes.Disc)
    truth = _true_roll(start, 0.5, 1000)
    assert _held(scene, disc, truth) == 1000
    v = disc.particle.v
    assert max(c.radius for c in v) < 0.01
    speed = math.hypot(v[0].value, v[1].value)
    g = math.hypot(*_pull(*start))
    assert speed == pytest.approx(2.0 / 3.0 * g * math.sin(TILT) * 1.0, rel=2e-3)


def test_a_ring_set_touching_a_ramp_stays_in_contact_across_a_rounding_gap():
    """A8.6: the ring's lane leaves it 2.7e-15 m off the face by rounding at 45 m up the ramp.
    A round body in contact the step before touches across a gap up to the slop, as a box
    does; before, the ring fell free at the sixth step and the calculator refused at the
    seventh."""
    from simulation.presets.tier8 import rolling_race

    scene = Scene()
    rolling_race(scene)
    ring = next(o for o in scene.objects() if o.name == "Ring")
    for _ in range(20):
        scene.step()
    v = ring.particle.v
    across = v[0] * ACROSS[0] + v[1] * ACROSS[1]  # the speed off the face
    assert abs(across.value) <= across.radius + 1e-12
    assert (v[0] * DOWN[0] + v[1] * DOWN[1]).value > 0.0  # rolling down the slope


@pytest.mark.slow
def test_the_ball_disc_and_ring_race_for_5_s_at_g_sin_theta_over_1_plus_k():
    """A8.23, A8.8: ROLLING_RACE for 5 s. Each roller's speed grows at g sin 30 / (1 + k), the
    pull at its own place: the ball (k = 2/5) 3.50722 m/s^2, the disc (1/2) 3.27341, the ring
    (1) 2.45506; every speed's range stays below 1e-6 m/s and holds the closed form's speed,
    and every place's range holds the calculator's."""
    from simulation.presets.tier8 import rolling_race

    scene = Scene()
    rolling_race(scene)
    rollers = {o.name: o for o in scene.objects() if o.name in ("Ball", "Disc", "Ring")}
    starts = {name: tuple(c.value for c in o.particle.x) for name, o in rollers.items()}
    assert scene.run()
    for name, k in (("Ball", 0.4), ("Disc", 0.5), ("Ring", 1.0)):
        body = rollers[name].particle
        [truth] = _true_roll(starts[name], k, 5000)[-1:]
        v = body.v
        assert max(c.radius for c in v) < 1e-6
        for q, e in zip(list(v), truth[2:4]):
            assert abs(q.value - e) <= q.radius + 1e-9 * abs(e), name
        for q, e in zip(list(body.x), truth[:2]):
            assert abs(q.value - e) <= q.radius, name
        assert body.omega.value == pytest.approx(math.hypot(v[0].value, v[1].value) / RADIUS)
