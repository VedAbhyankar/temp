"""The simulation layer's assumptions of Tier 12, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/gas_assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_GASES = "simulation.mixins.gases"
_READ = "simulation.observables.gas_readings"
_PRESETS = "simulation.presets.tier12_gas"
_P = "tests/test_tier12_gas_presets.py::test_"
_T = "tests/test_tier12_scene_gas.py::test_"

ASSUMPTIONS = (
    Assumption(
        "A12.23",
        "A gas starts from its seed",
        "A gas's places are drawn from its seed by random sequential addition, each centre a "
        "radius clear of the walls and a diameter clear of every other, and its velocities "
        "from a second stream of the same seed, a Maxwellian draw scaled so that the "
        "temperature is the one asked; a box too dense for the method is refused, "
        "and a reset rebuilds the gas bit for bit.",
        [f"{_GASES}._placed", f"{_GASES}._velocity", f"{_GASES}.SceneGas.build",
         f"{_GASES}.GasesMixin.add_gas", f"{_GASES}.GasesMixin._reset_gases"],  # fmt: skip
        [f"{_T}a_gas_reset_runs_again_bit_for_bit", f"{_T}a_box_too_dense_is_refused"],
    ),
    Assumption(
        "A12.26",
        "A gas keeps the scene's clock",
        "At the end of every step each gas takes every event up to the scene's new time "
        "exactly; between steps it holds no event of its own.",
        [f"{_GASES}.GasesMixin._advance_gases"],
        [f"{_T}a_gas_reset_runs_again_bit_for_bit"],
    ),
    Assumption(
        "A12.28",
        "Readings say proven or statistical",
        "The temperature of an isolated gas is proven from its energy at the start; every "
        "average over a run, a pressure, a temperature between thermal walls, a distribution "
        "of speeds, is labelled statistical and carries its verdict against its prediction.",
        [f"{_READ}.temperature"],
        [f"{_T}the_readings_label_what_is_proven_and_what_is_statistical"],
    ),
    Assumption(
        "A12.30",
        "A gas fills a plane or space",
        "A gas needs a scene of two or three axes; in space the sandbox draws its projection "
        "on the plane of x and y, and its readings are its own.",
        [f"{_GASES}.GasesMixin.add_gas"],
        [f"{_T}a_box_too_dense_is_refused"],
    ),
    Assumption(
        "A12.40",
        "A figure of arbitrary scale is set beside a theory in its own units",
        "A beam's intensity is printed in units of the experimenter's own, and its speed in "
        "units of the speed of its maximum, as read here: a theory is set beside it with its maximum put "
        "where the figure's reads, 20 at the reduced velocity 1, and the figure's maximum "
        "must read that within three standard uncertainties. The two scales are read "
        "from the figure: each theory's peak is put at V = 1, which fixes "
        "its oven temperature from the data, so the comparison tests the curve's shape and "
        "leaves the oven's temperature untested.",
        [f"{_PRESETS}.miller_kusch_evidence"],
        [f"{_P}the_selectors_factor_of_v_makes_the_beam_follow_miller_and_kusch_and_v_cubed_fails",
         f"{_P}all_51_points_lie_within_3_sigma_of_v_to_the_fourth_and_35_beyond_it_of_v_cubed"],  # fmt: skip
    ),
)

TIER = 12
LAYER = "simulation"
