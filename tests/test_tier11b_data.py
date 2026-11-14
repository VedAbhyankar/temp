"""Tier 11b's measured data: every figure keeps its source and where in it; a figure printed
with no uncertainty gives no verdict (docs/guides/data.md, A0.40)."""

from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, decimal
from simulation import data
from simulation.datasets import find


def test_every_induction_figure_names_its_source_and_where_in_it():
    for measurement in find("INDUCTION").measurements.values():
        assert measurement.source.citation and measurement.source.where, measurement.label
        assert measurement.source.url.startswith("https://"), measurement.label


def test_faradays_ring_is_six_inches_across_held_in_metres():
    ring = find("INDUCTION")["Faraday's ring, external diameter"]
    assert ring.value.lower <= 0.1524 <= ring.value.upper


def test_weber_and_kohlrausch_beside_the_speed_of_light_is_undecided():
    ratio = find("INDUCTION")["ratio of the electromagnetic to the electrostatic unit of charge"]
    light = decimal("299792458", METRE_PER_SECOND)
    assert data.compare("1/sqrt(epsilon0 mu0)", light, ratio).verdict == "undecided"
