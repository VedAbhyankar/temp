"""Tier 5's predictions, made and tested: each preset builds from public calls, its explainer's
code builds the same scene, its evidence reads its precomputed run, and the slow tests re-run
the long runs from their seeds (decision 6)."""

import math
import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier1_vectors import vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import G
from simulation import predictions, presets, readings
from simulation.datasets import cavendish, horizons
from simulation.presets.tier5_predictions import PREDICTION_PRESETS
from simulation.scene import Scene

SECTIONS = ("### The question", "### In the scene", "### Look", "### What it shows",
            "### Try", "### Build it yourself", "### Sources")  # fmt: skip


@pytest.mark.parametrize("preset", PREDICTION_PRESETS, ids=lambda p: p.key)
def test_each_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert "**" not in text
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    namespace = {"scene": by_hand, "horizons": horizons, "G": G, "KILOGRAM": KILOGRAM,
                 "Vector3": vector.Vector3, "Vector2": vector.Vector2, "cavendish": cavendish, "predictions": predictions, **{n: getattr(quantity, n) for n in quantity.__all__}}  # fmt: skip
    exec(code, namespace)
    assert readings.snapshot(by_hand) == readings.snapshot(presets.load(preset))


def test_halleys_return_under_the_sun_alone_is_keplers_within_its_estimate():
    run = predictions.precomputed("halley")
    alone = run["runs"]["the Sun alone"]
    kepler = alone["perihelia_half"][0] + run["kepler_period_days"]
    assert abs(alone["return_jd"] - kepler) < 2 * alone["truncation_days"]


def test_halleys_return_comes_nearer_the_observed_with_each_planet_added():
    runs = predictions.precomputed("halley")["runs"]
    observed = 2363592.5623  # 1759 Mar 13.06 TDB, Horizons record 90000027
    misses = [abs(r["return_jd"] - observed) for r in runs.values()]
    assert misses == sorted(misses, reverse=True)
    assert misses[-1] < 3.0 and all(r["truncation_days"] < 0.2 for r in runs.values())


def test_the_evidence_sets_each_run_beside_the_observed_perihelion():
    preset = presets.find_preset("HALLEYS_COMET_RETURNS")
    rows = readings.evidence(Scene(), preset)
    verdicts = [row["verdict"] for row in rows]
    assert verdicts == ["agrees"] * 2 + ["undecided"] * 4 + ["agrees"] * 3 + ["undecided"] * 4
    assert rows[0]["theory"].startswith("Clairaut's announcement")
    assert rows[2]["theory"].startswith("Newton's law, Halley's 1705 orbit")
    assert rows[5]["theory"].startswith("Newton's law, Halley's orbit as Clairaut made it")
    days = [row["prediction"]["value"] / 86400 for row in rows]
    assert 10.5 < days[10] - 12.0623 < 10.7  # hindsight, Jupiter and Saturn: Mar 23.64
    # Clairaut's 13 April, 30.94 days after the observed: 1.03 sigma for his month as a
    # standard uncertainty, 1.79 sigma as a maximum (A0.40)
    assert abs(rows[0]["separation"] - 30.9377 / math.hypot(30.0, 0.5 / math.sqrt(3))) < 1e-3
    assert abs(rows[1]["separation"] - 30.9377 / math.hypot(30.0, 0.5) * math.sqrt(3)) < 1e-3


def test_halleys_dates_count_their_hours_from_noon():
    # Synopsis, p. 16: 1665 March 1, 7 h P.M. is 96 d 19 h 8 m after the perihelion of
    # "Novemb. 24, 11 h 52 m"; 7 h P.M. is hour 7 of a day that begins at noon
    after = predictions.julian_day_halley(1665, 3, 1, 7, 0) - predictions.julian_day_halley(
        1664, 11, 24, 11, 52
    )
    assert abs(after - (96 + 19 / 24 + 8 / 1440)) < 1e-6
    assert predictions.julian_day_halley(1682, 9, 4, 7, 39) == float(predictions.HALLEY_TP_JD)
    assert abs(predictions.HALLEY_1607_JD - 2308303.159722) < 1e-6  # 1607 Oct 26, 15 h 50 m


def test_clairauts_orbit_meets_1607_and_its_return_comes_nearer_than_the_76_year_ellipse():
    run = predictions.precomputed("halley_clairaut")
    assert run["seed"]["target_1607_jd"] == predictions.HALLEY_1607_JD
    runs = run["runs"]
    for label, each in runs.items():
        for step in ("h", "half"):
            assert abs(each[step]["tries"][-1][1]) < predictions.CLAIRAUT_MISS_DAYS, label
    # under the Sun alone the run forward repeats the run backward's 27 352.16 days
    alone = runs["the Sun alone"]
    interval = float(predictions.HALLEY_TP_JD) - predictions.HALLEY_1607_JD
    kepler = float(predictions.HALLEY_TP_JD) + interval
    assert abs(alone["return_jd"] - kepler) < 2 * alone["truncation_days"] + 0.02
    observed = 2363592.5623  # 1759 Mar 13.06 TDB, Horizons record 90000027
    mean_ellipse = predictions.precomputed("halley_1705")["runs"]
    for label in ("the Sun, Jupiter and Saturn", "every planet"):
        miss = abs(runs[label]["return_jd"] - observed)
        assert miss < abs(mean_ellipse[label]["return_jd"] - observed) / 4, label


def test_halleys_errors_of_1682_carry_the_miss_and_those_of_1607_give_its_sigma():
    trace = predictions.precomputed("halley_trace")
    assert trace["seed"]["errors_1682"] == predictions.halley_errors(1682)
    assert trace["seed"]["errors_1607"] == predictions.halley_errors(1607)
    # A5.31: with every 1682 error taken out the run as Clairaut made it meets the comet
    observed = 2363592.5623  # 1759 Mar 13.06 TDB, Horizons record 90000027
    assert abs(trace["trace"]["1682 all four"]["return_jd"] - observed) < 2.0
    alone = sum(trace["trace"]["1682 " + k]["moves_days"] for k in trace["seed"]["errors_1682"])
    assert abs(alone - trace["trace"]["1682 all four"]["moves_days"]) < 1.0  # nearly linear
    moves = [trace["trace"]["1607 " + k]["moves_days"] for k in trace["seed"]["errors_1607"]]
    assert trace["sigma_days"] == pytest.approx(math.sqrt(sum(m * m for m in moves)))
    for each in trace["trace"].values():
        assert abs(each["tries"][-1][1]) < predictions.CLAIRAUT_MISS_DAYS


def test_shifted_elements_without_a_shift_are_halleys():
    a_au = 18.1441
    assert predictions.shifted_elements(a_au) == predictions.halley_1705_elements(
        a_au * predictions.AU
    )


def test_halleys_own_orbit_returns_after_his_76_years_under_the_sun_alone():
    run = predictions.precomputed("halley_1705")
    alone = run["runs"]["the Sun alone"]
    kepler = float(predictions.HALLEY_TP_JD) + 76 * 365.25
    assert abs(alone["return_jd"] - kepler) < 2 * alone["truncation_days"]
    epochs = list(run["sao_epochs"].values())
    assert abs(epochs[0][-1] - epochs[1][-1]) < 0.12  # the 12h/0h epoch: inside the estimate


@pytest.mark.slow
def test_the_precomputed_halley_runs_come_back_from_their_seed():
    stored = predictions.precomputed("halley")["runs"]
    for label in ("the Sun alone", "the Sun, Jupiter and Saturn"):
        pullers = predictions.HALLEY_SETS[label]
        again = predictions.halley_return(pullers, predictions.HALLEY_STEPS[1])
        assert again == pytest.approx(stored[label]["perihelia_half"], abs=1e-6)


def test_uranus_strays_from_bouvards_fit_and_a_ninth_planet_closes_the_residuals():
    run = predictions.precomputed("uranus")
    bouvard = run["bouvard"]["half"]["residuals"]
    by_1845 = [lon for jd, lon, _ in bouvard if 2394932.5 <= jd < 2395295.5]  # 1845
    assert all(abs(lon) > 150 for lon in by_1845)  # arcseconds, beyond two minutes of arc
    assert run["known_planets"]["rms_arcsec"] > 4.0
    neptune = run["neptune"]["half"]["residuals"]
    assert predictions.rms(predictions._flat(neptune)) < 0.1
    assert run["unseen_planet"]["30.0"]["rms_arcsec"] < 0.6


def test_the_reduction_to_the_equinox_of_date_meets_galles_place_within_six_arcminutes():
    _, _, of_date = predictions.neptune_longitude("galle")
    assert abs(of_date - (326 + 52 / 60)) < 6 / 60


def test_the_neptune_evidence_sets_every_place_beside_galles():
    rows = readings.evidence(Scene(), presets.find_preset("UNSEEN_PLANET_FOUND"))
    assert len(rows) == 7 and {row["verdict"] for row in rows} == {"undecided"}
    thirty = rows[0]["prediction"]["value"]
    assert abs(thirty - 327.4) < 1.3


@pytest.mark.slow
def test_the_run_with_neptune_comes_back_from_its_seed():
    stored = predictions.precomputed("uranus")["neptune"]["half"]["residuals"]
    again = predictions._uranus_report(
        predictions.uranus_sky(), [0.0] * 6, pullers=("Jupiter", "Saturn", "Neptune")
    )["half"]["residuals"]
    flat = [c for row in again for c in row]
    assert flat == pytest.approx([c for row in stored for c in row], abs=1e-6)


def test_cavendish_ball_is_drawn_at_g_m_over_d_squared_and_the_earth_agrees_with_him():
    preset = presets.find_preset("CAVENDISH_WEIGHS_THE_EARTH")
    scene = presets.load(preset)
    scene.run()
    ball = next(o for o in scene.objects() if o.name == "Ball")
    pull = (G * cavendish.WEIGHT / (cavendish.DISTANCE * cavendish.DISTANCE)).value
    moved = scene.reading(ball.id).x[0].value
    assert 1.0 < moved / (0.5 * pull * 120.0**2) < 1.01  # the gap closes: the pull grows
    rows = readings.evidence(scene, preset)
    assert [row["verdict"] for row in rows] == ["agrees", "agrees", "agrees", "undecided"]
    assert abs(rows[1]["measured"]["value"] - 5.482) < 1e-3  # his averaging: 4.88 read as 5.88
    assert abs(rows[0]["prediction"]["value"] - 5.5134) < 1e-3


def test_the_planets_turn_mercurys_perihelion_as_clemence_found_and_43_are_left():
    rates = predictions.precomputed("mercury")["rates_arcsec_per_century"]
    alone = rates["the Sun alone"]
    assert 3.9 < alone[0] / alone[1] < 4.1  # the integrator's own turn falls as h^2
    every = rates["every planet"][1] - alone[1]
    assert abs(every - 531.5) < 2.0
    venus = rates["Venus"][1] - alone[1]
    assert abs(venus - 277.856) < 2.0
    rows = readings.evidence(Scene(), presets.find_preset("MERCURYS_PERIHELION"))
    # P12 (item 102): Newton alone disagrees at 68 sigma; with Einstein's first omitted term carried
    # as its model error, the second row agrees
    assert [row["verdict"] for row in rows] == ["disagrees", "agrees"]
    assert 43.0 < 574.095 - rows[0]["prediction"]["value"] < 45.0
    assert 67.0 < rows[0]["separation"] < 69.0  # 0.41 and 0.50 in quadrature
    assert rows[1]["model basis"] == "first omitted term"
    assert abs(rows[1]["model error"]["value"] - 42.98) < 0.01  # Einstein (1915), A5.3
    assert rows[1]["prediction"]["value"] == rows[0]["prediction"]["value"]  # Newton's own figure


@pytest.mark.slow
def test_the_venus_run_comes_back_from_its_seed():
    stored = predictions.precomputed("mercury")["rates_arcsec_per_century"]["Venus"]
    again = predictions.perihelion_rate(("Venus",), predictions.MERCURY_STEPS[0])
    assert again == pytest.approx(stored[0], abs=1e-6)


def test_the_float_run_lies_inside_the_worlds_range_on_the_mercury_window():
    # A5.29: the LongRun and the World step the same law; the float run's Mercury must lie
    # inside the World's declared range, and the two nominal runs within a millimetre.
    from simulation.presets.tier5_predictions import long_run_beside_the_world

    apart, world_range, inside = long_run_beside_the_world()
    assert inside and apart < 1e-3 and apart < world_range


@pytest.mark.slow
def test_halleys_own_orbit_comes_back_from_its_seed():
    stored = predictions.precomputed("halley_1705")["runs"]["the Sun alone"]["perihelia_half"]
    again = predictions.halley_1705_return(("Sun",), predictions.HALLEY_STEPS[1])
    assert again == pytest.approx(stored, abs=1e-6)


@pytest.mark.slow
def test_clairauts_orbit_comes_back_from_its_seed():
    # Jupiter and Saturn at h: the last try's run backward and the run forward, about 3 minutes
    label, h = "the Sun, Jupiter and Saturn", predictions.HALLEY_STEPS[0]
    stored = predictions.precomputed("halley_clairaut")["runs"][label]["h"]
    pullers = predictions.HALLEY_SETS[label]
    a_au, miss = stored["tries"][-1]
    back = predictions.previous_perihelion(pullers, a_au, h)
    assert back - predictions.HALLEY_1607_JD == pytest.approx(miss, abs=1e-6)
    again = predictions.clairaut_return(pullers, a_au, h)
    assert again == pytest.approx(stored["perihelia"], abs=1e-6)


@pytest.mark.slow
def test_the_trace_comes_back_from_its_seed():
    # the 1682 errors all taken out: the last try's run backward, about 1 minute
    stored = predictions.precomputed("halley_trace")["trace"]["1682 all four"]
    pullers = predictions.HALLEY_SETS[predictions.TRACE_SET]
    a_au, miss = stored["tries"][-1]
    back = predictions.previous_perihelion(
        pullers, a_au, predictions.HALLEY_STEPS[0], stored["shift"]
    )
    assert back - predictions.HALLEY_1607_JD == pytest.approx(miss, abs=1e-6)
