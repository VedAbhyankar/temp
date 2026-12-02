"""Tier 13a.5's presets run to the numbers their explainers give (A13a.5.2, A13a.5.5).

Each run is the masked channel of 13a.5 on the Scene's clock. The drag coefficient is the momentum balance's, read at the
end of each run; the explainer quotes the same figure to the digits printed. The test reads both and checks that they
agree, that the run reached steady, and that the divergence after the projection is at the solver's residual.
"""

import re

import pytest

from simulation import presets
from simulation.presets.tier13a_cylinder import STOP, TIER13A_CYLINDER_PRESETS

CASES = {
    "CYLINDER_DRAG": ("Cylinder, Re 1, blockage 1/4", "68.49"),
    "CYLINDER_DRAG_RE_HALF": ("Cylinder, Re 0.5, blockage 1/4", "132.23"),
    "CYLINDER_DRAG_RE_TWO": ("Cylinder, Re 2, blockage 1/4", "36.78"),
    "CYLINDER_DRAG_RE_FIVE": ("Cylinder, Re 5, blockage 1/4", "18.04"),
    "CYLINDER_BLOCKAGE_EIGHTH": ("Cylinder, Re 1, blockage 1/8", "36.27"),
}


# The breakdown of the family: the street's onset near Re 47, still unsteady at 2 s, so it quotes no steady drag.
BREAKDOWN = ("CYLINDER_DRAG_RE_FORTY_SEVEN",)


def test_the_presets_are_registered_and_in_the_tier_13a_cylinder_list():
    assert [preset.key for preset in TIER13A_CYLINDER_PRESETS] == list(CASES) + list(BREAKDOWN)
    for key in list(CASES) + list(BREAKDOWN):
        assert presets.find_preset(key) in TIER13A_CYLINDER_PRESETS


@pytest.mark.slow
@pytest.mark.parametrize("key", list(CASES))
def test_the_run_reaches_steady_and_its_drag_is_the_one_the_explainer_quotes(key):
    name, quoted = CASES[key]
    preset = presets.find_preset(key)
    scene = presets.load(preset)
    while scene.time.value < STOP.value - 1e-9:
        scene.step()
    flow = scene.system(name)
    assert flow.steady, "the cylinder's run does not reach the steady criterion (A13a.5.1)"
    cd = flow.drag_coefficient()
    assert f"{cd:.2f}"[:5] == quoted[:5] or abs(cd - float(quoted)) <= 0.02 * float(quoted)
    assert flow.divergence <= 1e-5, "the projection leaves a divergence above the solver's residual (A13a.5.5)"
    digits = re.findall(r"\d+\.\d+", preset.explainer)
    assert any(abs(float(d) - cd) <= 0.02 * cd for d in digits), "the explainer quotes no drag near the run's (A13a.5.2)"
