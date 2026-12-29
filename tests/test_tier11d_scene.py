"""Tier 11d in the Scene: optical tables of media and rays, their fronts on the clock, their
media from the datasets, their elements kept apart, and air over a hot road."""

import math

import pytest

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from mathematics.geometry.vector import Vector2
from registry_checks import missing_tests, numbered, uncited_enforcers
from simulation.observables import optics_readings, system_readings
from simulation.tier_assumptions.tier11d import ASSUMPTIONS as TIER11D_SCENE_ASSUMPTIONS
from simulation.scene import Scene


def m(text):
    return decimal(text, METRE)


def d(text):
    return decimal(text, DIMENSIONLESS)


def at(x, y):
    return Vector2(m(x), m(y))


ALONG = Vector2(d("1"), d("0"))


def test_the_scene_assumptions_cite_their_ids_and_name_tests_that_exist():
    assert numbered([a.id for a in TIER11D_SCENE_ASSUMPTIONS], 11)
    assert not uncited_enforcers(TIER11D_SCENE_ASSUMPTIONS)
    assert not missing_tests(TIER11D_SCENE_ASSUMPTIONS)


def test_a_front_crosses_a_glass_slab_later_by_n_minus_one_times_its_width():
    scene = Scene()
    scene.add_optical_table("Bench")
    scene.add_slab("Bench", "Glass", at("0.5", "0"), m("0.1"), m("0.05"))
    scene.add_ray("Bench", "Through glass", at("0", "0"), ALONG)
    scene.add_ray("Bench", "Beside it", at("0", "0.1"), ALONG)
    rows = {r["name"]: r["paths"][0] for r in optics_readings.table_row(scene, "Bench")["rays"]}
    table = scene.optical_table("Bench")
    glass = table.elements["Glass"].medium.traced(decimal("589.3e-9", METRE))
    air = table.ambient.traced(decimal("589.3e-9", METRE))
    # the glass ray runs 1 m to the table's edge, 0.1 m of it in glass: its excess optical
    # length over the same metre of air is (n_glass - n_air) times the slab's width
    through = rows["Through glass"]
    assert through["points"][-1][0] == pytest.approx(1.0, abs=1e-12)
    excess = through["optical length"] - air.value * 1.0
    assert abs(excess - ((glass - air) * m("0.1")).value) < 1e-12
    scene.set_step_size(decimal("2e-9", SECOND))
    scene.step()
    fronts = {r["name"]: r["paths"][0]["front"] for r in
              optics_readings.table_row(scene, "Bench")["rays"]}  # fmt: skip
    assert fronts["Beside it"][0] > fronts["Through glass"][0] > 0.54


def test_a_medium_is_a_datasets_or_a_chosen_index_and_a_what_if_is_named():
    scene = Scene()
    scene.add_optical_table("Bench")
    with pytest.raises(ValueError, match="A11.78"):
        scene.add_slab("Bench", "Glass", at("0.5", "0"), m("0.1"), m("0.05"), "crown glass")
    scene.add_slab("Bench", "Odd glass", at("0.5", "0"), m("0.1"), m("0.05"), d("-1.5"))
    scene.add_ray("Bench", "Ray", at("0.3", "0"), Vector2(d("1"), d("0.05")))
    with pytest.raises(ValueError, match="A11.71"):
        scene.optical_table("Bench").paths()
    scene.set_optics_what_if("Bench", "negative index")
    row = optics_readings.table_row(scene, "Bench")
    assert row["what ifs"] == ["negative index"]
    assert row["elements"][0]["provenance"] == "chosen"
    # the ray bends back across the normal: its heading inside turns negative
    [path] = row["rays"][0]["paths"]
    (x0, y0), (x1, y1), (x2, y2) = path["points"][:3]
    assert (y2 - y1) / (x2 - x1) < 0.0 < (y1 - y0) / (x1 - x0)


def test_two_elements_that_would_overlap_are_refused():
    scene = Scene()
    scene.add_optical_table("Bench")
    scene.add_drop("Bench", "Drop", at("0", "0"), m("0.01"))
    with pytest.raises(ValueError, match="A11.79"):
        scene.add_drop("Bench", "Second drop", at("0.015", "0"), m("0.01"))
    scene.add_drop("Bench", "Second drop", at("0.03", "0"), m("0.01"))


def test_air_over_a_hot_road_turns_a_grazing_ray_back_as_the_closed_form_says():
    scene = Scene()
    scene.add_optical_table("Road")
    scene.add_hot_road("Road", "Air", d("50"), d("30"), m("0.1"), m("3"), m("400"))
    road = optics_readings.table_row(scene, "Road")["road"]
    facts = {f["label"]: f for f in road["facts"]}
    steepest = facts["steepest ray turned back, acos(n_road / n_top)"]["value"]
    assert abs(facts["rise of n across the layer"]["value"] - 1.635e-5) < 1e-8
    assert abs(steepest - 0.3276) < 1e-3
    for slope, turned in (("-0.005", True), ("-0.006", False)):
        scene.add_ray("Road", f"Slope {slope}", at("0", "1.5"), Vector2(d("1"), d(slope)))
    rows = {r["name"]: r["paths"][0] for r in optics_readings.table_row(scene, "Road")["rays"]}
    assert rows["Slope -0.005"]["events"] == ["run"] and rows["Slope -0.005"]["heading"] > 0
    assert rows["Slope -0.006"]["events"] == ["ground"]
    assert math.degrees(math.atan(0.005)) < steepest < math.degrees(math.atan(0.006))


def test_a_drop_split_by_fresnels_weights_sends_a_ray_back_near_the_bow():
    scene = Scene()
    scene.add_optical_table("Drop")
    scene.add_drop("Drop", "Raindrop", at("0", "0"), m("0.001"))
    scene.add_ray("Drop", "Sunlight", at("-0.003", "0.00086"), ALONG, split=True)
    lines = system_readings.report_lines(scene)
    assert any("primary bow, 589.3 nm: 42.0" in line for line in lines)
    paths = optics_readings.table_row(scene, "Drop")["rays"][0]["paths"]
    inside = ["partly reflected at Raindrop", "refracted at Raindrop", "escaped"]
    once = [p for p in paths if p["events"] == inside and abs(p["points"][0][0]) < 0.001]
    assert once and 40.0 < 180.0 - abs(once[0]["heading"]) < 42.1
