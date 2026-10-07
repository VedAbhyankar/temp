"""Tier 11d's wave-bench presets: the numbers their explainers quote, read from the runs, and
the verdicts of their evidence rows (every one undecided where the source gives no
uncertainty, DATA.md)."""

import pytest

from simulation import presets, readings, system_readings


def run(key):
    scene = presets.load(presets.find_preset(key))
    while not scene.stopped:
        scene.step()
    return scene


def lines(key):
    return "\n".join(system_readings.report_lines(run(key)))


def test_newtons_rings_are_dark_at_the_centre_and_bright_at_odd_gaps_undecided_against_him():
    text = lines("NEWTONS_RINGS")
    assert "reflectance at the contact, 571.0 nm: 2.1" in text
    for gap in ("1.000014", "3.000041", "5.000069", "7.000096", "9.000123", "11.00015"):
        assert f"{gap} /178000 in" in text
    assert "bright ring 1 radius, 571.0 nm: 0.5342258 mm" in text
    preset = presets.find_preset("NEWTONS_RINGS")
    rows = readings.evidence(run("NEWTONS_RINGS"), preset)
    assert len(rows) == 6 and {r["verdict"] for r in rows} == {"undecided"}


def test_youngs_fringes_give_back_his_wavelength_to_the_slits_width():
    text = lines("YOUNGS_DOUBLE_SLIT")
    assert "fringe spacing lambda L / d, 576.6 nm: 2.8829 mm" in text
    assert "wavelength read from fringe 4, d sin(theta) / m, 576.6 nm: 576.0868 nm" in text
    preset = presets.find_preset("YOUNGS_DOUBLE_SLIT")
    [row] = readings.evidence(run("YOUNGS_DOUBLE_SLIT"), preset)
    assert row["verdict"] == "undecided"
    assert pytest.approx(2.26806e-5, rel=1e-4) == float(row["prediction"]["value"])
