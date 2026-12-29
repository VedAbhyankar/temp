"""Tier 10's measured data, each figure traced to its source.

Four runs of a 2.4 m Foucault pendulum at 26.9208 degrees south turned its plane at
6.8, 6.8, 7.0 and 7.1 degrees an hour, each to a standard error of 0.3 (Scatena and
Cammarosano 2026). Two double pendulums released alike parted as e^(7.5 t), the 1.5
1/s a standard error of a weighted average (Shinbrot et al. 1992, note 25). Two
slinkies dropped from rest collapsed in 0.27 s, one frame, 0.01 s, the uncertainty
the authors take (Cross and Wheatland 2012). A billiard ball's times down eight tracks
come with no uncertainty, and decide nothing alone. Every figure names its source and
the table or section it was read from; what could not be read is listed in
docs/project/sources/TO_READ.md.
"""

import math

from registry_checks import ROOT

from mathematics.core.quantity import DIMENSIONLESS, Dimension, Quantity
from simulation.epistemic import data
from simulation.datasets import find

SIDEREAL_RATE = 2.0 * math.pi / 86164.0905  # rad/s, the Earth's turning


def test_every_tier_10_figure_names_its_source_and_where_in_it():
    for key in ("PENDULUMS", "CHAOS", "DESCENTS"):
        for measurement in find(key).measurements.values():
            source = measurement.source
            assert source.citation and source.where and source.url, measurement.label
    listed = (ROOT / "docs" / "project" / "sources" / "TO_READ.md").read_text(encoding="utf-8")
    for unread in ("D10.1 ", "D10.10", "D10.15", "D10.23", "D10.26"):
        assert unread in listed


def test_the_sine_law_agrees_with_each_run_at_blumenau():
    latitude = math.radians(find("PENDULUMS")["Blumenau's latitude, deg south"].value.value)  # the nominal midpoint (A0.48)
    rate = SIDEREAL_RATE * math.sin(latitude)  # 6.810 deg/h, as the authors expect
    assert abs(math.degrees(rate) * 3600.0 - 6.810) < 5e-4
    prediction = Quantity(rate, Dimension(time=-1), radius=1e-12)
    for run in range(1, 5):
        found = data.compare("the sine law", prediction, find("PENDULUMS")[f"Blumenau, run {run}"])
        assert found.verdict == "agrees" and found.separation < 1.0


def test_shinbrots_exponent_is_a_standard_uncertainty_and_his_simulation_a_statement():
    chaos = find("CHAOS")
    measured = chaos["Shinbrot's double pendulum, lambda"]
    assert measured.basis == "standard" and abs(measured.sigma.value - 1.5) < 1e-12
    assert chaos["Shinbrot's simulation, lambda"].sigma is None  # a computation decides nothing


def test_the_slinkys_collapse_and_a_descent_without_an_uncertainty():
    pendulums, descents = find("PENDULUMS"), find("DESCENTS")
    mass = pendulums["Slinky B's mass"].value.value
    period = pendulums["Slinky B's observed fundamental period"].value.value
    stiffness = 16.0 * mass / period**2  # an ideal slinky's T0 = 4 sqrt(m / k), Eq. 38
    collapse = Quantity(math.sqrt(mass / (3.0 * stiffness)), Dimension(time=1), radius=1e-6)
    found = data.compare("an ideal slinky", collapse, pendulums["Slinky B's collapse time"])
    assert found.verdict == "agrees" and 1.0 < found.separation < 2.0  # 0.2555 s against 0.27
    line = data.compare("any", Quantity(0.74, Dimension(time=1)), descents["Path P1, time"])
    assert line.verdict == "undecided"
    assert descents["The drop, 2a"].value.dimension == Dimension(length=1)
    assert DIMENSIONLESS == pendulums["Blumenau's latitude, deg south"].value.dimension
