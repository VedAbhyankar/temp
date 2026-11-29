"""The Balmer lines from the radial run, with the reduced-mass correction, against NIST's measured
air wavelengths, compared in wavenumbers (cm^-1). The residuals must lie within the scale of the
fine structure, which the Schrodinger levels of Tier 14b do not contain (it belongs to Tier 16).

Derivation: docs/notes/tier_notes/tier14b.md, "The Balmer lines".
"""

from physics.quantum.atom.balmer import BALMER_LINES, comparisons, within_fine_structure
from simulation.datasets.hydrogen_lines import BALMER_AIR


def measured_air_nm():
    """The record's observed air wavelengths, nm, by line name."""
    return {line["name"]: BALMER_AIR[f"{line['name']}, air, observed"].value.value * 1e9 for line in BALMER_LINES}


def test_the_balmer_lines_match_nist_within_the_fine_structure():
    rows = comparisons(measured_air_nm())
    assert [line["name"] for line in rows] == [line["name"] for line in BALMER_LINES]
    for row in rows:
        assert within_fine_structure(row["residual_cm"]), (
            f"{row['name']}: {row['residual_cm']:.3f} cm^-1 from NIST, beyond the fine structure"
        )
