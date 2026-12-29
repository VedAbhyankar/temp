"""Tier 13a.1, the dye in a stream: the periodic ends (A13a.1.2), the split step of advection and
diffusion, and the preset DYE_IN_A_STREAM, whose walkers drift with the current and spread as
DYE_SPREADS does.

The current's speed is illustrative (1 mm/s); see the preset's explainer.
"""

import math
import re

import pytest

from mathematics.core import quantity
from physics.thermodynamics.units import KELVIN, PASCAL_SECOND
from simulation import presets
from simulation.observables import readings
from simulation.presets.tier13a_diffusion import TIER13A_PRESETS
from simulation.scene import Scene

U = 1e-3  # m/s, illustrative
DX = 2e-5  # m, as in 13a.0 and 13a.1
D = 4.25e-10  # m^2/s, fluorescein in water (Culbertson et al. 2002)
DT = 0.01  # s: C = U DT / DX = 0.5


def _run_to(scene, seconds):
    while scene.time.value < seconds - 1e-9:
        scene.step()
    return scene


def _walkers(scene):
    """The scene's Brownian grains: the walkers, beside the dye grid."""
    [walkers] = [s for s in scene.systems() if s.kind == "brownian grains"]
    return walkers


def test_the_periodic_ends_carry_the_dye_across_the_seam_and_keep_it():
    from physics.continuum import advection

    # A13a.1.2: the dye leaving the last place re-enters the first. At C = 1 all the dye in the last
    # place reaches the first in one step; a run at C = 1/2 across the seam keeps its mass.
    n = 20
    c = [0.0] * n
    c[-1] = 1.0
    out = advection.upwind_step(c, U, DX, DX / U)
    assert out[0] == pytest.approx(1.0, abs=1e-15)
    assert sum(out) == pytest.approx(1.0, rel=1e-12)
    straddle = [0.0] * n
    straddle[-2:] = [0.5, 0.5]
    straddle[:2] = [0.25, 0.25]
    run = advection.run(straddle, U, DX, 0.5 * DX / U, 40)
    assert sum(run) == pytest.approx(sum(straddle), rel=1e-12)


def test_the_split_step_is_one_advection_step_then_one_diffusion_step():
    from physics.continuum import advection, diffusion

    # Operator splitting: one upwind advection step, then one Crank-Nicolson diffusion step at the
    # diffusion number of 13a.0.
    x = diffusion.positions(601, DX)
    c0 = [math.exp(-((xi + 2.5e-3) ** 2) / (2 * 3e-4**2)) for xi in x]
    split = advection.split_step(c0, U, D, DX, DT)
    r = diffusion.diffusion_number(D, DT, DX)
    expected = diffusion.crank_nicolson_step(advection.upwind_step(c0, U, DX, DT), r)
    assert split == pytest.approx(expected, abs=1e-15)


def test_the_stream_preset_is_registered_and_its_walkers_drift_with_the_current():
    preset = presets.find_preset("DYE_IN_A_STREAM")
    assert preset in TIER13A_PRESETS
    scene = _run_to(presets.load(preset), 15.0)
    walkers = _walkers(scene)
    assert walkers.count == 10000
    # The walkers' centre is at u t: 15 mm after 15 s, to the walkers' sampling noise (about
    # 113 um / sqrt(10 000) = 1.1 um, so 5 um allows four standard errors).
    centre = sum(p.components[0].value for p in walkers.places) / walkers.count
    assert centre == pytest.approx(U * 15.0, abs=5e-6)


def test_the_stream_walkers_spread_about_their_centre_as_in_the_still_water_preset():
    scene = _run_to(presets.load(presets.find_preset("DYE_IN_A_STREAM")), 15.0)
    walkers = _walkers(scene)
    # The mean square about the moving centre is 2 D t, as for DYE_SPREADS: the current moves the
    # dye and leaves its spread alone.
    assert walkers.record["mean square"][-1] == pytest.approx(2 * D * 15.0, rel=0.05)


def test_the_stream_explainers_code_builds_the_same_scene_as_the_preset():
    preset = presets.find_preset("DYE_IN_A_STREAM")
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    built_by_hand = Scene()
    namespace = {
        "scene": built_by_hand,
        **{name: getattr(quantity, name) for name in quantity.__all__},
        "KELVIN": KELVIN,
        "PASCAL_SECOND": PASCAL_SECOND,
    }
    exec(code, namespace)
    built_by_preset = presets.load(preset)
    assert readings.snapshot(built_by_hand) == readings.snapshot(built_by_preset)


def test_the_stream_explainer_has_its_sections_in_order():
    text = presets.find_preset("DYE_IN_A_STREAM").explainer
    sections = [
        "### The question",
        "### The calculator's answer",
        "### In the scene",
        "### Look",
        "### What it shows",
        "### Try",
        "### Build it yourself",
        "### Sources",
    ]
    positions = [text.find(section) for section in sections]
    assert all(p >= 0 for p in positions) and positions == sorted(positions)
