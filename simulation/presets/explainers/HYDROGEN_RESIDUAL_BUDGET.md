# The residual budget of the n = 2 doublet

### The question

How much of NIST's 0.3658881 cm⁻¹ does each theory account for? Schrödinger's levels give none of it. Dirac's give 0.3650421 cm⁻¹, and the difference of 25.361 MHz is far beyond the measurement's uncertainty. What is left once the electron's anomaly is added, and is it small enough to be the outside terms?

### The calculator's answer

Every figure below is computed in binary64 from the closed forms of `physics/quantum/fine_structure`: an estimate. A splitting is a difference of two energies about 10⁵ times larger, which costs about five of binary64's sixteen digits, so its rounding stays below 10⁻¹⁰ of it, far below the last digit shown. The distances in σ are statistical (A0.40), NIST's uncertainty with the theory's recoil and radiative scales.

The budget reads one line at a time, in MHz and in standard uncertainties of NIST's splitting, 14.99 kHz each.

1. Schrödinger, Tier 14b (A14b.3): 0 cm⁻¹. Less NIST's 10 969.049 MHz, that is −10 969.049 MHz, or −7.3 × 10⁵ σ.
2. Dirac with the reduced mass (A16b.1): 10 943.688 MHz, which is 0.3650421 cm⁻¹. Less NIST's, −25.361 MHz, or −1692 σ.
3. The anomaly on the spin–orbit term, 1 + 2a_e (A16b.3): +25.353 MHz, or 8.4569 × 10⁻⁴ cm⁻¹. Dirac plus a_e is 10 969.041 MHz, and the residual is −7.9 kHz, or −0.53 σ.

The three outside terms set the scale of what is left. The recoil correction beyond the reduced mass is of order (m/M)² α⁴ mc², which is 3.4665 × 10⁻⁶ cm⁻¹, or 104 kHz. The radiative terms of order α(Zα)⁶ mc²/n³ are 5.677 × 10⁻⁷ cm⁻¹, or 17 kHz, at n = 2. Their sum, 0.12 MHz, is the bound the residual must lie within, and −7.9 kHz lies inside it.

### In the scene

The scene holds one body at rest, named for the budget, so the sandbox has something to show. The budget is closed forms, so the scene stops after one second. The code that builds it:

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, the n = 2 residual budget", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))

### What it shows

The first line is not a test of anything: Schrödinger's levels have no splitting, and they miss by the whole of it. The second line is the Dirac equation's splitting and shows that the spin–orbit term with g_s = 2 is the right order of magnitude, 0.3650421 cm⁻¹ against 0.3658881, a difference of 2.3 × 10⁻³ relative. The third line is the anomaly's share, 25.353 MHz of the 25.361 MHz, which closes the gap.

The anomaly enters as the factor g_s − 1 = 1 + 2a_e on the spin–orbit term (derived in docs/notes/tier_notes/tier16b.md). Its size is a_e α⁴ μ³c²/(16m²), which is 25.353 MHz. What is left, −7.9 kHz, is about half the radiative scale's 17 kHz. A residual of this size lies inside the outside terms, so the budget is closed at this order, and the Lamb shift, which is not in the splitting, is not part of the budget.

### Try

Set the anomaly to zero, and the Dirac plus a_e line becomes the Dirac line: the residual is −25.361 MHz, and the verdict is "disagrees" at 1692 σ. The anomaly is the difference between agreeing and disagreeing.

### Build it yourself

The Dirac splitting is `splitting_3_2_minus_1_2` in `physics/quantum/fine_structure/dirac.py`. The budget's lines are `splitting_residual_cm()`, `anomaly_splitting_cm()` and `residual_after_anomaly_cm()` in `fine_structure.py`, and `check_recoil_scale` refuses any residual beyond the outside terms (A16b.1, A16b.3).

### Sources

- NIST ASD 5.12 H I levels (Kramida et al., 2024); the levels' uncertainties of 3 × 10⁻⁷ and 4 × 10⁻⁷ cm⁻¹ are as the ASD prints them, combined in quadrature here as an estimate.
- Eides, M. I., Grotch, H. and Shelyuto, V. A., 2001, Physics Reports 342, 63, for the recoil and radiative scales (the DOI was not checked).
- Fan, X., Myers, T. G., Sukra, B. A. D. and Gabrielse, G., 2023, Physical Review Letters 130, 071801, for a_e (Tier 0's record `G_FACTOR_ANOMALY`).
