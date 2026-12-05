"""Tier 14c, slice 12: three spin one-half particles in the GHZ state (A14c.4, A14c.5).

Trigger (docs/project/plans/archive/phase_a_rest.md, slice 12): two spins and CHSH show a violation only in statistics,
over many pairs. With three spins in the GHZ state, a local-realist assignment of +1 or -1 to sigma_x and
sigma_y on each spin cannot match the four products XXX, XYY, YXY and YYX in a single run of each setting,
and 14c's two-spin code has no way to state that. These tests state it: the quantum values as proven
ranges, the local assignments that fit (none), and Mermin's sum with its local bound 2 against 4.
"""

import itertools

import pytest

from physics.quantum.spin.ghz import (
    expectation_of,
    ghz_state,
    local_assignments_fitting,
    local_mermin_bound,
    local_tally,
    triple_probabilities,
    local_values,
    mermin_expectation,
    quantum_sign,
)

QUANTUM = {"XXX": 1, "XYY": -1, "YXY": -1, "YYX": -1}


def _encloses(disc, target):
    return disc.re - disc.radius <= target <= disc.re + disc.radius


def test_the_ghz_state_has_amplitude_one_over_root_two_on_000_and_111():
    state = ghz_state()
    assert len(state) == 8
    for index, component in enumerate(state):
        if index in (0, 7):
            assert _encloses(component, 2 ** -0.5)
            assert component.radius < 1e-15
        else:
            assert component.re == 0.0 and component.im == 0.0 and component.radius == 0.0


@pytest.mark.parametrize("name", sorted(QUANTUM))
def test_each_product_has_its_quantum_value_inside_a_range_of_width_below_1e_12(name):
    value = expectation_of(name, ghz_state())
    assert _encloses(value, QUANTUM[name]), f"{name} range misses {QUANTUM[name]}"
    assert value.radius < 1e-12
    assert abs(value.im) <= value.radius
    assert quantum_sign(value) == QUANTUM[name]


def test_no_local_assignment_matches_the_four_products_in_a_single_run():
    assert local_assignments_fitting(QUANTUM) == []


def test_the_local_products_obey_the_identity_that_forces_xxx_to_minus_one():
    for x in itertools.product((1, -1), repeat=3):
        for y in itertools.product((1, -1), repeat=3):
            values = local_values(x, y)
            assert values["XYY"] * values["YXY"] * values["YYX"] == values["XXX"]


def test_mermin_sum_is_four_in_quantum_mechanics_and_at_most_two_locally():
    quantum = mermin_expectation(ghz_state())
    assert _encloses(quantum, 4)
    assert quantum.radius < 1e-12
    assert local_mermin_bound() == 2


def test_the_64_local_assignments_match_one_or_three_of_the_four_products_and_never_all_four():
    assert local_tally() == {0: 0, 1: 32, 2: 0, 3: 32, 4: 0}


@pytest.mark.parametrize("setting", ["XXX", "XYY", "YXY", "YYX"])
def test_the_triple_outcome_probabilities_sum_to_one_in_each_setting(setting):
    assert abs(sum(triple_probabilities(setting).values()) - 1.0) < 1e-12
