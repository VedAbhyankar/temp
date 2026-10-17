# Tier 16b: the fine structure of hydrogen

Units are SI for the constants and cm⁻¹ for the levels, the spectroscopist's unit: a wavenumber, 1 cm⁻¹ = 29.979 GHz for the frequency of light with that wavenumber. The levels are energies above the ground state unless a line says otherwise, and E_nj denotes a Dirac level with principal number n and total angular momentum j.

## The trigger

Tier 14b's Schrödinger levels depend on n alone (A14b.3: no spin and no fine structure). The n = 2 doublet of hydrogen therefore has no splitting in Tier 14b: 2P3/2 − 2P1/2 = 0 cm⁻¹. NIST's Atomic Spectra Database gives 0.3658881 cm⁻¹ for the same pair (Kramida 2010, H I levels 82259.2850014 and 82258.9191133 cm⁻¹). The trigger is `tests/test_tier16b_fine_structure.py`, written in Tier 14b's vocabulary.

The splitting is 0.3659 cm⁻¹, about 11 GHz. The same n = 2 levels are the upper levels of the Lyman-alpha line, and the doublet is the fine structure of that level.

The run [HYDROGEN_FINE_STRUCTURE](preset:HYDROGEN_FINE_STRUCTURE) draws the n = 2 and n = 3 levels as Schrödinger, Dirac and Dirac with a_e give them, with NIST's splittings beside them. The reader sees Schrödinger's zero lie 7 × 10⁵ standard uncertainties from NIST's 10 969 MHz, and Dirac plus a_e agree with it, while Dirac alone is short by 1692 standard uncertainties.

## Sommerfeld's formula and Dirac's levels

Sommerfeld (1916) took the relativistic Kepler orbits of an electron about a fixed charge and quantised them with the radial quantum number n_r and the azimuthal number k. The quantum number k is the one that Dirac's total angular momentum takes: k = j + 1/2, with k running from 1 to n. With n = n_r + k, Sommerfeld's energy is

    E_nj = mc² [1 + (α / (n_r + √(k² − α²)))²]^(−1/2),   n_r = n − k,

which in Dirac's notation, with δ = j + 1/2 = k, is

    E_nj = mc² [1 + (α / (n − δ + √(δ² − α²)))²]^(−1/2).

Dirac (1928) wrote the first-order equation of Tier 16a's Dirac section for an electron in the Coulomb potential, and solved it for the stationary states. His eigenvalues are the same expression. The two coincide: Sommerfeld's formula and Dirac's levels are one function of n and j, which is A16b.2's statement. Sommerfeld's k is Dirac's δ, so both give 2S1/2 and 2P1/2 the same k = 1, and the same energy.

The energy here is the total energy, rest energy included. The binding energy E_nj − mc² is the quantity the tests and the table use, in cm⁻¹ after dividing by hc.

## The expansion to order α⁴

Write x = (α / (n − δ + √(δ² − α²)))². Then E_nj = mc²(1 + x)^(−1/2). Expand the square root for small α:

    √(δ² − α²) = δ − α²/(2δ) + O(α⁴),

so n − δ + √(δ² − α²) = n − α²/(2δ) + O(α⁴), and

    x = (α²/n²) (1 + α²/(nδ)) + O(α⁶).

The expansion of (1 + x)^(−1/2) is 1 − x/2 + 3x²/8. Substituting x, to order α⁴,

    E_nj − mc² = −mc² [ α²/(2n²) + (α⁴/(2n³)) (1/δ − 3/(4n)) ] + O(α⁶ mc²).

The first term α²/(2n²) is the Bohr energy of Tier 14b, a function of n alone; it is the same for every j. The α⁴ term carries the j-dependence through 1/δ, and it carries the relativistic correction (the −3/(4n) part, which depends on n alone).

## The n = 2 splitting

The figures of this lesson are the engine's closed forms in binary64: estimates, each splitting a difference of energies about 10⁵ times larger, so its rounding stays below 10⁻¹⁰ of it, far below the last digit shown, and the distances in σ statistical (A0.40).

For n = 2, the two levels 2P3/2 and 2P1/2 have δ = 2 and δ = 1. The α⁴ bracket is (1/δ − 3/8): 1/8 for δ = 2 and 5/8 for δ = 1. The difference is

    E(2P3/2) − E(2P1/2) = −mc² (α⁴/16) (1/8 − 5/8) = mc² α⁴ / 32.

The α² term cancels, and so does the 3/(4n) part, because both levels share n. The splitting at this order is mc² α⁴ / 32, with m replaced by the reduced mass μ (A16b.1): μc²α⁴/32 = 10 943.32 MHz = 0.3650300 cm⁻¹.

The exact Dirac value with μ, from the closed form, is 0.3650421 cm⁻¹ (10 943.69 MHz). The two differ by 1.2 × 10⁻⁵ cm⁻¹, a relative 3.3 × 10⁻⁵. That relative difference is of order α² (α² = 5.3 × 10⁻⁵), so it is the next order in α, which this tier does not expand. The code computes the exact closed form; the expansion is the check.

## The residual budget

The table reads each term in the splitting 2P3/2 − 2P1/2 against NIST's 0.3658881 cm⁻¹. Its standard uncertainty is 5 × 10⁻⁷ cm⁻¹, or 14.99 kHz, from the two level uncertainties the ASD prints (3 × 10⁻⁷ and 4 × 10⁻⁷ cm⁻¹) added in quadrature; their correlation is not printed, so this is an estimate. The residual is the theory less NIST. Three agree within the standard uncertainty; five disagree.

| Theory | Splitting | Residual against NIST | In standard uncertainties |
|---|---|---|---|
| Schrödinger (Tier 14b, A14b.3) | 0 cm⁻¹ | −10 969.05 MHz | −7.3 × 10⁵ σ |
| Dirac, with μ (A16b.1) | 0.3650421 cm⁻¹ = 10 943.69 MHz | −25.361 MHz (−8.46 × 10⁻⁴ cm⁻¹) | −1692 σ |
| Dirac plus a_e (A16b.3) | 0.3658878 cm⁻¹ = 10 969.04 MHz | −7.9 kHz (−2.6 × 10⁻⁷ cm⁻¹) | −0.53 σ |

The Dirac residual of −25.361 MHz comes from the electron's magnetic anomaly, a_e = 1.15965 × 10⁻³ (Fan, Myers, Sukra and Gabrielse 2023, Tier 0's record `G_FACTOR_ANOMALY`, read by Tiers 16b and 17b alike). The Dirac equation gives g_s = 2 exactly, and a_e is the measured departure from that value; the equation itself is sound at this order. The anomaly accounts for 25.353 MHz of the 25.361 MHz. What is left, −7.9 kHz, is of the size the outside terms are expected to have: the recoil and radiative terms that A16b.1 and A16b.3 bound, of scale α(Zα)⁶ mc²/n³ = 5.7 × 10⁻⁷ cm⁻¹ (17 kHz) at n = 2, and the recoil scale (m/M)² α⁴ mc² = 3.5 × 10⁻⁶ cm⁻¹ (104 kHz). The check in `check_recoil_scale` refuses any residual beyond their sum.

The run [HYDROGEN_RESIDUAL_BUDGET](preset:HYDROGEN_RESIDUAL_BUDGET) reads this table one line at a time, with each line's figure from the engine. The reader sees the −25.361 MHz of Dirac's residual, then the anomaly's +25.353 MHz take it to −7.9 kHz, which is −0.53 standard uncertainties and inside the recoil and QED scales of 104 kHz and 17 kHz.

## The anomaly's factor on the spin–orbit term

The Pauli reduction of the Dirac equation to order (v/c)² has, for the electron in a central potential V(r), the spin–orbit term

    H_so = (g_s − 1) (1 / (2m²c²)) (1/r)(dV/dr) L·S,

with g_s the electron's g-factor. The factor g_s/2 comes from the electron's magnetic moment in the field of its own motion, and −1/2 from Thomas precession, so the two add to (g_s − 1)/2. With Dirac's g_s = 2 the factor is 1. With g_s = 2(1 + a_e) it is 1 + 2a_e.

For the Coulomb potential, V = −αħc/r, so (1/r)(dV/dr) = αħc/r³. For l = 1, the expectation value of 1/r³ is 1/(n³ l(l + 1/2)(l + 1) a³) = 1/(24 a³) at n = 2, with the Bohr radius a = ħ/(μcα). The orbit's L·S differs between j = 3/2 and j = 1/2 by (3/2)ħ². The spin–orbit splitting is then

    (g_s − 1) α⁴ μ³ c² / (32 m²),

which is μc²α⁴/32 for g_s = 2 with μ ≈ m. The anomaly's factor 2a_e on the term adds

    a_e α⁴ μ³ c² / (16 m²) = 25.353 MHz.

At l = 1 the other two terms of the Pauli reduction do not split the doublet: the relativistic kinetic correction depends on n and l alone, and the Darwin term acts only on states with l = 0. The whole order-α⁴ splitting of 2P is the spin–orbit term's, so the anomaly's 2a_e is the entire anomaly correction at this order.

The same factor, scaled by 8/n³, gives the n = 3 doublet its anomaly of 7.512 MHz. The run [HYDROGEN_FINE_STRUCTURE](preset:HYDROGEN_FINE_STRUCTURE) shows Dirac plus a_e at n = 3 at 3250.090 MHz, 9.9 kHz above the ASD's 3P levels. The reader sees that row marked undecided, since the lines query prints no uncertainty for those levels.

## The Lamb shift

In Dirac's levels, 2S1/2 and 2P1/2 are one level: both have n = 2 and j = 1/2, and E_nj does not depend on l (A16b.2). The Dirac part of 2S1/2 − 2P1/2 is therefore exactly zero.

The measured shift is 1057.845 MHz (Lundeen and Pipkin 1981, as CODATA quotes it, 1057.845(9) MHz). Lamb and Retherford (1947) found it by microwave methods in 1947, the first measurement that the 2S and 2P levels differ. The ASD's levels give 2S1/2 − 2P1/2 = 0.0352860 cm⁻¹ = 1057.847 MHz, within 0.24 of the measurement's uncertainty.

The residual is the whole shift, 1057.845 MHz: Dirac's levels cannot give it. The radiative corrections (the electron's self-energy and the vacuum polarisation) shift the s states more than the p states, and they are not in the Dirac equation. They are Tier 17b's work, and `lamb_residual_mhz` holds the residual until then.

The run [LAMB_SHIFT_RESIDUAL](preset:LAMB_SHIFT_RESIDUAL) shows Dirac's zero beside the measured 1057.845 MHz and the ASD's 1057.847 MHz. The reader sees both rows marked "disagrees", at 117 538 and 117 620 standard uncertainties, and the ASD's value 0.24 standard uncertainties from the measurement.

## Literature

Sommerfeld, A., 1916, Zur Quantentheorie der Spektrallinien, Annalen der Physik 356, 1–94, doi:10.1002/andp.19163561702 (checked against Crossref).

Dirac, P. A. M., 1928, The quantum theory of the electron, Proceedings of the Royal Society A 117, 610, doi:10.1098/rspa.1928.0023 (checked against Crossref).

Lamb, W. E. and Retherford, R. C., 1947, Fine structure of the hydrogen atom by a microwave method, Physical Review 72, 241–243, doi:10.1103/PhysRev.72.241 (checked against Crossref).

Lundeen, S. R. and Pipkin, F. M., 1981, Measurement of the Lamb shift in hydrogen, n = 2, Physical Review Letters 46, 232–235, doi:10.1103/PhysRevLett.46.232 (checked against Crossref; the value is as CODATA quotes it, the text not read).

Kramida, A., 2010, A critical compilation of experimental data on spectral lines and energy levels of hydrogen, deuterium, and tritium, Atomic Data and Nuclear Data Tables 96, 586–644, doi:10.1016/j.adt.2010.05.001 (checked against Crossref); NIST Atomic Spectra Database, version 5.12, H I.

Eides, M. I., Grotch, H. and Shelyuto, V. A., 2001, Physics Reports 342, 63 (the recoil and radiative scales; the DOI was not checked).

Tiesinga, E. et al., 2021, CODATA recommended values of the fundamental physical constants: 2018, Reviews of Modern Physics 93, 025010 (the DOI was not checked).

## What is not in the tier

The recoil coefficient beyond the reduced mass, the radiative corrections (the Lamb shift and the α(Zα)⁶ terms), the hyperfine structure, and the derivation of a_e are not in Tier 16b. The assumptions that bound them are A16b.1 (reduced mass, recoil bounded), A16b.2 (levels depend on n and j alone) and A16b.3 (the anomaly at leading order, as measured). Their registry is `engine/tier16b_fine_structure/assumptions.py`; Tier 16a's four assumptions are registered beside them in `docs/ASSUMPTIONS.md`.
