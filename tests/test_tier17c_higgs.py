"""Tier 17c's abelian Higgs slice (slice 27, 17c.8 onward): a charged scalar on the sites of
17c.3's lattice, coupled to the U(1) links by the gauge-covariant hopping term.

The trigger, in Tier 17c.3's vocabulary: the U(1) links of u1_lattice hold a gauge field, and
nothing in the module gives its gauge-invariant correlators a scale. The Wilson line between two
sites carries a gauge-variant end point unless a field sits there; without a scalar to couple,
the only gauge-invariant objects are the plaquettes, and their correlations are not a screening
length. A charged scalar whose potential's minimum lies away from zero is what gives the field a
mass in the continuum; on the lattice the first step is the scalar's hop along a link, and the
gauge-invariant correlator Re(phi_x^* W phi_{x+r}) along the line must then fall with r where the
scalar is absent it does not.

The first test below fails: the module higgs.py, which holds the scalar, does not yet exist.
"""

import random

from engine.tier17c_lattice import higgs


def test_a_charged_scalar_gives_the_gauge_invariant_line_a_screening_length_and_none_without_it():
    # A 6 by 6 torus at beta = 1. With the scalar decoupled (kappa = 0) the Wilson line's
    # correlator between the scalar's end points is zero; with the hopping (kappa = 1.5) it is
    # positive at distance 1 and falls with distance.
    decoupled = higgs.run(6, 1.0, 0.0, 1.2, 0.9, sweeps=300, settle=200,
                          uniforms=random.Random(1).random, seed=1, rmax=3)
    coupled = higgs.run(6, 1.0, 1.5, 1.2, 0.9, sweeps=300, settle=200,
                        uniforms=random.Random(2).random, seed=2, rmax=3)
    free = [higgs.correlator_estimate(decoupled, r) for r in (1, 2, 3)]
    tied = [higgs.correlator_estimate(coupled, r) for r in (1, 2, 3)]
    assert all(abs(e.mean) <= 3.0 * e.error for e in free)
    assert tied[0].mean > 3.0 * tied[0].error
    assert tied[0].mean > tied[2].mean
