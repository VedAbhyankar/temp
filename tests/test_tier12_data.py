"""Tier 12 - Boyle's table of the condensation of the air, read with the scatter of its own
rows: 25 readings of the mercury the shut air bore, each sigma 0.36% of its reading,
about a sixteenth of an inch at the start and seven at the end."""

import math

from engine.tier12_thermodynamics import statistics
from simulation.datasets import find
from simulation.datasets.thermal import (
    BOYLE_ROWS,
    boyle_hypothesis_constant,
    boyle_row,
    decimal_text,
)


def test_boyles_sixteenths_become_exact_decimals_and_every_row_keeps_its_source():
    assert decimal_text("29 2/16") == "29.1250" and decimal_text("37") == "37.0000"
    table = find("THERMAL")
    assert len(table.measurements) == 25
    for spaces, printed in BOYLE_ROWS:
        row = boyle_row(spaces)
        assert row.value.value == float(decimal_text(printed))
        assert row.source.citation.startswith("R. Boyle") and row.basis.startswith("scatter")


def test_the_scatter_is_a_third_of_a_percent_and_the_residuals_hold_no_trend():
    share = boyle_row(48).sigma.value / boyle_row(48).value.value
    assert 0.0030 < share < 0.0040
    assert 0.0625 < boyle_row(48).sigma.value < 2 * 0.0625  # one to two sixteenths of an inch
    k = boyle_hypothesis_constant()
    xs = [math.log(a) for a, _ in BOYLE_ROWS]
    ys = [math.log(boyle_row(a).value.value * a / k) for a, _ in BOYLE_ROWS]
    _, slope, error, _ = statistics.line_fit(xs, ys)
    assert abs(slope) < 3 * error  # a residual that grows with the compression: none seen
