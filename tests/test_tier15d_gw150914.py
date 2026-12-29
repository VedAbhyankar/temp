"""Tier 15d's GW150914_CHIRP preset: the leading-order sweep from 35 Hz, its refusal point, the orbit in the scene,
and the figures the explainer prints, checked against the engine."""

import math

import pytest

from mathematics.core.quantity import DIMENSIONLESS, SECOND, Quantity
from mathematics.geometry.spacetime import C
from physics.relativity.general.chirp import (
    BREAKDOWN_V_OVER_C,
    HERTZ,
    MAX_V_OVER_C,
    first_corrections,
    refusal_frequency,
    time_to_coalescence,
    velocity_over_c,
)
from physics.relativity.general.inspiral import chirp_mass
from physics.gravitation.units import SUN_GM
from simulation.observables import readings
from simulation.datasets import find
from simulation.datasets.gw150914 import detector_chirp_mass, detector_masses
from simulation.presets import find_preset
from simulation.presets.tier15d import gw150914_chirp
from simulation.scene import Scene

EXPLAINER = find_preset("GW150914_CHIRP").explainer


def test_the_detector_chirp_mass_is_one_plus_z_times_the_source_chirp_mass_and_agrees_with_the_paper():
    mass = detector_chirp_mass()
    assert math.isclose(mass.value, 1.09 * chirp_mass(36.0, 29.0), rel_tol=1e-12)
    assert abs(mass.value - 30.0) < mass.radius  # the paper prints "≃ 30" with no interval
    assert abs(mass.radius / 3 - 1.84) < 0.01  # one standard uncertainty, from Table I


def test_the_dataset_is_registered_with_its_figures_and_the_printed_rise_has_no_uncertainty():
    data = find("GW150914")
    assert data["the rise from 35 to 150 Hz, as printed"].sigma is None
    assert math.isclose(data["source redshift z"].value.value, 0.09)


def test_the_leading_order_time_from_35_hz_is_0p165_s_with_its_standard_uncertainty():
    tau = time_to_coalescence(detector_chirp_mass(), Quantity(35.0, HERTZ), BREAKDOWN_V_OVER_C)
    assert abs(tau.value - 0.16467) < 1e-5
    assert abs(tau.radius / 3 - 0.01647) < 1e-5


def test_the_refusal_points_are_3p8_hz_and_120p9_hz_and_150_hz_is_refused():
    mass = detector_chirp_mass()
    f = refusal_frequency(mass).value
    assert abs(f - 3.823) < 1e-3
    assert math.isclose(velocity_over_c(mass.value, f), MAX_V_OVER_C, rel_tol=1e-12)
    wide = refusal_frequency(mass, BREAKDOWN_V_OVER_C).value
    assert abs(wide - 120.882) < 1e-3
    assert math.isclose(first_corrections(mass.value, wide)[0], 1.0, rel_tol=1e-12)
    with pytest.raises(ValueError):
        time_to_coalescence(mass, Quantity(150.0, HERTZ), BREAKDOWN_V_OVER_C)


def test_the_sweep_table_rows_are_the_times_the_explainer_prints():
    mass = detector_chirp_mass()
    start = time_to_coalescence(mass, Quantity(35.0, HERTZ), BREAKDOWN_V_OVER_C).value
    for frequency, since in ((50.0, "0.101"), (75.0, "0.143"), (100.0, "0.155"), (120.882, "0.159")):
        elapsed = start - time_to_coalescence(mass, Quantity(frequency, HERTZ), BREAKDOWN_V_OVER_C).value
        assert f"{elapsed:.3f}" == since
        assert f"{elapsed:.3f} s" in EXPLAINER


def test_the_corrections_at_35_hz_are_the_explainer_s():
    mass = detector_chirp_mass()
    tau = time_to_coalescence(mass, Quantity(35.0, HERTZ), BREAKDOWN_V_OVER_C).value
    one_pn, tail = first_corrections(mass.value, 35.0)
    assert f"{tau * (1 + one_pn):.3f} s" == "0.237 s"
    assert f"{tau * (1 + one_pn + tail):.3f} s" == "0.111 s"
    assert f"{one_pn:+.2f}" == "+0.44" and f"{tail:+.2f}" == "-0.77"


def test_the_scene_binary_has_the_separation_and_speed_the_explainer_prints():
    m1, m2 = detector_masses()
    total = m1 + m2
    omega = math.pi * 35.0  # the orbital angular frequency at a gravitational-wave frequency of 35 Hz
    separation = (SUN_GM.value * total / omega**2) ** (1.0 / 3.0)
    assert abs(separation / 1e3 - 920) < 2  # km
    assert abs(omega * separation / C.value - 0.337) < 1e-3
    assert "920 km" in EXPLAINER and "57 ms" in EXPLAINER


def test_the_preset_builds_and_its_printed_rise_is_undecided():
    scene = Scene()
    gw150914_chirp(scene)
    rows = readings.evidence(scene, find_preset("GW150914_CHIRP"))
    assert [row["verdict"] for row in rows] == ["undecided"]


def test_the_explainer_prints_the_engine_figures():
    for figure in (
        "30.62 ± 1.84",
        "0.165 s",
        "0.016 s",
        "± 0.049 s",
        "3.8 Hz",
        "120.9 Hz",
        "0.111 s",
        "0.237 s",
        "79.7",
        "28.1",
    ):
        assert figure in EXPLAINER, figure
