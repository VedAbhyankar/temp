"""Tier 8, Galileo's folio 116v: a rolling ball leaves a shelf over the table's edge and lands.

A ball of radius 1 cm rolls without slipping along a level shelf at 1.84 m/s, the speed a ball
dropped 0.3 m down a ramp reaches (1/2 v^2 = 5/7 g h), runs over the table's edge (A8.25) and
lands on the floor 0.7 m below, still rolling, its rows acting at its rim (A8.23). The preset
GALILEOS_FOLIO_116V runs the folio's heights in punti (docs/notes/tier_notes/tier8.md, "Galileo's
folio 116v").
"""

import math

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.rotation import shapes
from mathematics.core.units_rotation import RADIAN_PER_SECOND
from simulation.epistemic.data import compare
from simulation.datasets.galileo import PUNTO
from simulation.presets import tier8_history
from simulation.scene import Scene

TABLE_HEIGHT = 0.7  # m, the shelf's top above the floor
RADIUS = 0.01  # m, the ball's radius
EDGE = 0.6  # m, the table's edge from the ball's start line


def _shelf(v0):
    """A ball rolling at v0 to the right along a level table, its edge at x = EDGE, the floor
    below; rubber on rubber, mu_s = 0.6 and mu_k = 0.5, restitution 0, the Earth's pull."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    table = scene.add_static_body(
        "Table",
        Vector2(Quantity(EDGE / 2 - 0.5, METRE), Quantity(TABLE_HEIGHT / 2, METRE)),
        shapes.Box(Quantity(EDGE + 1.0, METRE), Quantity(TABLE_HEIGHT, METRE)),
    )
    floor = scene.add_static_body(
        "Floor",
        Vector2(Quantity(2.0, METRE), Quantity(-0.5, METRE)),
        shapes.Box(Quantity(10.0, METRE), Quantity(1.0, METRE)),
    )
    speed = Quantity(v0, METRE_PER_SECOND)
    ball = scene.add_rigid_body(
        "Ball",
        Vector2(Quantity(-0.5, METRE), Quantity(TABLE_HEIGHT + RADIUS, METRE)),
        Vector2(speed, Quantity(0.0, METRE_PER_SECOND)),
        decimal("1", KILOGRAM),
        shapes.Ball(Quantity(RADIUS, METRE)),
        omega=Quantity(-v0 / RADIUS, RADIAN_PER_SECOND),
    )
    for body in (table, floor, ball):
        scene.set_surface(body.id, "rubber")
    scene.set_friction("rubber", "rubber", decimal("0.6", DIMENSIONLESS),
                       decimal("0.5", DIMENSIONLESS))  # fmt: skip
    return scene, ball


def test_a_ball_rolling_off_a_table_edge_flies_on_the_parabola_of_a_free_fall():
    """A8.25: the ball leaves the edge at 1.84 m/s with its spin, and at 0.9 s its place lies on
    y = H + R - g x^2 / (2 v^2), the free fall's parabola from the edge, within the step's lag
    of 1/2 g dt t. Its closed-form landing, x = E + v sqrt(2 H / g), lies at about 1.295 m; the
    landing contact itself is not yet run (docs/notes/tier_notes/tier8.md)."""
    scene, ball = _shelf(1.84)
    scene.stop_at_time(decimal("0.9", SECOND))
    scene.run()
    p = ball.particle
    x, y = p.x[0], p.x[1]
    v = p.v[0]
    g = scene.field_at(p.x)[1].value * -1.0  # the planet's pull at the place, m/s^2
    assert x.value > EDGE + 0.1  # the ball has left the edge
    fall = TABLE_HEIGHT + RADIUS - g * (x.value - EDGE) ** 2 / (2 * v.value ** 2)
    # the step's first-order lag, 1/2 g dt t, which the place's range holds (docs/notes/tier_notes/tier8.md)
    lag = 0.5 * g * 0.001 * (x.value - EDGE) / v.value
    assert abs(y.value - fall) <= y.radius + lag + 1e-6
    assert abs(v.value - 1.84) <= v.radius + 1e-4  # the speed leaves the edge unchanged
    landing = EDGE + 1.84 * math.sqrt(2 * TABLE_HEIGHT / g)
    assert 1.29 < landing < 1.30


def test_a_ball_landing_rolling_rolls_on_at_its_speed_within_narrow_ranges():
    """A8.23: the ball lands at 3.7 m/s, 3.4 mm into the floor after the step, rolling at
    v = omega R. Its rows act at the rim, so the friction row reads the rolling point at rest
    and gives no impulse: it rolls on at 1.84 m/s and -184 rad/s. With the overlap's midpoint
    as the arm, R - d/2 = 8.3 mm, it read a slide of 0.32 m/s and left 1.72 m/s, -208 rad/s,
    the speed's range 0.97 m/s and the spin's 160 rad/s (docs/notes/tier_notes/tier8.md)."""
    scene, ball = _shelf(1.84)
    scene.stop_at_time(decimal("1.1", SECOND))
    scene.run()
    p = ball.particle
    assert p.x[1].value < RADIUS  # on the floor
    assert abs(p.v[1].value) <= p.v[1].radius + 1e-9
    assert abs(p.v[0].value - 1.84) <= p.v[0].radius + 1e-6
    assert abs(p.v[0].value + p.omega.value * RADIUS) <= p.v[0].radius + RADIUS * p.omega.radius
    assert p.v[0].radius < 1e-3 and p.omega.radius < 0.1


def _landings(scene, balls):
    """Each ball's centre x at the first step it rests on the floor after its fall: its
    vertical speed was below -1 m/s and is now within 0.1 m/s of zero."""
    falling, found = set(), {}
    while len(found) < len(balls):
        scene.step()
        for ball in balls:
            vy = ball.particle.v[1].value
            if vy < -1.0:
                falling.add(ball.name)
            elif ball.name in falling and ball.name not in found and abs(vy) < 0.1:
                found[ball.name] = ball.particle.x[0]
        assert scene.time.value < 0.6, "a ball never landed"
    return found


def test_folio_116v_from_828_punti_lands_where_the_energy_law_puts_it_rolling_and_sliding():
    """GALILEOS_FOLIO_116V's lanes from 828 punti: the rolling ball lands at sqrt(20 h H / 7) =
    1399.58 punti from the table's foot, the sliding one at sqrt(4 h H) = 1656.00, each within
    what the step allows: the leave after the centre passes the corner, at most v dt; the
    landing's step, at most v dt; the fall's lag 1/2 g dt t_f, met at v_y = g t_f, so at most
    v dt / 2: 2.5 v dt in all, 2.1 punti at 3.3 m/s and dt = 0.2 ms.
    The sliding ball leaves the shelf while the rolling one still touches its table (A8.25)."""
    scene = Scene(axes=2)
    tier8_history.galileos_folio_116v(scene, heights=("828",))
    balls = {o.name: o for o in scene.objects()}
    dt = scene.step_size.value
    speeds = {name: ball.particle.v[0].value for name, ball in balls.items()}
    landed = _landings(scene, [balls["Rolls from 828"], balls["Slides from 828"]])
    for name, edge, rolls in (("Rolls from 828", 0.0, True), ("Slides from 828", 16.0, False)):
        v = speeds[name]
        d = (landed[name].value - edge) / PUNTO.value
        expected = tier8_history.folio_landing("828", rolls).value
        allowed = 2.5 * v * dt / PUNTO.value  # v dt + v dt + v (1/2 g dt t_f) / (g t_f)
        assert 0.0 <= d - expected <= allowed, (name, d, expected, allowed)


def test_folio_116v_evidence_the_rolling_ball_agrees_and_the_sliding_ball_disagrees():
    """The evidence rows: Galileo's distances, sigma from their scatter about d = c h^(1/2),
    against sqrt(20 h H / 7) (1.2 to 3.8 sigma) and against sqrt(4 h H) (14 to 17 sigma)."""
    rows = tier8_history._folio_evidence(None)
    rolling = [compare(label, prediction, m) for label, prediction, m in rows if "Rolls" in label]
    sliding = [compare(label, prediction, m) for label, prediction, m in rows if "Slides" in label]
    assert len(rolling) == len(sliding) == 5
    assert all(r.verdict in ("agrees", "in tension") for r in rolling)
    assert all(r.verdict == "disagrees" for r in sliding)
