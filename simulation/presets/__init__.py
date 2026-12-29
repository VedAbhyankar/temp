"""Presets: named, complete scenes demonstrating each tier's physics.

A preset is a plain function of a fresh Scene that builds it with the Scene's
public methods alone: the calls the sandbox's controls make one at a time,
made several in a row. Loading a preset replaces the current scene. Each has
an explainer, explainers/<KEY>.md, whose code builds the very same scene.
"""

from simulation.presets.preset import (
    EXPLAINERS,
    SAVED_RUNS,
    SHOWS,
    VIEWS,
    Preset,
    SavedRun,
)
from simulation.presets.tier0 import TIER0_PRESETS
from simulation.presets.tier0_thought import TIER0_THOUGHT_PRESETS
from simulation.presets.tier0_history import TIER0_HISTORY_PRESETS
from simulation.presets.tier0_worlds import TIER0_WORLDS_PRESETS
from simulation.presets.tier0_stop01 import TIER0_STOP01_PRESETS
from simulation.presets.tier1 import TIER1_PRESETS
from simulation.presets.tier1_thought import TIER1_THOUGHT_PRESETS
from simulation.presets.tier1_curvilinear import TIER1_CURVILINEAR_PRESETS
from simulation.presets.tier1_mast import TIER1_MAST_PRESETS
from simulation.presets.tier1_folio import TIER1_FOLIO_PRESETS
from simulation.presets.tier1_handedness import TIER1_HANDEDNESS_PRESETS
from simulation.presets.tier1_worlds import TIER1_WORLDS_PRESETS
from simulation.presets.tier0_bends import TIER0_BENDS_PRESETS
from simulation.presets.tier1_bends import TIER1_BENDS_PRESETS
from simulation.presets.tier1_stop01 import TIER1_STOP01_PRESETS
from simulation.presets.tier1_families import TIER1_FAMILY_PRESETS
from simulation.presets.tier2 import TIER2_PRESETS
from simulation.presets.tier2_thought import TIER2_THOUGHT_PRESETS
from simulation.presets.tier3 import TIER3_PRESETS
from simulation.presets.tier3_thought import TIER3_THOUGHT_PRESETS
from simulation.presets.tier3_history import TIER3_HISTORY_PRESETS
from simulation.presets.tier4 import TIER4_PRESETS
from simulation.presets.tier4_thought import TIER4_THOUGHT_PRESETS
from simulation.presets.tier4_rockets import TIER4_ROCKET_PRESETS
from simulation.presets.tier5 import TIER5_PRESETS
from simulation.presets.tier5_newton import TIER5_NEWTON_PRESETS
from simulation.presets.tier5_newton_2 import TIER5_NEWTON_2_PRESETS
from simulation.presets.tier5_surface import TIER5_SURFACE_PRESETS
from simulation.presets.tier5_predictions import PREDICTION_PRESETS
from simulation.presets.tier5_neptune import NEPTUNE_PRESETS
from simulation.presets.tier5_thought import TIER5_THOUGHT_PRESETS
from simulation.presets.tier5_tides import TIER5_TIDE_PRESETS
from simulation.presets.tier5_oblate import TIER5_OBLATE_PRESETS
from simulation.presets.tier5_phase import TIER5_PHASE_PRESETS
from simulation.presets.tier5_capture import TIER5_CAPTURE_PRESETS
from simulation.presets.tier6 import TIER6_PRESETS
from simulation.presets.tier6_3d import TIER6_3D_PRESETS
from simulation.presets.tier6_thought import TIER6_THOUGHT_PRESETS
from simulation.presets.tier7 import TIER7_PRESETS
from simulation.presets.tier10 import TIER10_PRESETS
from simulation.presets.tier8 import TIER8_PRESETS
from simulation.presets.tier7_ice import TIER7_ICE_PRESETS
from simulation.presets.tier8_history import TIER8_HISTORY_PRESETS
from simulation.presets.tier11a import TIER11A_PRESETS
from simulation.presets.tier11a_history import TIER11A_HISTORY_PRESETS
from simulation.presets.tier12_bent import TIER12_BENT_PRESETS
from simulation.presets.tier12_brownian import TIER12_BROWNIAN_PRESETS
from simulation.presets.tier12_transport import TIER12_TRANSPORT_PRESETS
from simulation.presets.tier12_einstein import TIER12_EINSTEIN_PRESETS
from simulation.presets.tier12_fluctuations import TIER12_FLUCTUATION_PRESETS
from simulation.presets.tier12_trigger import TIER12_TRIGGER_PRESETS
from simulation.presets.tier12_counting import TIER12_COUNTING_PRESETS
from simulation.presets.tier11b import TIER11B_PRESETS
from simulation.presets.tier11c import TIER11C_PRESETS
from simulation.presets.tier11c_look_back import TIER11C_LOOK_BACK_PRESETS
from simulation.presets.tier11d import TIER11D_PRESETS
from simulation.presets.tier11d_bench import TIER11D_BENCH_PRESETS
from simulation.presets.tier17a import TIER17A_PRESETS
from simulation.presets.tier12_demon import TIER12_DEMON_PRESETS
from simulation.presets.tier12_engines import TIER12_ENGINE_PRESETS
from simulation.presets.tier12_fluids import TIER12_FLUID_PRESETS
from simulation.presets.tier12_ising import TIER12_ISING_PRESETS
from simulation.presets.tier17c_criticality import TIER17C_PRESETS
from simulation.presets.tier17c_phi4 import TIER17C_PHI4_PRESETS
from simulation.presets.tier17c_higgs import TIER17C_HIGGS_PRESETS
from simulation.presets.tier12_gas import TIER12_GAS_PRESETS
from simulation.presets.tier12_piston import TIER12_PISTON_PRESETS
from simulation.presets.tier9 import TIER9_PRESETS
from simulation.presets.tier9_collisions import TIER9_COLLISION_PRESETS
from simulation.presets.tier9_drag import TIER9_DRAG_PRESETS
from simulation.presets.tier7_billiards import TIER7_BILLIARDS_PRESETS, TIER8_BILLIARDS_PRESETS
from simulation.presets.tier7_universes import TIER7_UNIVERSE_PRESETS
from simulation.presets.universes import UNIVERSE_PRESETS
from simulation.presets.tier13a_diffusion import TIER13A_PRESETS
from simulation.presets.tier13a_flow import TIER13A_FLOW_PRESETS
from simulation.presets.tier13a_universes import TIER13A_UNIVERSE_PRESETS
from simulation.presets.tier13a_channel import TIER13A_CHANNEL_PRESETS
from simulation.presets.tier13a_cylinder import TIER13A_CYLINDER_PRESETS
from simulation.presets.tier13b import TIER13B_PRESETS
from simulation.presets.tier14a import TIER14A_PRESETS
from simulation.presets.tier14a_scene import TIER14A_SCENE_PRESETS
from simulation.presets.tier14b import TIER14B_PRESETS
from simulation.presets.tier16a import TIER16A_PRESETS
from simulation.presets.tier17b import TIER17B_PRESETS
from simulation.presets.tier14c import TIER14C_PRESETS
from simulation.presets.tier14d_statistics import TIER14D_PRESETS
from simulation.presets.tier14e import TIER14E_PRESETS
from simulation.presets.tier14b_orbitals import TIER14B_ORBITAL_PRESETS
from simulation.presets.tier14b_series import TIER14B_SERIES_PRESETS
from simulation.presets.tier14b_zeeman import TIER14B_ZEEMAN_PRESETS
from simulation.presets.tier14e_chains import TIER14E_CHAIN_PRESETS
from simulation.presets.tier14e_solar import TIER14E_SOLAR_PRESETS
from simulation.presets.tier15a import TIER15A_PRESETS
from simulation.presets.tier15b import BLACK_HOLE_PRESETS, TIER15B_PRESETS
from simulation.presets.tier15c import TIER15C_PRESETS
from simulation.presets.tier15d import TIER15D_PRESETS
from simulation.presets.tier16b_fine_structure import TIER16B_PRESETS
from simulation.presets.tier16c_thomas import TIER16C_PRESETS
from simulation.presets.tier17d_standard_model import TIER17D_PRESETS
from simulation.presets.tier17d_mixing import TIER17D_MIXING_PRESETS
from simulation.presets.tier18a import TIER18A_PRESETS
from simulation.presets.tier18a_expansion import TIER18A_EXPANSION_PRESETS
from simulation.presets.tier18c import TIER18C_PRESETS
from simulation.presets.tier18d import TIER18D_PRESETS
from simulation.presets.tier19_stars import TIER19_PRESETS
from simulation.scene import Scene

ALL = (
    TIER0_PRESETS
    + TIER0_THOUGHT_PRESETS
    + TIER0_HISTORY_PRESETS
    + TIER0_WORLDS_PRESETS
    + TIER0_STOP01_PRESETS
    + TIER1_PRESETS
    + TIER1_THOUGHT_PRESETS
    + TIER1_CURVILINEAR_PRESETS
    + TIER1_MAST_PRESETS
    + TIER1_FOLIO_PRESETS
    + TIER1_HANDEDNESS_PRESETS
    + TIER1_WORLDS_PRESETS
    + TIER0_BENDS_PRESETS
    + TIER1_BENDS_PRESETS
    + TIER1_STOP01_PRESETS
    + TIER1_FAMILY_PRESETS
    + TIER2_PRESETS
    + TIER2_THOUGHT_PRESETS
    + TIER3_PRESETS
    + TIER3_THOUGHT_PRESETS
    + TIER3_HISTORY_PRESETS
    + TIER4_PRESETS
    + TIER4_THOUGHT_PRESETS
    + TIER4_ROCKET_PRESETS
    + TIER5_PRESETS
    + TIER5_SURFACE_PRESETS
    + PREDICTION_PRESETS
    + NEPTUNE_PRESETS
    + TIER5_NEWTON_PRESETS
    + TIER5_NEWTON_2_PRESETS
    + TIER5_THOUGHT_PRESETS
    + TIER5_TIDE_PRESETS
    + TIER5_OBLATE_PRESETS
    + TIER5_PHASE_PRESETS
    + TIER5_CAPTURE_PRESETS
    + TIER6_PRESETS
    + TIER6_3D_PRESETS
    + TIER6_THOUGHT_PRESETS
    + TIER7_PRESETS
    + TIER8_PRESETS
    + TIER7_ICE_PRESETS
    + TIER8_HISTORY_PRESETS
    + TIER11A_PRESETS
    + TIER11A_HISTORY_PRESETS
    + TIER9_PRESETS
    + TIER9_COLLISION_PRESETS
    + TIER9_DRAG_PRESETS
    + TIER7_BILLIARDS_PRESETS
    + TIER8_BILLIARDS_PRESETS
    + TIER7_UNIVERSE_PRESETS
    + TIER11B_PRESETS
    + TIER11C_PRESETS
    + TIER11C_LOOK_BACK_PRESETS
    + TIER11D_PRESETS
    + TIER11D_BENCH_PRESETS
    + TIER17A_PRESETS
    + TIER10_PRESETS
    + TIER12_GAS_PRESETS
    + TIER12_PISTON_PRESETS
    + TIER12_ENGINE_PRESETS
    + TIER12_COUNTING_PRESETS
    + TIER12_FLUID_PRESETS
    + TIER12_DEMON_PRESETS
    + TIER12_ISING_PRESETS
    + TIER17C_PRESETS
    + TIER17C_PHI4_PRESETS
    + TIER17C_HIGGS_PRESETS
    + TIER12_BROWNIAN_PRESETS
    + TIER12_BENT_PRESETS
    + TIER12_TRANSPORT_PRESETS
    + TIER12_EINSTEIN_PRESETS
    + TIER12_FLUCTUATION_PRESETS
    + TIER12_TRIGGER_PRESETS
    + UNIVERSE_PRESETS
    + TIER13A_PRESETS
    + TIER13A_FLOW_PRESETS
    + TIER13A_UNIVERSE_PRESETS
    + TIER13A_CHANNEL_PRESETS
    + TIER13A_CYLINDER_PRESETS
    + TIER13B_PRESETS
    + TIER14A_PRESETS
    + TIER14A_SCENE_PRESETS
    + TIER14B_PRESETS
    + TIER16A_PRESETS
    + TIER17B_PRESETS
    + TIER14C_PRESETS
    + TIER14D_PRESETS
    + TIER14E_PRESETS
    + TIER14B_SERIES_PRESETS
    + TIER14B_ZEEMAN_PRESETS
    + TIER14B_ORBITAL_PRESETS
    + TIER14E_CHAIN_PRESETS
    + TIER14E_SOLAR_PRESETS
    + TIER15A_PRESETS
    + TIER15B_PRESETS
    + BLACK_HOLE_PRESETS
    + TIER15C_PRESETS
    + TIER15D_PRESETS
    + TIER16B_PRESETS
    + TIER16C_PRESETS
    + TIER17D_PRESETS
    + TIER17D_MIXING_PRESETS
    + TIER18A_PRESETS
    + TIER18A_EXPANSION_PRESETS
    + TIER18C_PRESETS
    + TIER18D_PRESETS
    + TIER19_PRESETS
)

# The tiers whose presets are built from their programs, worlds/tierT/KEY.scene, through Preset.from_program, with no
# Python build function (language_spec.md 11.4, M14); tests/test_architecture.py fails a preset of these tiers that has one.
CUT_OVER = ("0", "1", "2", "3", "4", "5", "6", "7")

from simulation.presets import evidence_kept as _evidence_kept  # noqa: E402

_evidence_kept.wire_registry(ALL)

__all__ = ["ALL", "CUT_OVER", "Preset", "find_preset", "load"]


def find_preset(key):
    """The preset with this key, "BALL_DROP"; KeyError if there is none."""
    for preset in ALL:
        if preset.key == key:
            return preset
    raise KeyError(f"no preset {key!r}")


def load(preset):
    """A fresh scene, built by the preset: of one axis, until the preset sets
    two or three."""
    scene = Scene()
    preset.build(scene)
    return scene
