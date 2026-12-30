"""The tree of theories (milestone A3): its data, the walk from a node to the Core Theory with its refusal (A19.7),
the mapping of the registry's Tiers 0, 1, 2 and 10, and the theory the compiler infers for three runs."""

import pytest

import physics.assumptions as registry
from physics.theories import mapping, tree
from simulation.language.analysis import regime

C = tree.C


def test_every_node_climbs_to_the_core_theory_and_every_term_has_a_source():
    for key, node in tree.NODES.items():
        assert tree.path(key)[-1] == tree.CORE
        for term in node.terms + node.idealizations:
            assert term.source and term.omitted and term.parameter.radius > 0.0
    assert tree.NODES[tree.CORE].stepped_by == () and "path integral" in tree.NODES[tree.CORE].action
    assert [g[0] for g in tree.GAPS] == ["neutrino masses", "dark matter", "the matter-antimatter asymmetry",
                                         "dark energy as a constant"]


def test_the_ball_drop_walks_to_the_root_with_every_correction_small():
    inference, _ = regime.for_program("worlds/tier0/BALL_DROP.scene")
    assert inference.node == tree.NEWTONIAN and inference.warning is None
    assert any("v/c ≤ 6.6e-8" in line for line in inference.lines)


def test_the_kepler_world_is_newtonian_within_its_step():
    inference, _ = regime.for_program("worlds/general/KEPLER_ORBIT.scene")
    assert inference.node == tree.NEWTONIAN
    assert any("v/c ≤ 2.7e-5" in line for line in inference.lines)


def test_a_particle_at_half_the_speed_of_light_is_judged_special_relativistic():
    inference, _ = regime.for_program("tests/language/fixtures/FAST_PARTICLE.scene")
    assert inference.node == tree.SPECIAL
    assert inference.lines[0].startswith("not Newtonian: v/c reaches 0.5")
    assert "names Newtonian" in inference.warning  # the program says theory newtonian


def test_a_newtonian_particle_past_the_speed_of_light_is_refused_by_a19_7():
    steps = tree.walk(tree.NEWTONIAN, [{"speed": 0.5 * C}])  # below the radius: the correction reported
    assert next(s for s in steps if s.term.parameter is tree.V_OVER_C).correction == pytest.approx(0.0625)
    with pytest.raises(tree.RegimeError, match="A19.7"):
        tree.walk(tree.NEWTONIAN, [{"speed": 0.0}, {"speed": 2.0 * C}])
    with pytest.raises(tree.RegimeError, match="A19.7"):  # Phi/c^2 at its radius 1/2, a horizon (A15a.1)
        tree.walk(tree.SPECIAL, [{"potential": 0.5 * C * C}])


def test_every_assumption_of_tiers_0_1_2_and_10_has_a_place_on_the_tree():
    ids = [a.id for a in registry.ASSUMPTIONS if a.id.split(".")[0] in ("A0", "A1", "A2", "A10")]
    assert ids and all(mapping.place(i) is not None for i in ids), [i for i in ids if mapping.place(i) is None]
    known = {a.id for a in registry.ASSUMPTIONS}
    assert set(mapping.FITTED_LAWS) <= known
    for kind, target in mapping.PLACES.values():
        if kind == mapping.LIMIT:
            child, parent = target
            assert tree.NODES[child].parent == parent


def test_verify_measures_the_fast_particle_newtonian_and_the_ball_drop_by_estimate():
    from simulation.language.analysis import regime
    text, _ = regime.verify_for_program("tests/language/fixtures/FAST_PARTICLE.scene")
    assert "chosen     Newtonian  (by measurement)" in text
    assert any(line.split()[:4] == ["Newtonian", "yes", "0", "9.37"] for line in text.splitlines())
    text, _ = regime.verify_for_program("worlds/tier0/BALL_DROP.scene")
    assert "(by estimate: no stepped neighbour)" in text
