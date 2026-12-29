"""Tier 14a's electron double slit: Tonomura et al.'s build-up of the pattern, one electron at a
time, drawn from Tier 11d's two-slit intensity at de Broglie's wavelength (A8, A11.69, A14a.5).

The test is the build-up's agreement with the pattern: the arrivals, drawn from a recorded seed,
fall in the bins of the two-slit probability within four standard deviations of the chi-squared
count. The geometry is illustrative and unverified (docs/notes/tier_notes/tier14a.md).
"""

from simulation.mechanics.wave_runs import double_slit_buildup


def test_the_seeded_buildup_follows_the_two_slit_pattern_within_four_sigma():
    result = double_slit_buildup()
    assert result["electrons"] == 20000
    assert abs(result["chi_squared_sigma"]) < 4.0, result["chi_squared_sigma"]
