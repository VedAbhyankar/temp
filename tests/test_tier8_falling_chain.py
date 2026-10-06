"""Tier 8's second trigger to leave: a hanging chain whose bottom falls at once.

Forty discs of 6.25 g, 0.25 kg in all, hang from a fixed point, each joined to the next
by a distance joint, at the heights the turns of an ideal slinky of 0.25 kg and 1 N/m
would have: the i-th gap from the bottom is i m g / (39 k), so the chain is 1.2275 m
long. At t = 0 the top joint is removed. A chain of rigid links in free fall carries no
tension, so every disc falls at g from the first step: the bottom disc has dropped 1 mm
at 14.27 ms, 12.28 mm at 0.05 s and 0.409 m at 0.2887 s. A real slinky's bottom hangs
still for about 0.3 s, until the news of the release arrives (R. C. Cross and
M. S. Wheatland, Am. J. Phys. 80, 1051 (2012)); an elastic chain's does too, for the
collapse time sqrt(M / (3 k)) = 0.2887 s (docs/tier_notes/tier9.md, "The falling
slinky").

The test asks the bottom disc to stay within 1 mm of its place for 0.25 s. Under Tier 8's
rigid joints it fails at the step after 14.27 ms. It is written in Tier 8's vocabulary as
its plan names it (`add_distance_joint`, `remove_joint`, each anchor a place in the
scene, on discs of 1 cm that pass through one another, since a joint turns what it holds): until Tier 8 is on main the
scene has no such call (AttributeError), and once Tier 8 lands it fails on its
assertion. Run on Tier 8 it fails sooner: at t = 1 ms the step refuses, since the
bottom link, 15.7 micrometres long, is shorter than the range ten passes over forty
joints leave on its ends, 18.6 micrometres (A8.8), and a joint whose ends may coincide
has no line to pull along. A strict expected failure: the push that crosses a body
within one step.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from simulation.scene import Scene, ValidationError

COUNT = 40
DISC = "0.00625"  # kg
G_OVER_K = 0.0982022 * 0.25  # m: the slinky's M g / k, with g = 9.82022 m/s^2 and k = 1 N/m


def heights():
    """Each disc's height above the bottom one: h_i = (M g / k) i (i + 1) / (2 * 39 * 40)."""
    return [G_OVER_K * i * (i + 1) / (2 * (COUNT - 1) * COUNT) for i in range(COUNT)]


@pytest.mark.xfail(
    strict=True,
    raises=(AttributeError, AssertionError, ValidationError),
    reason="Tier 8's joints are rigid: a push crosses the chain within the step it is applied",
)
def test_the_bottom_of_a_hanging_chain_stays_still_until_the_release_reaches_it():
    scene = Scene(step_size=decimal("0.0005", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_gravitation(False)  # the discs' pull on one another, 1e-15 of the Earth's, left out
    still = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    base = 1.0
    discs = [
        scene.add_rigid_body(
            f"Disc {i + 1}",
            Vector2(0.0 * METRE, decimal(f"{base + h:.9f}", METRE)),
            still,
            decimal(DISC, KILOGRAM),
            shapes.Disc(decimal("0.01", METRE)),
        )
        for i, h in enumerate(heights())
    ]
    for lower, upper in zip(discs, discs[1:]):
        scene.add_distance_joint(
            f"Link {lower.name}", lower.id, lower.particle.x, upper.id, upper.particle.x
        )
    scene.set_position_correction("projection")  # A8.7: each link held at its length
    top = discs[-1].particle.x
    scene.add_distance_joint("Top", discs[-1].id, top, anchor_second=top)
    scene.remove_joint("Top")
    start = discs[0].particle.x[1].value
    while scene.time.value < 0.25:
        scene.step()
        assert abs(discs[0].particle.x[1].value - start) < 0.001
