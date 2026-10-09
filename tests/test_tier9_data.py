"""Tier 9's measured data: the speed of sound and the oscillations of real structures.

Every figure names its source and where in it the figure stands. A handbook's speeds,
printed without an uncertainty, carry the precision their digits show: mild steel's bar
speed, "5200 m/s", is held to half a unit of its hundreds, 50 m/s, read as a bound, so
sigma = 50 / sqrt(3) = 28.9 m/s; rolled aluminium's "5000 m/s" to 500 m/s. Wong's sound in
dry air, 331.29 m/s, has a maximum of 200 ppm. The bridges' frequencies and the slinky's
collapse time are statements: every comparison with them is undecided.
"""

import math

from engine.tier0_kinematics_scalar.quantity import decimal
from simulation import data
from simulation.datasets import find
from simulation.datasets.sound import SPEED


def test_every_figure_names_its_source_and_where_in_it_the_figure_stands():
    for key in ("SOUND", "OSCILLATORS"):
        for measurement in find(key).measurements.values():
            assert measurement.source.citation and measurement.source.where, measurement.label


def test_a_handbooks_speed_carries_the_precision_its_digits_show():
    sound = find("SOUND")
    steel, aluminium = sound["mild steel, bar"], sound["rolled aluminium, bar"]
    assert steel.value.value == 5200.0 and steel.basis == "maximum"
    assert abs(steel.sigma.value - 50 / math.sqrt(3)) < 1e-9
    assert abs(aluminium.sigma.value - 500 / math.sqrt(3)) < 1e-9
    assert abs(sound["mild steel, shear"].sigma.value - 0.5 / math.sqrt(3)) < 1e-12
    air = sound["dry air at 0 C, Wong"]
    assert abs(air.sigma.value - 0.0382541) < 1e-7


def test_a_structures_frequency_printed_without_an_uncertainty_decides_nothing():
    twist = find("OSCILLATORS")["Tacoma Narrows, the twist's frequency"]
    found = data.compare("resonance with the vortices", decimal("1", twist.value.dimension), twist)
    assert twist.sigma is None and found.verdict == "undecided"
    assert decimal("1", SPEED).dimension == find("SOUND")["mild steel, bulk"].value.dimension
