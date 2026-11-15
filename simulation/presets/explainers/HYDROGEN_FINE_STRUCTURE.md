# The n = 2 and n = 3 levels of hydrogen

### The question

Schrödinger's levels depend on n alone, so the n = 2 doublet of hydrogen, 2P3/2 and 2P1/2, is one level in Tier 14b. NIST's Atomic Spectra Database gives the pair 0.3658881 cm⁻¹ apart. Which of Schrödinger's, Dirac's, and Dirac's with the electron's anomaly, a_e, gives that splitting, and does the n = 3 doublet follow the same pattern?

### The calculator's answer

Every figure below is computed in binary64 from the closed forms of `physics/quantum/fine_structure`: an estimate. A splitting is a difference of two energies about 10⁵ times larger, which costs about five of binary64's sixteen digits, so its rounding stays below 10⁻¹⁰ of it, far below the last digit shown. The distances in σ are statistical (A0.40), NIST's uncertainty with the theory's recoil and radiative scales.

Schrödinger's splitting is 0 cm⁻¹ at every n (A14b.3).

Dirac's levels, with the electron's mass replaced by the reduced mass μ (A16b.1), give 2P3/2 − 2P1/2 = 0.3650421 cm⁻¹, which is 10 943.688 MHz. The leading term of the expansion in α, μc²α⁴/32, gives 0.3650300 cm⁻¹, which is 10 943.32 MHz; the exact closed form differs from it by 0.36 MHz, a relative 3.3 × 10⁻⁵.

The electron's anomaly adds 2a_e of the spin–orbit term, a_e = 1.15965 × 10⁻³, so it adds 25.353 MHz at n = 2. Dirac plus a_e gives 0.3658878 cm⁻¹, which is 10 969.041 MHz.

NIST's splitting is 0.3658881 cm⁻¹, which is 10 969.049 MHz, with a standard uncertainty of 5 × 10⁻⁷ cm⁻¹ (14.99 kHz).

At n = 3, Dirac gives 0.1081608 cm⁻¹ (3242.578 MHz), and Dirac plus a_e gives 0.1084113 cm⁻¹ (3250.090 MHz). The ASD's lines query gives the 3P levels, whose difference is 0.1084110 cm⁻¹ (3250.080 MHz). The query prints no uncertainty for these levels.

### In the scene

The scene holds one body at rest, named for the hydrogen levels, so the sandbox has something to show. The levels are closed forms, so the scene stops after one second. The code that builds it:

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, n = 2 and n = 3 levels", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))

The levels above the ground state, in cm⁻¹, are these, with the offset of NIST's level from Dirac's:

| Level | Schrödinger | Dirac | NIST | NIST less Dirac |
|---|---|---|---|---|
| 2P1/2 | 82258.1876 | 82259.1914 | 82258.9191 | −0.2723 |
| 2S1/2 | 82258.1876 | 82259.1914 | 82258.9544 | −0.2370 |
| 2P3/2 | 82258.1876 | 82259.5565 | 82259.2850 | −0.2715 |
| 3P1/2 | 97491.1852 | 97492.4832 | 97492.2112 | −0.2720 |
| 3P3/2 | 97491.1852 | 97492.5913 | 97492.3196 | −0.2717 |

Schrödinger's column is the same for every level of one n. Dirac's levels lie above Schrödinger's, by 1.0 cm⁻¹ for 2P1/2 at n = 2: the ground state's relativistic shift, −mc²α⁴/8 = −1.46 cm⁻¹, is larger than the n = 2 shift, so the n = 2 level rises relative to the ground state.

### What it shows

Schrödinger's zero is 10 969 MHz from NIST's splitting: the verdict is "disagrees", a separation of about 7 × 10⁵ standard uncertainties. Dirac's splitting alone is 25.361 MHz short, 1692 standard uncertainties. Dirac plus a_e is 7.9 kHz short, 0.53 standard uncertainties, and it agrees.

The anomaly's contribution falls as 8/n³ (the expectation of 1/r³ for an l = 1 orbit). At n = 3 it is 7.512 MHz, and Dirac plus a_e is 9.9 kHz above the ASD's 3P splitting. The n = 3 row is undecided, since the lines query prints no uncertainty for those levels. The 9.9 kHz is larger than the QED scale at n = 3, 5.0 kHz, and smaller than the recoil scale, 104 kHz.

The offsets in the table are nearly the same for every level, about −0.272 cm⁻¹ (8.1 GHz). That common offset is the radiative shift of the ground state, which Dirac's levels do not contain. The offsets in the splittings are a different matter: they come from the spin–orbit term and the anomaly alone, and they are what this preset grades.

### Try

Compare the n = 2 and n = 3 Dirac splittings: 0.3650421 cm⁻¹ and 0.1081608 cm⁻¹. The ratio is 0.2963, which is (2/3)³ = 8/27. The splitting falls as 1/n³ at this order: the term 3/(4n) of the α⁴ bracket is the same for both levels of one n and cancels, leaving mc²α⁴/(2n³) times the difference of 1/δ. Then open HYDROGEN_RESIDUAL_BUDGET to read the budget at n = 2 line by line.

### Build it yourself

The Dirac levels are `energy_above_rest(n, j, mc2)` and `splitting_3_2_minus_1_2(mc2, n)` in `physics/quantum/fine_structure/dirac.py`; the anomaly's part is `anomaly_splitting_cm(n=n)` in `fine_structure.py`, which scales as 8/n³. The levels in the table use the reduced mass, `reduced_mass_rest_cm()`. The NIST levels are in `constants.py`.

### Sources

- Sommerfeld, A., 1916, Annalen der Physik 356, 1, doi:10.1002/andp.19163561702; Dirac, P. A. M., 1928, Proceedings of the Royal Society A 117, 610, doi:10.1098/rspa.1928.0023.
- Kramida, A. et al., 2024, NIST Atomic Spectra Database, version 5.12, H I levels; Kramida, A., 2010, Atomic Data and Nuclear Data Tables 96, 586, doi:10.1016/j.adt.2010.05.001. The lines are in `simulation/datasets/files/nist_asd_h_lines_2026-10-12.tsv`.
- The electron's anomaly: X. Fan, T. G. Myers, B. A. D. Sukra and G. Gabrielse, Physical Review Letters 130, 071801 (2023), a_e = 1.159 652 180 59(13) × 10⁻³, Tier 0's record `G_FACTOR_ANOMALY`.
