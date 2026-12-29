"""The simulation layer's assumptions of Tier 11, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/optics_assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_OPTICS = "simulation.mixins.optics"
_READ = "simulation.observables.optics_readings"
_BENCH = "simulation.mixins.wave_bench"
_SHEETS = "simulation.observables.wave_bench_sheets"
_TESTS = "tests/test_tier11d_scene.py::"
_BENCH_TESTS = "tests/test_tier11d_wave_bench.py::"
_TESTS7 = _BENCH_TESTS

ASSUMPTIONS = (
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
        "Air, water, N-BK7 and magnesium fluoride take their indices from the OPTICS dataset's "
        "formulas with their ranges (the modified Edlen equation, IAPWS R9-97, SCHOTT's "
        "Sellmeier constants, Dodge's equation); a "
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
    Assumption(
        "A11.82",
        "A wave bench's patterns are steady, monochromatic and one wavelength at a time",
        "Each pattern on a wave bench is the time-averaged intensity of a plane wave of one "
        "vacuum wavelength, in the steady state: the scene's clock changes nothing in it, and a "
        "pulse, a transient or a mixture of wavelengths is a set of such patterns, one per "
        "wavelength. A pattern is built once for the bench's what-ifs and kept until the bench "
        "changes.",
        [f"{_BENCH}.WaveBench.advance_to"],
        [f"{_BENCH_TESTS}test_a_steady_bench_ignores_the_clock_and_keeps_its_patterns"],
    ),
    Assumption(
        "A11.83",
        "Each pattern is built only in the regime its closed form holds in",
        "Two slits are Fraunhofer's pattern while the path error at the slits' far edge, "
        "pi ((d + a)/2)^2/(lambda L), stays below 0.1 rad. A slit and a disc need k z of 50 or "
        "more, and the disc's screen keeps J0's argument k a rho / z below 25. Light crosses a "
        "gap by tunnelling only past the critical angle. A call outside its regime is refused "
        "with the figure that failed.",
        [f"{_BENCH}.WaveBenchMixin.add_double_slit", f"{_BENCH}.WaveBenchMixin.add_disc",
         f"{_BENCH}.WaveBenchMixin.add_slit", f"{_BENCH}.WaveBenchMixin.add_gap"],
        [f"{_BENCH_TESTS}test_each_pattern_is_refused_outside_the_regime_of_its_closed_form"],
    ),
    Assumption(
        "A11.84",
        "A film is a pair of parallel faces at normal incidence; the flip can be switched off",
        "A film or coating is a lossless layer of one index at each wavelength between two "
        "media, seen at normal incidence, its two reflections added by Airy's sum. The what-if "
        '"no half-wave flip" gives each face the positive sign of its Fresnel coefficient, '
        "which moves Newton's dark centre to a bright one and a soap film's black top to a "
        "bright one; it is flagged in every reading of the bench.",
        [f"{_BENCH}.WaveBenchMixin.set_bench_what_if", f"{_SHEETS}.film_function"],
        [f"{_BENCH_TESTS}test_the_flip_makes_newtons_centre_dark_and_its_removal_makes_it_bright"],
    ),
    Assumption(
        "A11.85",
        "A probe reads the closed form; a fringe is found by golden-section search",
        "A probe on a bench's screen reads each curve's closed form at its place; the screen "
        "is the span the experiment was given. A ring or a fringe is found by golden-section "
        "search on the curve inside a bracket that holds one maximum, to 1e-6 of the bracket; "
        "the bracket's half-width is added to the figure's range. A curve is sampled at 201 "
        "places (161 for a slit), in floats, to be drawn; every figure read from the "
        "experiment is a Quantity from the engine.",
        [f"{_BENCH}.WaveBenchMixin.move_probe", f"{_SHEETS}._golden"],
        [f"{_BENCH_TESTS}test_a_probe_reads_the_closed_form_and_stays_on_the_screen"],
    ),
    Assumption(
        "A11.86",
        "A path of least time crosses a straight boundary at two typed speeds",
        "A path of least time runs straight in each of two regions on either side of a straight "
        "boundary, at a typed speed in each, labelled chosen: a lifeguard's on sand and in "
        "water. It crosses where the optical length with slowness 1/speed for the index is "
        "stationary, found by the engine's bisection with a proven range. Its ends must lie "
        "surely on opposite sides of the boundary; a move that breaks this is refused and "
        "leaves the path where it was.",
        [f"{_OPTICS}.OpticsMixin.add_fermat_path", f"{_OPTICS}.OpticsMixin.move_fermat_point"],
        [f"{_TESTS7}test_a_path_of_least_time_bends_by_snells_law_with_the_speeds_for_indices"],
    ),
    Assumption(
        "A11.87",
        "A charge moves at a constant speed on a straight line through a uniform medium",
        "A charge on a wave bench leaves a wavelet at each point of a straight path, each "
        "spreading at c/n, and the wavelets add on a cone only where n v / c exceeds one: "
        "cos(theta) = c / (n v). A speed at or above c in a vacuum is refused; a speed below "
        "c/n leaves nested wavelets and no cone, which the reading says in a figure.",
        [f"{_BENCH}.WaveBenchMixin.add_charge", f"{_SHEETS}.charge"],
        [f"{_BENCH_TESTS}test_a_charge_faster_than_light_in_water_leaves_a_cone_the_wavelets_touch"],
    ),
)

TIER = 11
LAYER = "simulation"
