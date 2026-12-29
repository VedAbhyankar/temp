"""Neptune predicted and found: Le Verrier's and Adams's printed elements reproduce their printed
places, their planets run with Uranus from 1690 account for its stray, the inverse problem's
family fixes the place at the conjunction of 1821 and leaves the distance open, and each preset's
explainer code builds the same scene."""

import math
import re

import pytest

from mathematics.core import quantity
from mathematics.geometry import vector
from physics.gravitation.units import G
from simulation.spacetime import neptune
from simulation.epistemic import predictions
from simulation import presets
from simulation.observables import readings
from simulation.datasets import horizons
from simulation.presets.tier5_neptune import NEPTUNE_PRESETS
from simulation.scene import Scene

SECTIONS = ("### The question", "### In the scene", "### Look", "### What it shows",
            "### Try", "### Build it yourself", "### Sources")  # fmt: skip
GALLE = 326 + 52 / 60  # degrees: Le Verrier's reduction of Galle's place, C. R. 23, p. 659


@pytest.mark.parametrize("preset", NEPTUNE_PRESETS, ids=lambda p: p.key)
def test_each_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert "**" not in text and "TODO" not in text
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    namespace = {"scene": by_hand, "horizons": horizons, "neptune": neptune, "G": G,
                 "Vector3": vector.Vector3, **{n: getattr(quantity, n) for n in quantity.__all__}}  # fmt: skip
    exec(code, namespace)
    assert readings.snapshot(by_hand) == readings.snapshot(presets.load(preset))


def test_le_verriers_elements_give_his_printed_place_and_distance():
    lon, distance = neptune.longitude_of_date("Le Verrier", neptune.END)
    assert abs(lon - (326 + 32 / 60)) < 1 / 60  # his 326 deg 32', within a minute of arc
    assert abs(distance - 33.06) < 0.03
    a, _, _, _, mass, _ = neptune.printed_elements("Le Verrier")
    period = 2 * math.pi * math.sqrt(a**3 / (neptune.sun_gm() * (1 + mass))) / 86400 / 365.25
    assert abs(period - 217.387) < 0.01  # Kepler's third law gives his printed period


def test_adams_axis_of_38_4_au_and_his_printed_motion_agree_by_keplers_third_law():
    motion = 360.0 * 38.4**-1.5 * 60  # minutes of arc a year
    assert abs(motion - 90.9) < 0.2  # his 1 deg 30.9' in 365.25 days


def test_the_drift_from_the_conjunction_is_keplers_third_law():
    conjunction = neptune.conjunction_jd()
    assert abs(conjunction - neptune.julian_day(1821, 9, 28)) < 2
    years = (neptune.galle_jd() - conjunction) / 365.25
    assert 13.0 < neptune.drift_deg(36.154, 30.07, years) < 13.4
    assert abs(neptune.drift_deg(30.0, 30.0, years)) < 1e-12


def test_each_prediction_meets_galle_within_a_few_degrees_and_le_verriers_within_one():
    made = neptune.precomputed()["predictions"]
    misses = {name: run["at_galle"][0] - GALLE for name, run in made.items()}
    assert abs(misses["Le Verrier"]) < 1.0
    assert all(abs(m) < 3.0 for m in misses.values())


def test_le_verriers_planet_accounts_for_uranuss_stray_and_the_known_planets_do_not():
    run = neptune.precomputed()
    known = run["known_planets"]["half"]["rms_to_1845_arcsec"]
    le_verrier = run["predictions"]["Le Verrier"]["half"]["rms_to_1845_arcsec"]
    assert known > 1.5 * le_verrier and run["neptune"]["half"]["rms_to_1845_arcsec"] < 0.2


def test_the_family_counts_its_grid_and_its_best_fits_agree_on_the_place_in_1822():
    run = neptune.precomputed()
    family = run["family"]
    assert len(family) == run["seed"]["grid"]["count"] == 24
    good = [f for f in family if not f["failed"]]
    best = min(f["rms_arcsec"] for f in good)
    near = [f for f in good if f["rms_arcsec"] < 1.5 * best]
    places = [f["at_1822_deg"] for f in near]
    assert max(places) - min(places) < 3.0


def test_the_evidence_sets_every_prediction_beside_galles_place():
    for key in ("LE_VERRIERS_PLANET", "ADAMS_PLANET", "NEPTUNE_INVERSE_PROBLEM"):
        rows = readings.evidence(Scene(), presets.find_preset(key))
        assert rows and {row["verdict"] for row in rows} == {"undecided"}


def test_across_distances_the_fit_holds_and_at_30_au_it_weighs_neptune():
    others = {f["axis_au"]: f for f in neptune.precomputed()["other_axes"]}
    assert all(not f["failed"] and f["rms_arcsec"] < 0.6 for f in others.values())
    assert abs(others[30.0]["gm_m3_s2"] / 6.8365271e15 - 1) < 0.01  # Neptune's G M, Park et al.
    assert abs(others[30.0]["at_galle_deg"] - GALLE) < 0.5


@pytest.mark.slow
def test_le_verriers_run_comes_back_from_its_seed():
    stored = neptune.precomputed()["predictions"]["Le Verrier"]
    el = neptune.printed_elements("Le Verrier")
    again = neptune.report(neptune.sky(), stored["uranus_shift"], el)["h"]["rms_to_1845_arcsec"]
    assert again == pytest.approx(stored["h"]["rms_to_1845_arcsec"], abs=1e-9)


def test_galles_place_is_his_sighting_set_at_le_verriers_distance():
    _, _, of_date = predictions.neptune_longitude("galle")
    jd = neptune.galle_jd()
    assert neptune.reduced_place(neptune.longitude_of_date("Le Verrier", jd)[1]) == pytest.approx(GALLE, abs=1 / 120)
    place, _ = predictions._heliocentric("Neptune", "galle", horizons.rows("b8_galle.txt")[0][0])
    distance = math.sqrt(sum(c * c for c in place)) / neptune.AU
    assert neptune.reduced_place(distance) == pytest.approx(of_date, abs=1e-9)  # DE441's own place
    assert of_date - GALLE > 0.09  # the 5.6 arcminutes are the distance Le Verrier set it at


def test_the_inverse_evidence_has_a_row_for_every_axis():
    rows = readings.evidence(Scene(), presets.find_preset("NEPTUNE_INVERSE_PROBLEM"))
    assert len(rows) == 5  # 30, 33, 36.154 and 38.4 AU, and DE441's Neptune
