"""The Balmer lines from the radial run, with the reduced-mass correction, against NIST's measured
air wavelengths, compared in wavenumbers (cm^-1). The residuals must lie within the scale of the
fine structure, which the Schrodinger levels of Tier 14b do not contain (it belongs to Tier 16).

Derivation: docs/tier_notes/tier14b.md, "The Balmer lines".
"""

from engine.tier14b_atom.balmer import BALMER_LINES, comparisons, within_fine_structure


def test_the_balmer_lines_match_nist_within_the_fine_structure():
    rows = comparisons()
    assert [line["name"] for line in rows] == [line["name"] for line in BALMER_LINES]
    for row in rows:
        assert within_fine_structure(row["residual_cm"]), (
            f"{row['name']}: {row['residual_cm']:.3f} cm^-1 from NIST, beyond the fine structure"
        )
