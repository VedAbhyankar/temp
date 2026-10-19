# The 2P doublet with and without the Thomas half

### The question

Hydrogen's 2P doublet, 2P3/2 minus 2P1/2, is measured to 0.3658881 cm⁻¹ with a standard uncertainty of 5.0 × 10⁻⁷ cm⁻¹. Does the spin–orbit term give it with the Thomas half, and what does a plain sum of 13b's boosts and 14c's spins give?

### The calculator's answer

Every figure below is computed by `engine/tier16c_thomas/spin_orbit.py` as a quantity with its range: the constants' standard uncertainties enter as radii, and the rounding of each operation widens the range. The model error α² times the leading term (A16c.3) is a labelled estimate with no proof behind it.

1. Without the Thomas half, f = 1 (A16c.2): 0.730060 cm⁻¹, which is 21,886.648 MHz. Against NIST's, the residual is 7.2834e+05 σ: the plain sum is twice the measured doublet.
2. With the Thomas half, f = 1/2: 0.365030 cm⁻¹, which is 10,943.324 MHz. Its residual is -1716.2 σ; the rest is the anomaly's 2 a_e of the leading term, added in item 3.
3. With the Thomas half and the anomaly (A16b.3): 0.365876 cm⁻¹, which is 10,968.677 MHz. Against the measurement's σ alone the residual is -24.8 σ; the model error is 1.9438e-05 cm⁻¹ (α² times the leading term), and combined with σ the residual is -0.638 combined standard uncertainties: it agrees.

The residual before the anomaly, -8.5811e-04 cm⁻¹, is beyond the model error, and check_leading_order refuses it (A16c.3).

### In the scene

The scene holds one body at rest, named for the doublet, so the sandbox has something to show. The doublet is a closed form, so the scene stops after one second. The code that builds it:

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, the 2P doublet with the Thomas half", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))

### What it shows

The plain sum is twice the measured doublet: the trigger's factor 2. Thomas precession takes away −1/2, which leaves (g_s − 1)/2 = 1/2 of the spin–orbit term, and the doublet falls to alpha⁴ μc²/32, Dirac's leading order. The anomaly then adds its 2 a_e, and the leading order agrees with NIST within its own model error, which is the order alpha⁶ μc² term that this tier does not carry.

### Try

Set the Thomas half off and read the doublet double; set it on and read the residual in sigma. The residual with the anomaly lies inside the model error; the measurement's sigma alone would not contain it.

### Build it yourself

Recompute the doublet with `spin_orbit.doublet(thomas=True)` and compare it with `spin_orbit.doublet(thomas=False)`; the second is twice the first by the definition of f (A16c.2).

### Sources

- Dirac's levels and Sommerfeld's, as Tier 16b cites them (`docs/tier_notes/tier16b.md`).
- NIST ASD, H I, the record HYDROGEN_LEVELS (Kramida et al., 2024), as Tier 16b reads it.
- Thomas, L. H. (1926), Nature 117, 514: to read; listed in `docs/sources/TO_READ.md`.
