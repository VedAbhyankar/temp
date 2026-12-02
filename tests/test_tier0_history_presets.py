"""The history presets: each runs to its stop, its explainer builds the same scene, and its
key numbers stand where the record puts them."""

import re
from fractions import Fraction

import pytest

from mathematics import quantity, units_dynamics, vector
from physics.kinematics import rate_law
from simulation.datasets import galileo, patriot
from simulation import presets, readings
from simulation.presets import evidence_kept, tier0_history
from simulation.presets.tier0_history import TIER0_HISTORY_PRESETS
from simulation.scene import Scene

SECTIONS = ("### The question", "### The calculator's answer", "### In the scene",
            "### Look", "### What it shows", "### Try", "### Build it yourself",
            "### Sources")  # fmt: skip


@pytest.mark.parametrize("preset", TIER0_HISTORY_PRESETS, ids=lambda p: p.key)
def test_each_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    namespace = {name: getattr(quantity, name) for name in quantity.__all__}
    for module in (galileo, patriot, rate_law, units_dynamics, vector):  # what an explainer's code takes from the data
        namespace.update(vars(module))
    namespace.update(vars(tier0_history), scene=by_hand)
    exec(code, namespace)
    built = presets.load(preset)
    assert readings.snapshot(by_hand) == readings.snapshot(built)


def test_the_patriot_lag_matches_every_row_of_the_gao_table_to_the_digit_printed():
    scene = presets.load(presets.find_preset("PATRIOT_CLOCK"))
    assert scene.run()
    for theory, prediction, measurement in evidence_kept.found_by("PATRIOT_CLOCK")(scene):
        if theory.startswith("24-bit"):
            places = len(str(measurement.value.value).split(".")[1])
            assert f"{prediction.value:.{places}f}" == f"{measurement.value.value:.{places}f}"
    gap = scene.objects()[0].particle.x - scene.objects()[1].particle.x
    assert abs(gap.value - 575.546) < 0.001  # 1676.4 m/s x 360000/2**20 s


def test_folio_107v_is_passed_within_0_015_beats_of_each_whole_beat():
    scene = presets.load(presets.find_preset("GALILEOS_FOLIO_107V"))
    assert scene.run()
    events = readings.event_rows(scene)
    assert len(events) == 8 and all(event["validated"] for event in events)
    for n, occurrence in enumerate(scene.occurrences(), start=1):
        assert abs(occurrence.window.value / 0.55 - n) < 0.016
    k = galileo.folio_107v_acceleration()
    assert Fraction(k.value).limit_denominator(10000) == Fraction(2 * 289198, 8772)


def test_sagredos_ball_from_rest_never_moves_and_galileos_falls():
    scene = presets.load(presets.find_preset("SPEED_PROPORTIONAL_TO_DISTANCE"))
    assert scene.run()
    rest, nudged, galileo = scene.objects()
    assert rest.particle.x.value == 0.0 and rest.particle.x.radius == 0.0
    assert nudged.particle.x.lower <= 0.001 * 20.085536923187668 <= nudged.particle.x.upper
    assert galileo.particle.x.lower <= 4.5 <= galileo.particle.x.upper


def test_leibnizs_bodies_land_with_m_v_as_1_to_2_and_equal_m_v_squared():
    scene = presets.load(presets.find_preset("LEIBNIZ_LIVING_FORCE"))
    assert scene.run()
    a, b = scene.objects()
    assert all(event["validated"] for event in readings.event_rows(scene))
    va = abs(a.particle.v[1].value)  # read at the step that notices A's landing
    assert abs(va - 4.89343) / 4.89343 < 5e-4
    assert abs(a.mass.value * va - 2.21962) < 2e-3
    assert abs(a.mass.value * va * va - 10.8616) < 1e-2


def test_impulses_in_lbf_s_read_as_n_s_pass_the_dimension_check_at_a_quarter_of_their_size():
    scene = presets.load(presets.find_preset("MARS_CLIMATE_ORBITER"))  # both forces accepted (A0.5)
    assert scene.run()
    flown, navigated = scene.objects()
    ratio = flown.particle.v[0] / navigated.particle.v[0]
    # each decimal input's ends lie on binary64's grid since F12b (tier 0 re-opening 16), and the
    # radius is the larger side: 1.88e-12 from the run (under 1e-12 on the radius form)
    assert ratio.lower <= 4.4482216152605 <= ratio.upper and ratio.radius < 2e-12
    assert abs(flown.particle.v[0].value - 0.0177929) < 1e-7
    share = tier0_history.unmodelled_share()
    assert abs(169 / share.value - 218.01) < 0.01  # the labelled model of the periapsis shift
