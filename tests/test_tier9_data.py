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


def test_the_millennium_bridges_figures_are_dallards_by_page_and_no_untraced_crowd_is_held():
    rows = find("OSCILLATORS")
    modes = {"centre": (0.48, "0.48"), "south": (0.80, "0.80"), "north": (1.03, "1.03")}
    for span, (hertz, printed) in modes.items():
        row = rows[f"Millennium Bridge, {span} span, lateral"]
        assert row.value.value == hertz and "Dallard" in row.source.citation
        assert "p. 33" in row.source.where and printed in row.source.where
    low = rows["Millennium Bridge, damping ratio measured, low end"]
    high = rows["Millennium Bridge, damping ratio measured, high end"]
    design = rows["Millennium Bridge, damping ratio assumed in design"]
    assert (low.value.value, high.value.value, design.value.value) == (0.006, 0.008, 0.005)
    assert all("p. 21" in row.source.where for row in (low, high, design))
    walker = rows["Millennium Bridge, damping per walker"]
    assert walker.value.value == 300.0 and "Dallard" in walker.source.citation
    assert "p. 27" in walker.source.where
    mass = rows["Millennium Bridge, south span, modal mass, measured"]
    assert mass.value.value == 160000.0 and "p. 33" in mass.source.where
    assert rows["Millennium Bridge, opening day, most people on the deck at once"].value.value == 2000
    lower, upper = (rows["Millennium Bridge, opening day, lower density"],
                    rows["Millennium Bridge, opening day, upper density"])  # fmt: skip
    assert (lower.value.value, upper.value.value) == (1.3, 1.5) and "p. 20" in upper.source.where
    south = rows["Millennium Bridge, south span, length"]
    assert south.value.value == 108.0 and "p. 17" in south.source.where
    assert rows["Millennium Bridge, deck width"].value.value == 4.0
    assert not [label for label in rows.measurements if "critical crowd" in label]  # DATA.md: left out
