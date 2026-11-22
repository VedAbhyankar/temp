"""Tier 14e.2's presets: four decay chains, each built by public calls and run to its stop, with an explainer whose
sections are in order and whose code runs, and the numbers the explainers quote pinned here.

The numbers are read from the chains module's functions (A14e.4) and carry the ranges of the printed half-lives
(first order: each half-life moved by its printed sigma, one at a time) and the rounding estimate (A14e.5). The
half-lives are NUBASE 2020's, read from the saved table; the Pa-234m check uses its printed 1.159 minutes.
"""

import math
import re

import pytest

from physics.quantum.nuclei import chains
from simulation import presets
from simulation.datasets.decay_chains import half_life_s, half_life_sigma_s
from simulation.presets import tier14e_chains as c

DAY = 86400.0
YEAR = 365.25 * DAY
SECTIONS = ("### The question", "### The calculator's answer", "### In the scene",
            "### What it shows", "### Try", "### Build it yourself", "### Sources")  # fmt: skip


def run(key):
    scene = presets.load(presets.find_preset(key))
    scene.run()
    return scene


@pytest.mark.parametrize("preset", c.TIER14E_CHAIN_PRESETS, ids=lambda preset: preset.key)
def test_each_preset_runs_to_its_stop_with_one_body_at_rest(preset):
    scene = run(preset.key)
    assert scene.stopped
    (body,) = scene.objects()
    assert body.name == preset.focus


@pytest.mark.parametrize("preset", c.TIER14E_CHAIN_PRESETS, ids=lambda preset: preset.key)
def test_each_explainer_has_its_sections_in_order_and_its_code_runs(preset):
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    exec(compile(code, preset.key, "exec"), {})


def test_the_radon_ingrowth_fractions_at_the_quoted_times():
    # the explainer's figures, to the six places it prints them
    assert c.radon_fractions(1.0)[1] == pytest.approx(0.165882, abs=5e-7)
    assert c.radon_fractions(3.8215)[1] == pytest.approx(0.499999, abs=5e-7)
    assert c.radon_fractions(38.215)[1] == pytest.approx(0.998985, abs=5e-7)
    assert c.radon_fractions(38.215)[2] == pytest.approx(0.998984, abs=5e-7)
    assert c.radon_fractions(38.215)[3] == pytest.approx(0.998979, abs=5e-7)
    assert c.radon_fractions(1.0)[2] == pytest.approx(0.165413, abs=5e-7)
    assert c.radon_fractions(1.0)[3] == pytest.approx(0.161288, abs=5e-7)


def test_the_radon_ranges_hold_the_printed_sigmas():
    rows = c.ranges(
        c.RADON_CHAIN, lambda lam: [a / lam[0] for a in chains.activities(lam, 1.0, 3.8215 * DAY)]
    )
    value, low, high = rows[1]
    assert value == pytest.approx(0.499999, abs=5e-7)
    assert low == pytest.approx(0.499981, abs=5e-7) and high == pytest.approx(0.500017, abs=5e-7)


def test_the_secular_ratio_is_one_plus_the_parents_share():
    lam = c.lambdas(c.RADON_CHAIN)
    share = lam[0] / lam[1]
    assert share == pytest.approx(6.539e-6, rel=1e-3)
    ratio = c.over_parent(lam, 100 * DAY)[1]
    assert ratio == pytest.approx(
        1.0 + share, abs=2e-8
    )  # the 2^-26 of radon left at 100 days, below the figure
    low, high = c.ranges(c.RADON_CHAIN, lambda lam_: [c.over_parent(lam_, 100 * DAY)[1]])[0][1:]
    assert low == pytest.approx(1.0000065, abs=1e-7) and high == pytest.approx(1.0000066, abs=1e-7)


def test_the_two_member_radon_formula_is_the_bateman_sum():
    lam = c.lambdas(c.RADON_CHAIN)[:2]
    t = 3.8215 * DAY
    closed = lam[1] / (lam[1] - lam[0]) * (math.exp(-lam[0] * t) - math.exp(-lam[1] * t))
    assert chains.activities(lam, 1.0, t)[1] / lam[0] == pytest.approx(closed, rel=1e-13)


def test_the_thorium_x_fraction_at_the_quoted_times_and_its_closed_form():
    assert c.thorium_x_fraction(1.0) == pytest.approx(0.173840, abs=5e-7)
    assert c.thorium_x_fraction(3.6316) == pytest.approx(0.500799, abs=5e-7)
    assert c.thorium_x_fraction(7.2632) == pytest.approx(0.752102, abs=5e-7)
    assert c.thorium_x_fraction(12.1) == pytest.approx(0.904188, abs=5e-7)
    lam = c.lambdas(c.THORIUM_X_CHAIN)
    t = 3.6316 * DAY
    closed = lam[1] / (lam[1] - lam[0]) * (1 - math.exp(-(lam[1] - lam[0]) * t))
    assert c.thorium_x_fraction(3.6316) == pytest.approx(closed, rel=1e-12)


def test_the_thorium_x_ranges_are_set_by_the_two_printed_sigmas():
    value, low, high = c.ranges(c.THORIUM_X_CHAIN, lambda lam: [c.thorium_x_fraction(3.6316, lam)])[
        0
    ]
    assert value == pytest.approx(0.500799, abs=5e-7)
    assert low == pytest.approx(0.500665, abs=5e-7) and high == pytest.approx(0.500932, abs=5e-7)


def test_the_barium_ratio_and_its_transient_limit():
    lam = c.lambdas(c.BARIUM_CHAIN)
    assert c.barium_ratio(1.0) == pytest.approx(0.346988, abs=5e-7)
    assert c.barium_ratio(10.0) == pytest.approx(1.119657, abs=5e-7)
    assert c.barium_ratio(20.0) == pytest.approx(1.150696, abs=5e-7)
    assert c.barium_ratio(40.0) == pytest.approx(1.151580, abs=5e-7)
    limit, low, high = c.ranges(c.BARIUM_CHAIN, c.transient_limit)[0]
    assert limit == pytest.approx(1.151581, abs=5e-7)
    assert low == pytest.approx(1.151552, abs=5e-7) and high == pytest.approx(1.151609, abs=5e-7)
    crossing = math.log(lam[1] / lam[0]) / (lam[1] - lam[0])
    assert crossing / DAY == pytest.approx(5.6554, abs=5e-5)
    assert c.barium_ratio(crossing / DAY) == pytest.approx(1.0, abs=1e-12)


def test_the_uranium_series_at_the_quoted_times():
    assert c.uranium_fractions(182.625 / 365.25)[1] == pytest.approx(0.994758, abs=5e-7)
    assert c.uranium_fractions(1.0e5)[2] == pytest.approx(0.245985, abs=5e-7)
    assert c.uranium_fractions(1.0e5)[3] == pytest.approx(0.088528, abs=5e-7)
    assert c.uranium_fractions(1.0e5)[4] == pytest.approx(0.085222, abs=5e-7)
    assert c.uranium_fractions(1.0e6)[2] == pytest.approx(0.940639, abs=5e-7)
    assert c.uranium_fractions(1.0e6)[3] == pytest.approx(0.914364, abs=5e-7)
    assert c.uranium_fractions(1.0e6)[4] == pytest.approx(0.913803, abs=5e-7)
    # thorium-234's parent share: 1 + lambda_U / lambda_Th, of order 1.5e-11
    lam = c.lambdas(c.URANIUM_CHAIN)
    assert c.uranium_fractions(1.0e6)[1] - 1.0 == pytest.approx(lam[0] / lam[1], rel=1e-3)


def test_the_uranium_ranges_at_one_million_years():
    rows = c.ranges(c.URANIUM_CHAIN, lambda lam: c.over_parent(lam, 1.0e6 * YEAR))
    value, low, high = rows[2]
    assert value == pytest.approx(0.940639, abs=5e-7)
    assert low == pytest.approx(0.940229, abs=5e-7) and high == pytest.approx(0.941049, abs=5e-7)


def test_protactinium_234m_left_out_changes_no_quoted_ratio_by_more_than_1e_10():
    # NUBASE 2020's isomer row: Pa-234m 1.159 min, with IT = 0.16 per cent into Pa-234 (6.70 h), taken here as 100 per
    # cent to uranium-234 at the isomer's own rate: the one estimate the explainer quotes
    lam = c.lambdas(c.URANIUM_CHAIN)
    pa = math.log(2.0) / (1.159 * 60.0)
    six = [lam[0], lam[1], pa, lam[2], lam[3], lam[4]]
    for t in (182.625 * DAY, 1.0e5 * YEAR, 1.0e6 * YEAR):
        five_r = c.over_parent(lam, t)
        six_r = c.over_parent(six, t)
        assert abs(five_r[1] - six_r[1]) < 1e-10
        assert abs(five_r[2] - six_r[3]) < 1e-10
        assert abs(five_r[3] - six_r[4]) < 1e-10
        assert abs(five_r[4] - six_r[5]) < 1e-10


@pytest.mark.parametrize(
    "names,t",
    [
        (c.RADON_CHAIN, 38.215 * DAY),
        (c.THORIUM_X_CHAIN, 12.1 * DAY),
        (c.BARIUM_CHAIN, 10 * DAY),
        (c.URANIUM_CHAIN, 1.0e6 * YEAR),
    ],
    ids=["radon", "thorium-x", "barium", "uranium"],
)
def test_the_rounding_estimate_is_below_two_e_minus_sixteen_of_the_parents_activity(
    names, t
):  # A14e.5
    # the quoted figures are activities over the parent's initial activity, lambda_0 N_0: each member's rounding,
    # lambda_k times its count's estimate, over lambda_0, is the error of the figure
    lam = c.lambdas(names)
    estimate = chains.rounding_estimate(lam, 1.0, t)
    for k, error in enumerate(estimate):
        assert lam[k] * error / lam[0] < 2e-16, (k, lam[k] * error / lam[0])


def test_the_printed_half_lives_are_read_from_the_table_with_their_sigmas():
    assert half_life_s("Ra-226") == pytest.approx(1600.0 * YEAR, rel=1e-12)
    assert half_life_sigma_s("Ra-226") == pytest.approx(7.0 * YEAR, rel=1e-12)
    assert half_life_s("Th-234") == pytest.approx(24.107 * DAY, rel=1e-12)
    assert half_life_sigma_s("Th-234") == pytest.approx(0.024 * DAY, rel=1e-12)
    assert half_life_s("U-238") == pytest.approx(4.463e9 * YEAR, rel=1e-12)
