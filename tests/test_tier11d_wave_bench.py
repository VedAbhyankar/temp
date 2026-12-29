"""Tier 11d's wave bench: steady patterns of light that rays cannot make, each from a closed form
of the engine, each refused outside the regime it holds in, each read by a probe."""

import math

import pytest

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, decimal
from mathematics.geometry.vector import Vector2
from physics.electromagnetism.optics import diffraction, interference, layers
from physics.electromagnetism.optics.guides import HERTZ
from simulation.observables import optics_readings, system_readings, wave_bench_readings
from simulation.mixins.optics import LIGHT_SPEED, medium
from simulation.scene import Scene


def m(text):
    return decimal(text, METRE)


def d(text):
    return decimal(text, DIMENSIONLESS)


def hz(text):
    return decimal(text, HERTZ)


def bench(*what_ifs):
    scene = Scene()
    scene.add_wave_bench("Bench")
    for what in what_ifs:
        scene.set_bench_what_if("Bench", what)
    return scene


def row(scene, name):
    [found] = [e for e in wave_bench_readings.bench_row(scene, "Bench")["experiments"]
               if e["name"] == name]  # fmt: skip
    return found


def figures(experiment):
    return {f["label"]: f for f in experiment["facts"]}


UNIT = 0.0254 / 178000.0  # 1/178000 inch, in metres


def test_a_steady_bench_ignores_the_clock_and_keeps_its_patterns():
    scene = bench()
    scene.add_disc("Bench", "Disc", m("1e-3"), m("589.3e-9"), m("1"), m("1.5e-3"))
    first = scene.wave_bench("Bench").experiments["Disc"]
    before = row(scene, "Disc")
    kept = first.cache.copy()
    scene.set_step_size(decimal("1e-3", SECOND))
    for _ in range(3):
        scene.step()
    assert row(scene, "Disc")["curves"][0]["y"] == before["curves"][0]["y"]
    assert first.cache.keys() == kept.keys()
    with pytest.raises(ValueError, match="already holds"):
        scene.add_disc("Bench", "Disc", m("1e-3"), m("589.3e-9"), m("1"), m("1.5e-3"))
    scene.add_optical_table("Table")
    with pytest.raises(ValueError, match="wave bench"):
        scene.wave_bench("Table")


def test_each_pattern_is_refused_outside_the_regime_of_its_closed_form():
    scene = bench()
    with pytest.raises(ValueError, match="A11.83"):  # a screen 1 cm from slits 1 mm apart
        scene.add_double_slit("Bench", "Near", m("1e-3"), m("1e-4"), [m("5e-7")], m("0.01"),
                              m("5e-3"))  # fmt: skip
    with pytest.raises(ValueError, match="A11.83"):  # 2 wavelengths behind a slit
        scene.add_slit("Bench", "Close", m("1e-6"), m("5e-7"), m("1e-6"), m("1e-5"))
    with pytest.raises(ValueError, match="A11.83"):  # J0's argument past 25
        scene.add_disc("Bench", "Wide", m("1e-3"), m("5.893e-7"), m("1"), m("5e-3"))
    with pytest.raises(ValueError, match="A11.83"):  # 30 degrees in glass, under the critical angle
        scene.add_gap("Bench", "Short", "N-BK7", "air", d("0.5236"), m("5e-7"), [m("1e-7")],
                      m("6e-7"))  # fmt: skip
    with pytest.raises(ValueError, match="A11.83"):
        scene.add_newtons_rings("Bench", "Many", m("1"), [m("5.7e-7")], count=21)
    assert not scene.wave_bench("Bench").experiments


def test_the_flip_makes_newtons_centre_dark_and_its_removal_makes_it_bright():
    wavelength = m("570.95e-9")
    scene = bench()
    scene.add_newtons_rings("Bench", "Rings", m("1"), [wavelength])
    found = figures(row(scene, "Rings"))
    assert found["reflectance at the contact, 571.0 nm"]["value"] < 1e-12
    air = medium("air").at(wavelength).value
    for k in range(1, 7):  # the brightest parts at 1, 3, 5, ... quarter wavelengths of air
        gap = found[f"bright ring {k} gap, 571.0 nm"]
        expected = (2 * k - 1) * wavelength.value / (4.0 * air) / UNIT
        assert abs(gap["value"] - expected) <= gap["radius"] + 1e-9
        assert abs(gap["value"] - (2 * k - 1)) < 2e-4  # Newton's 1, 3, 5, 7, 9, 11 / 178000 in
    flat = bench("no half-wave flip")
    flat.add_newtons_rings("Bench", "Rings", m("1"), [wavelength])
    unflipped = row(flat, "Rings")
    assert wave_bench_readings.bench_row(flat, "Bench")["what ifs"] == ["no half-wave flip"]
    centre = figures(unflipped)["reflectance at the contact, 571.0 nm"]["value"]
    assert centre > 0.15 and "bright centre, 571.0 nm" in figures(unflipped)
    for k in range(1, 7):  # with no flip the bright rings sit at even multiples
        gap = figures(unflipped)[f"bright ring {k} gap, 571.0 nm"]["value"]
        assert abs(gap - 2 * k) < 2e-4
    soap = bench()
    soap.add_film_wedge("Bench", "Soap", "water", [m("550e-9")], m("300e-9"))
    top = figures(row(soap, "Soap"))["reflectance at zero thickness, 550.0 nm"]
    assert top["value"] < 1e-12  # one flip: the thin top reflects nothing
    soap.set_bench_what_if("Bench", "no half-wave flip")
    top = figures(row(soap, "Soap"))["reflectance at zero thickness, 550.0 nm"]
    assert abs(top["value"] - 0.07878) < 1e-4  # without it the top reflects as the bare surface
    with pytest.raises(ValueError, match="A11.84"):
        soap.set_bench_what_if("Bench", "light without colours")


def test_a_curve_in_floats_agrees_with_the_layer_matrix():
    scene = bench()
    wavelength = m("550e-9")
    scene.add_film_wedge("Bench", "Soap", "water", [wavelength], m("300e-9"))
    [curve] = wave_bench_readings.sheet_of(scene.wave_bench("Bench"),
                                           scene.wave_bench("Bench").experiments["Soap"]).curves
    n_water = medium("water").at(wavelength)
    n_air = medium("air").at(wavelength)
    for t in (0.0, 30e-9, 103e-9, 170e-9, 290e-9):
        matrix = layers.stack(n_air, [layers.Layer(n_water, m(str(t)))], n_air, Quantity(0.0),
                              wavelength).reflectance
        assert abs(curve.f(t) - matrix.value) < 1e-12


def test_two_slits_put_bright_fringes_where_the_path_differs_by_whole_wavelengths():
    scene = bench()
    wavelength = m("576.58e-9")
    scene.add_double_slit("Bench", "Young", m("0.2e-3"), m("0.01e-3"), [wavelength], m("1"),
                          m("15e-3"))  # fmt: skip
    found = figures(row(scene, "Young"))
    spacing = found["fringe spacing lambda L / d, 576.6 nm"]
    assert abs(spacing["value"] - 2.8829) < 1e-4  # mm: lambda L / d
    expected = interference.fringe_positions(m("0.2e-3"), wavelength, m("1"), 6)
    marks = {mk["label"]: mk["x"] for mk in row(scene, "Young")["marks"]}
    for k in range(1, 5):
        found_at = marks[f"bright {k}, 576.6 nm"]  # the slits' width pulls each fringe inward
        assert 0.998 * expected[k].value < found_at < expected[k].value
    read = found["wavelength read from fringe 4, d sin(theta) / m, 576.6 nm"]
    assert abs(read["value"] - 576.58) < 0.5  # nm, Young's reading of the screen


def test_the_disc_shadow_is_bright_on_its_axis_as_the_open_wave_is():
    scene = bench()
    scene.add_disc("Bench", "Disc", m("1e-3"), m("589.3e-9"), m("1"), m("1.5e-3"))
    found = figures(row(scene, "Disc"))
    on_axis = found["on the axis behind the disc, Fresnel's integral"]
    closed = found["on the axis, closed form z^2 / (z^2 + a^2)"]
    assert abs(on_axis["value"] - closed["value"]) <= on_axis["radius"] + closed["radius"]
    assert abs(closed["value"] - diffraction.disc_on_axis(m("1e-3"), m("1")).value) < 1e-15
    assert found["on the axis, the ray model"]["value"] == 0.0
    wave, shadow = row(scene, "Disc")["curves"]
    assert wave["y"][0] > 0.99 and shadow["y"][0] == 0.0 and shadow["step"]


def test_a_slit_narrowed_sends_its_power_outside_the_geometric_image():
    scene = bench()
    shares = []
    for width in (60, 20, 3):
        scene.add_slit("Bench", f"Slit {width}", m(str(width * 0.5e-6)), m("0.5e-6"), m("50e-6"),
                       m("100e-6"))  # fmt: skip
        found = figures(row(scene, f"Slit {width}"))
        shares.append(found["share of the slit's power inside the geometric image, error estimated"]["value"])
        number = found["Fresnel number (a/2)^2 / (lambda z)"]["value"]
        assert abs(number - (width / 2.0) ** 2 / 100.0) < 1e-9  # (width/2)^2 / (lambda z)
    assert shares[0] > 0.9 and 0.8 < shares[1] < shares[0] and shares[2] < 0.1


def test_light_tunnels_the_gap_by_the_closed_form_and_the_layer_matrix_alike():
    scene = bench()
    scene.add_gap("Bench", "Gap", "N-BK7", "air", d(str(math.pi / 4.0)), m("500e-9"),
                  [m("100e-9"), m("200e-9"), m("500e-9")], m("600e-9"))  # fmt: skip
    found = figures(row(scene, "Gap"))
    for nm in (100, 200, 500):
        closed = found[f"s-light across a gap of {nm} nm, closed form"]
        matrix = found[f"s-light across a gap of {nm} nm, layer matrix"]
        assert abs(closed["value"] - matrix["value"]) <= closed["radius"] + matrix["radius"]
        assert found[f"the ray model across a gap of {nm} nm"]["value"] == 0.0
    assert found["s-light across a gap of 100 nm, closed form"]["value"] > 0.6
    assert found["s-light across a gap of 500 nm, closed form"]["value"] < 0.02


def test_a_quarter_wave_of_the_ideal_index_reflects_nothing_at_its_wavelength():
    scene = bench()
    scene.add_coating("Bench", "Ideal", d("1.2316"), "N-BK7", m("550e-9"), m("400e-9"),
                      m("700e-9"))  # fmt: skip
    found = figures(row(scene, "Ideal"))
    assert found["coated glass reflects at 550.0 nm"]["value"] < 1e-6
    assert abs(found["bare glass reflects at 550.0 nm"]["value"] - 0.0423) < 1e-4
    assert abs(found["ideal index sqrt(n_air n_glass) at 550.0 nm"]["value"] - 1.2325) < 1e-4


def test_metal_plates_pass_waves_above_their_cutoff_only():
    scene = bench()
    scene.add_plates("Bench", "Plates", m("0.1"), [hz("1e9"), hz("3e9")], hz("4e9"))
    found = figures(row(scene, "Plates"))
    assert abs(found["lowest cutoff, c / 2a"]["value"] - 1.49896229) < 1e-7  # GHz
    assert "at 1 GHz the wave dies along the plates, e-fold in" in found
    speed = found["at 3 GHz the wave travels along the plates at"]["value"]
    assert abs(speed - math.sqrt(1.0 - (1.49896229 / 3.0) ** 2)) < 1e-7


def test_a_probe_reads_the_closed_form_and_stays_on_the_screen():
    scene = bench()
    wavelength = m("576.58e-9")
    scene.add_double_slit("Bench", "Young", m("0.2e-3"), m("0.01e-3"), [wavelength], m("1"),
                          m("15e-3"))  # fmt: skip
    assert row(scene, "Young")["probe"] is None
    scene.move_probe("Bench", "Young", m("2.8e-3"))
    probe = row(scene, "Young")["probe"]
    theta = Quantity(math.atan(2.8e-3))
    closed = interference.double_slit(m("0.2e-3"), m("0.01e-3"), wavelength, theta).value
    assert probe["x"] == 2.8e-3 and probe["values"][0]["value"] == pytest.approx(closed)
    with pytest.raises(ValueError, match="A11.85"):
        scene.move_probe("Bench", "Young", m("0.5"))
    scene.move_probe("Bench", "Young", None)
    assert row(scene, "Young")["probe"] is None
    assert "probe" not in "\n".join(system_readings.report_lines(scene))


def test_the_plates_probe_stands_at_a_frequency_not_a_length():
    scene = bench()
    scene.add_plates("Bench", "Plates", m("0.1"), [hz("2e9")], hz("3.5e9"))
    scene.move_probe("Bench", "Plates", hz("1.6e9"))
    probe = row(scene, "Plates")["probe"]
    assert probe["values"][0]["value"] == pytest.approx(math.sqrt(1.0 - (1.49896229 / 1.6) ** 2))
    with pytest.raises(Exception, match="must be in"):
        scene.move_probe("Bench", "Plates", m("1"))


def test_a_path_of_least_time_bends_by_snells_law_with_the_speeds_for_indices():
    scene = Scene()
    scene.add_optical_table("Beach", ambient="vacuum", size=m("60"))
    along = Vector2(d("1"), d("0"))
    speed = decimal("7", METRE / SECOND), decimal("2", METRE / SECOND)
    scene.add_fermat_path("Beach", "Run", Vector2(m("0"), m("20")), Vector2(m("30"), m("-10")),
                          Vector2(m("0"), m("0")), along, *speed)  # fmt: skip
    [path] = optics_readings.table_row(scene, "Beach")["fermat"]
    facts = {f["label"]: f for f in path["facts"]}
    ratio = facts["sin(theta1) / sin(theta2)"]
    assert abs(ratio["value"] - 3.5) <= ratio["radius"] + 1e-12  # the speeds' ratio
    assert facts["time the straight line loses"]["value"] > 1.0
    assert abs(path["crossing"][0] - 27.6212) < 1e-4 and path["crossing"][1] == 0.0
    with pytest.raises(ValueError, match="A11.86"):
        scene.add_fermat_path("Beach", "Slow", Vector2(m("0"), m("20")), Vector2(m("30"), m("-10")),
                              Vector2(m("0"), m("0")), along, decimal("0", METRE / SECOND),
                              speed[1])  # fmt: skip
    with pytest.raises(ValueError, match="opposite"):  # both ends on one side
        scene.move_fermat_point("Beach", "Run", "end", Vector2(m("30"), m("10")))
    assert scene.optical_table("Beach").fermat["Run"]["end"][1].value == -10.0
    scene.move_fermat_point("Beach", "Run", "end", Vector2(m("30"), m("-20")))
    [moved] = optics_readings.table_row(scene, "Beach")["fermat"]
    again = {f["label"]: f for f in moved["facts"]}["sin(theta1) / sin(theta2)"]
    assert abs(again["value"] - 3.5) <= again["radius"] + 1e-12


def test_a_charge_faster_than_light_in_water_leaves_a_cone_the_wavelets_touch():
    scene = bench()
    c = LIGHT_SPEED
    scene.add_charge("Bench", "Fast", Vector2(m("0"), m("0")),
                     0.8 * c * Vector2(d("1"), d("0")), d("2"))  # fmt: skip
    found = figures(row(scene, "Fast"))
    angle = found["light's angle to the path, acos(1 / n beta)"]
    assert abs(angle["value"] - math.degrees(math.acos(1.0 / 1.6))) < 1e-9
    assert angle["value"] == pytest.approx(51.3178, abs=1e-4)
    gap = found["largest gap between a wavelet's radius and its distance to the cone"]
    assert gap["value"] + gap["radius"] < 1e-12  # each wavelet touches the cone: Huygens
    scene.add_charge("Bench", "Slow", Vector2(m("0"), m("0")),
                     0.4 * c * Vector2(d("1"), d("0")), d("2"))  # fmt: skip
    slow = figures(row(scene, "Slow"))
    assert "no cone: the charge is slower than light in the medium" in slow
    with pytest.raises(ValueError, match="A11.87"):
        scene.add_charge("Bench", "Past", Vector2(m("0"), m("0")),
                         1.01 * c * Vector2(d("1"), d("0")), d("2"))  # fmt: skip
