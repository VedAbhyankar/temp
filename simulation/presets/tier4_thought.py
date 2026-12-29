"""Tier 4's thought experiments: what momentum allows, what it forbids, and why it is kept.

A ball falls to the Earth, and the Earth, a body of the scene, rises to meet it: their
momentum is kept, as the symmetry of space promises, while the same fall in a pull fixed
in space keeps none. Newton's cradle laid flat: two balls in, two balls out, the one
outcome that keeps both momentum and kinetic energy. A ping-pong ball riding on a
basketball, both dropped onto a very heavy body, leaves at nearly three times their
speed. An astronaut adrift 20 m from her station gets home only by throwing her wrench
away. Baron Munchhausen, beneath his horse as both fall, heaves it up: the horse rises,
the Baron is hurled down, and their centre of mass falls exactly as a stone does. Newton's
own pendulum collisions, his three worked cases, set beside the precision he states for
them. Each is built from its program, worlds/tier4/KEY.scene (language_spec.md 11.4); the explainers still show
the same scene as calls of the Scene.

Derivations: docs/notes/tier_notes/tier4.md.
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE_PER_SECOND, Quantity, decimal
from physics.collision.impulse import impulse
from simulation.datasets import find
from simulation.presets.programs import from_programs


def _velocity_before(scene, body):
    """A body's velocity along the line of the cases, as the run began, with its range."""
    trace = scene.trace(body.id)
    return Quantity(trace.column("v", 0)[0], METRE_PER_SECOND, trace.radii("v", 0)[0])


def descartes(before_a, before_b):
    """Equal bodies' velocities after meeting, by Descartes's rules of 1644: the quantity of
    motion, size times speed, kept as a sum of magnitudes.

    Rule 6, B at rest: A comes back with 3/4 of its speed and B leaves with 1/4. Rule 3,
    head on at unequal speeds: both go the faster's way at the mean of the two speeds.
    Rule 7, one way: both go on at the mean of the two velocities. (A0.40)"""
    quarter = decimal("0.25", DIMENSIONLESS)
    if before_b.value == 0.0:
        return before_a * (quarter * -3.0), before_a * quarter
    if before_a.value * before_b.value < 0.0:
        mean = (abs(before_a) + abs(before_b)) * 0.5
        way = 1.0 if abs(before_a.value) > abs(before_b.value) else -1.0
        return mean * way, mean * way
    mean = (before_a + before_b) * 0.5
    return mean, mean


DESCARTES_RULE = {"1": 6, "2": 3, "3": 7}


def kept_in_newtons_collisions(scene):
    """Each case's imbalance of the two changes of motion, (Δp_A + Δp_B) / p_A before, beside
    Newton's stated precision (A0.40): by the third law, through Tier 7's impulse
    j = (1 + e) max(-u, 0) / K (A2.18, A7.5), and by Descartes's rules.

    Exactly, the third law's two changes cancel; its range is the rounding alone."""
    bodies = scene.objects()
    measurement = find("COLLISIONS")["momentum imbalance, pendulums"]
    rows = []
    for a, b in zip(bodies[0::2], bodies[1::2]):
        case = a.name.rsplit(" ", 1)[-1]
        va, vb = _velocity_before(scene, a), _velocity_before(scene, b)
        before = a.mass * va
        k = 1.0 / a.mass + 1.0 / b.mass
        j = impulse(vb - va, k, scene.pair_restitution(a.id, b.id))
        newton = ((j * -1.0) + j) / before
        rows.append((f"Newton, case {case}: equal and opposite changes (A2.18)", newton,
                     measurement))  # fmt: skip
        after_a, after_b = descartes(va, vb)
        cartesian = (a.mass * (after_a - va) + b.mass * (after_b - vb)) / before
        rule = DESCARTES_RULE[case]
        rows.append((f"Descartes, case {case}: rule {rule}, size times speed kept", cartesian,
                     measurement))  # fmt: skip
    return rows


TIER4_THOUGHT_PRESETS = from_programs(
    4,
    (
        "THE_EARTH_RECOILS",
        "CRADLE_TWO_IN_TWO_OUT",
        "STACKED_BALL_DROP",
        "ASTRONAUT_THROWS_A_WRENCH",
        "MUNCHHAUSEN",
        "NEWTONS_PENDULUM_COLLISIONS",
    ),
)
