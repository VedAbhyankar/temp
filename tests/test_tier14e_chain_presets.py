"""Tier 14e.2's presets: RADON_INGROWTH, THORIUM_X_RECOVERY and BARIUM_LANTHANUM_TRANSIENT. Each explainer quotes numbers
the engine gives from the NUBASE 2020 half-lives; this file recomputes them and checks the explainer's sections.
"""

import math
import re

import pytest

from engine.tier14e_nuclei import chains
from simulation import presets
from simulation.datasets.decay_chains import half_life_s
from simulation.presets.tier14e_chains import BARIUM_CHAIN, RADON_CHAIN, THORIUM_X_CHAIN, TIER14E_CHAIN_PRESETS, lambdas

DAY = 86400.0
KEYS = ["RADON_INGROWTH", "THORIUM_X_RECOVERY", "BARIUM_LANTHANUM_TRANSIENT"]
SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Build it yourself",
)


def test_the_presets_are_registered_and_in_the_tier_14e_chain_list():
    assert [preset.key for preset in TIER14E_CHAIN_PRESETS] == KEYS
    for key in KEYS:
        assert presets.find_preset(key) in TIER14E_CHAIN_PRESETS


def test_radon_reaches_one_minus_two_to_the_minus_ten_at_ten_of_its_half_lives():
    lam = lambdas(RADON_CHAIN)
    t = 10.0 * half_life_s("Rn-222")
    a = chains.activities(lam, 1.0, t)
    assert a[1] / a[0] == pytest.approx(1.0 - 2.0 ** -10, abs=2e-5)
    assert "0.999030" in presets.find_preset("RADON_INGROWTH").explainer


def test_thorium_x_regrows_to_one_half_at_one_of_its_half_lives_and_settles_at_the_transient_limit():
    lam = lambdas(THORIUM_X_CHAIN)
    a = chains.activities(lam, 1.0, half_life_s("Ra-224"))
    assert a[1] / a[0] == pytest.approx(0.5, abs=2e-3)
    limit = chains.transient_ratio(lam[0], lam[1])
    assert limit == pytest.approx(1.005226, abs=1e-6)
    explainer = presets.find_preset("THORIUM_X_RECOVERY").explainer
    assert "0.500799" in explainer and "1.005226" in explainer


def test_barium_lanthanum_settles_at_the_transient_ratio_and_the_explainer_quotes_it():
    lam = lambdas(BARIUM_CHAIN)
    limit = chains.transient_ratio(lam[0], lam[1])
    assert limit == pytest.approx(1.151581, abs=2e-6)
    a = chains.activities(lam, 1.0, 40.0 * DAY)
    assert a[1] / a[0] == pytest.approx(limit, abs=1e-5)
    assert "1.151580" in presets.find_preset("BARIUM_LANTHANUM_TRANSIENT").explainer


def test_equal_half_lives_are_refused_by_name_as_the_breakdown_of_the_solver():
    with pytest.raises(ValueError, match="A14e.4"):
        chains.bateman([math.log(2.0) / DAY, math.log(2.0) / DAY], 1.0, DAY)


@pytest.mark.parametrize("key", KEYS)
def test_the_explainer_has_its_sections_in_order_and_a_moment_by_moment_look(key):
    preset = presets.find_preset(key)
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), key
    assert re.search(r"^At t = [0-9.]+ ", preset.explainer, re.MULTILINE), key
