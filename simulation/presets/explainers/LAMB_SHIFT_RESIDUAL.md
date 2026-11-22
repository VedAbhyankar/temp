# The Lamb shift, the residual Dirac's levels cannot give

### The question

In Dirac's theory, 2S1/2 and 2P1/2 are the same level: both have n = 2 and j = 1/2, and the energy depends on n and j alone (A16b.2). Measured, they differ. How far apart are they, and how far is that from zero in standard uncertainties?

### The calculator's answer

Every figure below is computed in binary64 from the closed forms of `physics/quantum/fine_structure`: an estimate. A splitting is a difference of two energies about 10⁵ times larger, which costs about five of binary64's sixteen digits, so its rounding stays below 10⁻¹⁰ of it, far below the last digit shown. The distances in σ are statistical (A0.40), NIST's uncertainty with the theory's recoil and radiative scales.

Dirac's shift 2S1/2 − 2P1/2 is exactly zero.

The measured shift, Lundeen and Pipkin's 1981 value as CODATA 2018 quotes it, is 1057.845 MHz with a standard uncertainty of 9 kHz. The ASD's levels give 0.0352860 cm⁻¹, which is 1057.847 MHz with a standard uncertainty of about 9 kHz from the 2P1/2 level's printed 3 × 10⁻⁷ cm⁻¹.

Against the measured shift, Dirac's zero is 117 538 standard uncertainties away: the verdict is "disagrees". The ASD's value lies 0.24 standard uncertainties from the measured one, so the two measurements agree with each other.

### In the scene

The scene holds one body at rest, named for the Lamb shift, so the sandbox has something to show. The shift is a closed form, so the scene stops after one second. The code that builds it:

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, the Lamb shift 2S1/2 - 2P1/2", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))

### What it shows

The residual is the whole shift: 1057.845 MHz, or 0.0352860 cm⁻¹. That is about a tenth of the 2P3/2 − 2P1/2 splitting, 10 943.7 MHz. Dirac's levels cannot give it, because they contain no term that separates an s state from a p state with the same n and j.

The radiative corrections do: the electron's self-energy and the vacuum polarisation shift the s states more than the p states, and they are not in the Dirac equation. Their sum is Tier 17b's work. Until then, the residual is the measured figure itself, and the preset shows its size in standard uncertainties.

The contrast with the fine structure is the lesson. The n = 2 splitting, 0.3659 cm⁻¹, is a spin–orbit effect, and Dirac's theory with the electron's anomaly gives it to 0.53 standard uncertainties. The Lamb shift is a different kind of effect, and no level formula in the tier gives it.

### Try

Open HYDROGEN_FINE_STRUCTURE and compare the two scales: the doublet's 10 969 MHz against the Lamb shift's 1057.845 MHz. The Lamb shift is about a tenth of the doublet, and Dirac's theory gets the doublet and not the shift.

### Build it yourself

The Dirac levels, which give the zero, are `energy_above_rest` in `physics/quantum/fine_structure/dirac.py`, and `lamb_residual_mhz(measured_mhz)` in `fine_structure.py` returns the residual. The ASD's levels are in `constants.py` with their printed uncertainties.

### Sources

- Lamb, W. E. and Retherford, R. C., 1947, Physical Review 72, 241, doi:10.1103/PhysRev.72.241, the first measurement of the shift by microwave methods.
- Lundeen, S. R. and Pipkin, F. M., 1981, Physical Review Letters 46, 232, doi:10.1103/PhysRevLett.46.232, the value as CODATA 2018 quotes it; the paper's text was not read.
- Kramida, A. et al., 2024, NIST Atomic Spectra Database, version 5.12, H I levels; Kramida, A., 2010, Atomic Data and Nuclear Data Tables 96, 586, doi:10.1016/j.adt.2010.05.001.
