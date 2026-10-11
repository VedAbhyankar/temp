"""The simulation's assumptions for Tier 11d's optical tables, in the engine's form; their ids
follow the engine's, from A11.77 (engine/tier11d_optics/assumptions.py)."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_OPTICS = "simulation.optics"
_READ = "simulation.optics_readings"
_TESTS = "tests/test_tier11d_scene.py::"

TIER11D_SCENE_ASSUMPTIONS = (
    Assumption(
        "A11.77",
        "Light leaves at time zero; its paths stand and its front moves at c/n",
        "An optical table's rays leave their sources when the table is added. Each path is "
        "traced once, through the elements as they stand, and its front at time t is where its "
        "optical length sum(n L) reaches c t: the phase speed c/n. A pulse's envelope moves at "
        "the group speed c/n_g, read beside it. Light crosses a metre of air in 3.336 ns, so "
        "for a table moved by hand the paths are the steady state.",
        [f"{_OPTICS}.OpticalTable.advance_to", f"{_READ}.front"],
        [f"{_TESTS}test_a_front_crosses_a_glass_slab_later_by_n_minus_one_times_its_width"],
    ),
    Assumption(
        "A11.78",
        "A medium is a dataset's or a typed index labelled chosen",
        "Air, water and N-BK7 take their indices from the OPTICS dataset's formulas with their "
        "ranges (the modified Edlen equation, IAPWS R9-97, SCHOTT's Sellmeier constants); a "
        "typed index is labelled chosen. Two what-ifs bend the laws, each flagged in the "
        "readings: a negative index (A11.71), and indices held at 589.3 nm, light without "
        "colours.",
        [f"{_OPTICS}.medium", f"{_OPTICS}.OpticsMixin.set_optics_what_if"],
        [f"{_TESTS}test_a_medium_is_a_datasets_or_a_chosen_index_and_a_what_if_is_named"],
    ),
    Assumption(
        "A11.79",
        "Elements on a table do not overlap",
        "Each element is held in a circle about its centre; two whose circles may meet are "
        "refused, since the medium where they overlap would be ambiguous and a ray could meet "
        "a surface from a side whose index it does not carry.",
        [f"{_OPTICS}.OpticsMixin._place"],
        [f"{_TESTS}test_two_elements_that_would_overlap_are_refused"],
    ),
    Assumption(
        "A11.80",
        "Air over a hot road is layered, linear in temperature, dry",
        "The road's air runs from the road's temperature to the air's, linear in height across "
        "a layer, uniform above; each of its 1 to 64 strata has n^2 linear in height between "
        "the modified Edlen equation's indices at its edges, for dry air at 101 325 Pa. The "
        "equation's error, common to the layers, scales each difference of index by at most "
        "7e-4 of itself.",
        [f"{_OPTICS}.OpticsMixin.add_hot_road", f"{_OPTICS}.HotRoad.__init__"],
        [f"{_TESTS}test_air_over_a_hot_road_turns_a_grazing_ray_back_as_the_closed_form_says"],
    ),
)
