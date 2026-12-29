"""Tier 11c's measured data: light's speed from Rømer to Evenson, and the bench's ratio of
units, each beside Maxwell's 1/sqrt(mu0 eps0) in its standard uncertainties (docs/guides/data.md)."""

from mathematics.core.quantity import METRE_PER_SECOND, decimal
from simulation.observables import readings
from simulation.epistemic.data import compare
from simulation.datasets import find
from simulation.datasets.light_speed import C, LIGHT_SPEED, across_the_orbit, in_air
from simulation.presets import find_preset
from simulation.scene import Scene


def test_the_dataset_is_registered_with_a_source_for_every_figure():
    assert find("LIGHT_SPEED") is LIGHT_SPEED
    assert all(m.source.citation for m in LIGHT_SPEED.measurements.values())


def test_evenson_agrees_with_maxwell_and_the_old_figures_without_an_uncertainty_decide_nothing():
    evenson = compare("Maxwell", C, LIGHT_SPEED["Evenson 1972, the methane laser"])
    assert evenson.verdict == "agrees" and abs(evenson.separation - 1.6364) < 1e-4
    for label in (
        "Fizeau 1849, as Maxwell quoted it",
        "Foucault's speed of light in vacuum, 1862, repeated",
        "The speed of light as received before Foucault, 1862",
        "Weber and Kohlrausch: the ratio of the units of charge",
    ):
        assert compare("Maxwell", C, LIGHT_SPEED[label]).verdict == "undecided"
    roemer = LIGHT_SPEED["Rømer: light across the Earth's orbit"]
    assert roemer.value.value == 1320.0
    assert abs(across_the_orbit(C).value - 998.0095) < 1e-3
    assert compare("Maxwell", across_the_orbit(C), roemer).verdict == "undecided"


def test_foucaults_bound_puts_his_speed_in_space_beyond_five_sigma_of_maxwell():
    foucault = LIGHT_SPEED["Foucault's speed of light in vacuum, 1862"]
    assert abs(foucault.sigma.value - 500e3 / 3**0.5) < 1.0  # a maximum, sigma = a / sqrt 3
    found = compare("Maxwell", C, foucault)  # 'dans l'espace', C. R. 55 p. 501: c itself
    assert found.verdict == "disagrees" and abs(found.separation - 6.209) < 1e-3
    in_air_reading = compare("Maxwell", in_air(C), foucault)  # the old summary's reading
    assert in_air_reading.verdict == "disagrees" and 5.87 < in_air_reading.least < 5.88


def test_the_sheets_preset_sets_the_scenes_c_beside_every_measurement():
    preset = find_preset("SHEETS_IN_ONE_DIMENSION")
    scene = Scene()
    preset.build(scene)
    rows = readings.evidence(scene, preset)
    assert len(rows) == len(LIGHT_SPEED.measurements)
    assert [row["verdict"] for row in rows].count("agrees") == 1


def test_light_at_ten_metres_a_second_disagrees_with_evenson():
    scene = Scene()
    scene.set_speed_of_light(decimal("10", METRE_PER_SECOND))
    rows = find_preset("SHEETS_IN_ONE_DIMENSION").evidence(scene)
    evenson = [r for r in rows if r[2].label.startswith("Evenson")][0]
    assert compare(*evenson).verdict == "disagrees"
