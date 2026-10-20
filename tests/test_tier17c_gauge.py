"""Tier 17c's gauge slice (17c.3): U(1) link variables on a periodic lattice, Wilson's action,
gauge invariance, Metropolis updates and the topological charge.

The trigger, in Tier 17c's vocabulary: 17c's lattices hold Ising spins, one of two values each,
on the sites. A field coupled to a gauge field lives on the links between sites, each carrying an
angle theta with U = exp(i theta). Tier 17c has no link variables, so the action of a gauge field
cannot be written, and the statement that it is unchanged by a gauge transformation cannot be
checked. The first test below fails on that account: the module that holds the links does not yet
exist.
"""

import math
import random

from engine.tier17c_lattice import u1_lattice as u1


def test_a_gauge_transformation_leaves_the_wilson_action_unchanged():
    rng = random.Random(3)
    side, beta = 4, 2.0
    links = u1.random_links(side, rng)
    alpha = [rng.uniform(-math.pi, math.pi) for _ in range(side * side)]
    before = u1.wilson_action(links, side, beta)
    after = u1.wilson_action(u1.gauge_transform(links, side, alpha), side, beta)
    assert abs(after - before) <= 1e-12 * side * side * beta
