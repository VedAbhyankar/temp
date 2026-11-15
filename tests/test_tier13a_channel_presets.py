"""Tier 13a.3's presets: CHANNEL_POISEUILLE and its grid sweep, CHANNEL_POISEUILLE_COARSE and _FINE. Each explainer
quotes figures read from its run; this file reads the same runs and checks the figures and the explainer's sections.
"""

import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier13a_continuum import channel
from simulation import presets
from simulation.presets.tier13a_channel import TIER13A_CHANNEL_PRESETS
from simulation.scene import Scene

SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Build it yourself",
)
# name, places across, steps to 1.5 s, and the flux the explainer quotes (the run's, to the digits printed)
CASES = {
    "CHANNEL_POISEUILLE": ("Channel, 8 places across", 8, 384, "0.171875"),
    "CHANNEL_POISEUILLE_COARSE": ("Channel, 4 places across", 4, 96, "0.1875"),
    "CHANNEL_POISEUILLE_FINE": ("Channel, 16 places across", 16, 1536, "0.16797"),
}
NU = 0.5  # m^2/s, the presets' viscosity


def _run(key):
    preset = presets.find_preset(key)
    scene = presets.load(preset)
    while scene.time.value < 1.5 - 1e-9:
        scene.step()
    return preset, scene


def test_the_presets_are_registered_and_in_the_tier_13a_channel_list():
    assert [preset.key for preset in TIER13A_CHANNEL_PRESETS] == list(CASES) + ["CHANNEL_POISEUILLE_STEP_PAST_BOUND"]
    for key in CASES:
        assert presets.find_preset(key) in TIER13A_CHANNEL_PRESETS


def test_the_step_past_the_diffusion_bound_is_refused_naming_its_assumption():
    with pytest.raises(ValueError, match="A13a.3.4"):  # h^2 / (4 nu) = 0.0078125 s on 8 places, the step 0.01 s
        scene = presets.load(presets.find_preset("CHANNEL_POISEUILLE_STEP_PAST_BOUND"))
        scene.step()


@pytest.mark.parametrize("key", list(CASES))
def test_the_run_reaches_steady_with_its_inflow_and_outflow_fluxes_equal(key):
    name, _, ticks, _ = CASES[key]
    _, scene = _run(key)
    flow = scene.system(name)
    assert flow.steady and flow.ticks == ticks
    s = flow.state
    q_in, q_out = channel.flow_rate(s, 0), channel.flow_rate(s, s.nx)
    assert abs(q_out - q_in) <= 1e-6 * q_in  # A13a.3.1: the steady state is x-independent


@pytest.mark.parametrize("key", list(CASES))
def test_the_centre_is_the_discrete_parabola_and_the_flux_excess_is_two_h_over_H_squared(key):
    name, n, _, _ = CASES[key]
    _, scene = _run(key)
    s = scene.system(name).state
    h = 1.0 / n
    expected = channel.steady_profile(n, h, NU, 1.0)
    mid = channel.profile_at(s, s.nx // 2)
    assert max(abs(a - b) for a, b in zip(mid, expected)) <= 1e-6  # A13a.3.3, at the mid-channel
    q_continuum = 1.0 / (12.0 * NU)
    assert channel.flow_rate(s, 0) / q_continuum - 1.0 == pytest.approx(
        2.0 * h * h, rel=1e-6
    )  # A13a.3.3


@pytest.mark.parametrize("key", list(CASES))
def test_the_explainer_has_its_sections_in_order_and_a_moment_by_moment_look(key):
    preset = presets.find_preset(key)
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), key
    assert re.search(r"^At t = [0-9.]+ s", preset.explainer, re.MULTILINE), key


@pytest.mark.parametrize("key", list(CASES))
def test_the_explainer_quotes_the_flux_the_run_gives(key):
    preset, scene = _run(key)
    name, _, _, quoted = CASES[key]
    assert channel.flow_rate(scene.system(name).state, 0) == pytest.approx(float(quoted), rel=1e-4)
    assert quoted in preset.explainer


@pytest.mark.parametrize("key", list(CASES))
def test_the_explainers_code_builds_the_same_channel_as_the_preset(key):
    preset = presets.find_preset(key)
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    scene = Scene()
    namespace = {"scene": scene, **{name: getattr(quantity, name) for name in quantity.__all__}}
    exec(code, namespace)  # the explainer's own code, from the repository
    assert scene.flow_names() == presets.load(preset).flow_names()
