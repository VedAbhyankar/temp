"""The language gaps the book's worlds found (docs/book/OUTLINE.md, Chapter 5, 2026-12-26), each a rule of
docs/language/specification.md checked on its semantics."""

from __future__ import annotations

from fractions import Fraction

from mathematics.quantity import Dimension
from simulation.language import parser, printer, tables
from tests.test_language_evaluate import contains, ev, quantity_of


def test_a_fraction_before_its_unit_is_one_quantity_rule_4_4a():
    """`1 / 6 s` is a sixth of a second; `3 * 1 / 6 s` three of them; a number after `/` divides what stands before."""
    sixth = quantity_of(ev("1 / 6 s"))
    assert sixth.dimension == Dimension(time=1) and contains(sixth, Fraction(1, 6))
    half = quantity_of(ev("3 * 1 / 6 s"))
    assert half.dimension == Dimension(time=1) and contains(half, Fraction(1, 2))
    chained = quantity_of(ev("0.65 m / 65 / 143 m/s"))
    assert chained.dimension == Dimension(time=1) and contains(chained, Fraction(1, 14300))
    rate = quantity_of(ev("1 / (6 s)"))
    assert rate.dimension == Dimension(time=-1) and contains(rate, Fraction(1, 6))


def test_a_fraction_numeral_prints_as_it_was_written():
    source = 'scene "s"\n\ntier 1\n\nstep 1 / 6 s\n'
    assert "step 1 / 6 s" in printer.write_program(parser.parse(source), tables.load_constructs())
