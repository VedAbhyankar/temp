"""Tier 13b's measured data: every figure keeps its source, the page or table it was read
from, and its kind of uncertainty; a figure no source could give stays out
(docs/project/sources/TO_READ.md)."""

from mathematics.core.quantity import DIMENSIONLESS, decimal
from simulation.epistemic import data
from simulation.datasets import find
from simulation.datasets.relativity import (
    BERTOZZI_ENERGIES_MEV,
    BERTOZZI_SPEEDS_SQUARED,
    MICHELSON_MORLEY_EVENING,
    MICHELSON_MORLEY_NOON,
)


def test_every_relativity_figure_names_its_source_and_where_in_it():
    for key in ("RELATIVITY", "PARTICLES"):
        for measurement in find(key).measurements.values():
            assert measurement.source.citation and measurement.source.where, measurement.label
            assert measurement.source.url.startswith("https://"), measurement.label


def test_michelson_and_morleys_bound_excludes_the_ethers_fringe_and_allows_none():
    limit = find("RELATIVITY")["fringe shift on turning through a right angle"]
    ether = data.compare("the ether", decimal("0.4", DIMENSIONLESS), limit)
    assert ether.verdict == "excluded" and abs(ether.separation - 20.0) < 1e-12
    assert data.compare("no shift", decimal("0", DIMENSIONLESS), limit).verdict == "allowed"


def test_the_transcribed_tables_have_seventeen_marks_a_row_and_bertozzi_five_runs():
    for table in (MICHELSON_MORLEY_NOON, MICHELSON_MORLEY_EVENING):
        assert len(table) == 3 and all(len(row) == 17 for row in table)
    assert len(BERTOZZI_ENERGIES_MEV) == len(BERTOZZI_SPEEDS_SQUARED) == 5


def test_the_muons_figures_carry_standard_uncertainties_as_printed():
    ring = find("RELATIVITY")["positive muon's mean life in the ring"]
    assert abs(ring.sigma.value - 0.058e-6) < 1e-15
    rest = find("PARTICLES")["positive muon's mean life at rest"]
    assert abs(rest.value.value - 2.1969803e-6) < 1e-15
    assert abs(rest.sigma.value - 2.2e-12) < 1e-20
