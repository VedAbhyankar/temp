"""Tier 11d's wave-bench presets: the numbers their explainers quote, read from the runs, and
the verdicts of their evidence rows (every one undecided where the source gives no
uncertainty, DATA.md)."""

import re

import pytest

from simulation import presets
from simulation.observables import readings, system_readings

GAP = re.compile(
    r"largest gap between a wavelet's radius and its distance to the cone: (\S+) m ± (\S+)"
)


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


def test_a_disc_has_a_bright_spot_where_rays_have_a_shadow():
    text = lines("POISSONS_SPOT")
    assert "on the axis behind the disc, Fresnel's integral: 1 ± 3e-05" in text
    assert "on the axis, closed form z^2 / (z^2 + a^2): 0.999999" in text
    assert "on the axis, the ray model: 0 ± 0" in text
    assert "at the shadow's edge, Fresnel's integral: 0.2983594" in text
    assert presets.find_preset("POISSONS_SPOT").evidence is None


def test_light_tunnels_the_gap_the_rays_cannot_cross():
    text = lines("LIGHT_TUNNELS")
    assert "the field falls e-fold in: 200.9618 nm" in text
    assert "s-light across a gap of 100 nm, closed form: 0.6099965" in text
    assert "s-light across a gap of 500 nm, layer matrix: 0.01162792" in text
    assert "the ray model across a gap of 200 nm: 0 ± 0" in text


def test_plates_pass_a_wave_above_their_cutoff_and_stop_it_below():
    text = lines("WAVEGUIDE_CUTOFF")
    assert "lowest cutoff, c / 2a: 1.498962 GHz" in text
    assert "at 1 GHz the wave dies along the plates, e-fold in: 0.04272943 m" in text
    assert "at 2 GHz the wave travels along the plates at: 0.6620257 c" in text


def test_a_soap_film_reflects_nothing_at_its_top_and_most_at_a_quarter_wave():
    text = lines("SOAP_FILM_COLOURS")
    assert "quarter-wave thickness lambda / 4n, 550.0 nm: 103.0207 nm" in text
    assert "reflectance at a quarter wave, 550.0 nm: 0.07878147" in text
    assert "reflectance at zero thickness, 550.0 nm: 1.8" in text
    scene = presets.load(presets.find_preset("SOAP_FILM_COLOURS"))
    scene.set_bench_what_if("Soap film", "no half-wave flip")
    flipped = "\n".join(system_readings.report_lines(scene))
    assert "reflectance at zero thickness, 550.0 nm: 0.07878147" in flipped
    assert "what ifs: no half-wave flip" in flipped


def test_a_quarter_wave_of_the_ideal_index_cancels_and_magnesium_fluoride_leaves_a_little():
    text = lines("ANTI_REFLECTION_COATING")
    assert "coated glass reflects at 589.3 nm: 9.926318e-09" in text
    assert "coating's index at 589.3 nm: 1.377712" in text
    assert "coated glass reflects at 589.3 nm: 0.0124421" in text
    assert "bare glass reflects at 589.3 nm: 0.04210164" in text


def test_a_charge_at_eight_tenths_c_in_n_2_leaves_a_cone_and_at_four_tenths_none():
    text = lines("CHERENKOV_CONE")
    assert "light's angle to the path, acos(1 / n beta): 51.31781°" in text
    assert "cone's half angle at the charge, 90° less the light's angle: 38.68219°" in text
    # The gap's range holds zero (Huygens: each wavelet touches the cone). Since the square root
    # rounds outward (db97b569), the value is a float residual, 2.8e-17 m, and its radius 3e-15 m.
    value, radius = (float(part) for part in GAP.search(text).groups())
    assert abs(value) <= radius < 1e-12
    assert text.count("no cone: the charge is slower than light in the medium") == 1


def test_the_lifeguards_quickest_path_bends_so_that_the_sines_keep_the_speeds_ratio():
    text = lines("LIFEGUARD_FERMAT")
    assert "crosses at (27.6212, 0) m" in text
    assert "time of the path of least time: 10.0112 s" in text
    assert "time of the straight line: 11.11168 s" in text
    assert "sin(theta1) / sin(theta2): 3.5 ±" in text


def test_a_slit_narrowed_leaves_the_sharp_shadow_and_the_blur_holds_nine_tenths():
    text = lines("SLIT_NARROWED")
    assert "Fresnel number (a/2)^2 / (lambda z): 9 ±" in text
    assert "Fresnel number (a/2)^2 / (lambda z): 1 ±" in text
    inside = "share of the slit's power inside the geometric image, error estimated"
    assert f"{inside}: 0.9390296" in text
    assert f"{inside}: 0.08963623" in text
    assert "share inside the image widened by the blur, error estimated: 0.9026213" in text
