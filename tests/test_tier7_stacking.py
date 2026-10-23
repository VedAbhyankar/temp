"""Tier 7's trigger to leave: three boxes stacked on a floor.

Three 1 kg boxes, 0.4 m by 0.2 m, stand one on another on a floor on the Earth,
with e = 0, and should rest there for good. Tier 7 solves each step's contacts
afresh, one point after another for ten passes, with no memory of the step
before. Measured at 1 ms steps (THREE_BOX_STACK): in 200 steps the top box sinks
0.506 mm and tilts 1.21 mrad, every box turning from the first step, since the
first point of each pair is solved before the second; and each step's contact,
declared as a new impact found a step late, widens the ranges until at step 246
they can no longer place the boxes and the step refuses (A7.19).

This test asks Tier 7 for warm starting, the impulses of the step before kept and
applied first, as Tier 8's contact constraints do, and for the top box to rest
within a hundredth of a millimetre for a second. It failed with Tier 7's
vocabulary, a scene having no warm starting to turn on. Tier 8 passes it: the top
box sinks 4.7 micrometres in the first step, the step's pull acting before any
contact force has been found, and then rests, each step starting from the impulses
of the step before.

The range asked, 1e-5 m, was set before the range was measured; the nominal height
keeps it (Tier 8's plan, decision Q2). The range itself is checked against the bound
derived from its terms (engine/tier8_constraints/budget.py; docs/tier_notes/tier8.md,
"Why the stack's range stays near 3e-5 m"): each step's velocity width carried by
Euler's step, Euler's error with the acceleration known to the pull's range and the
carried force's residual of two steps (A8.10), the pull's variation over the step
(A5.28), and the solve's widening beyond Euler's (A8.8). The run's 2.876e-5 m lies
below the derived bound by a ratio of 1.0000007: the run's range is these terms and
nothing else. The derivation found the engine's fault that had made it 4.12e-5 m: the
widening subtracted the lower end of |a|'s range, below zero where a's range holds zero.
The earlier caps, 3e-5, 4e-5 and 4.2e-5 m, each set on a measured value, are retired
(docs/tier_notes/tier7.md, "Re-openings").
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier8_constraints.budget import StepTerms, place_range
from simulation.scene import Scene

GRADIENT = 2.0 * 9.83 / 6.3e6  # 1/s^2: the Earth's pull changes by at most 2 g / r a metre (A5.28)
REACH = 1e-2  # m: how far a step's region may reach from where it began, checked at each step


def _stack():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(0.0 * DIMENSIONLESS)
    scene.add_static_body("Floor", Vector2(0.0 * METRE, decimal("-0.5", METRE)),
                          shapes.Box(decimal("4", METRE), decimal("1", METRE)))  # fmt: skip
    boxes = [
        scene.add_rigid_body(name, Vector2(0.0 * METRE, decimal(y, METRE)),
                             Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                             decimal("1", KILOGRAM),
                             shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)))  # fmt: skip
        for name, y in (("Box 1", "0.1"), ("Box 2", "0.3"), ("Box 3", "0.5"))
    ]
    scene.set_warm_starting(True)  # Tier 8's: each contact's impulse carried to the next step
    return scene, boxes


def test_three_stacked_boxes_rest_for_a_second_within_a_hundredth_of_a_millimetre():
    scene, boxes = _stack()
    scene.stop_at_time(decimal("1", SECOND))
    top = boxes[2]
    dt = scene.step_size.value
    start = top.particle.x[1].radius
    residuals = [0.0, 0.0]  # e_(n-1), e_(n-2): what the last two solves left on the top box
    steps = []
    stopped = False
    while not stopped:
        before, x0 = top.particle.v[1], top.particle.x
        pull = scene.gravity_on(top.id)[1].radius
        scene.step()
        stopped = scene.stopped
        after, a = top.particle.v[1], top.particle.a[1]
        moved = max(
            abs(p.value - q.value) + p.radius + q.radius for p, q in zip(x0, top.particle.x)
        )
        assert moved + 1e-5 < REACH  # A5.28: the region, widened by |a| dt^2 < 1e-5 m, within REACH
        variation = 2.0 * pull + GRADIENT * REACH  # A5.28: the pull's range at both ends; its slope
        steps.append(StepTerms(before.radius, after.radius, a.value, pull, sum(residuals), variation,
                               after.value - before.value, top.particle.x[1].value))  # fmt: skip
        undone = scene.constraint_state().undone.get(top.id, (0.0, 0.0, 0.0))
        residuals = [undone[1], residuals[0]]  # A8.10: the force carried next is known to both
    y = top.particle.x[1]
    bound = place_range(dt, start, steps)[0]
    assert len(steps) == 1000 and abs(y.value - 0.5) < 1e-5
    assert y.radius <= bound  # the run's range, within the range derived from its terms
    assert bound - y.radius <= 1e-5 * y.radius  # and those terms are all of it
