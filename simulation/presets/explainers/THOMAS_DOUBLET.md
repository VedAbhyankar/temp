# The 2P doublet with and without the Thomas half

### The question

Hydrogen's 2P doublet, 2P3/2 minus 2P1/2, is measured to 0.3658881 cm⁻¹ with a standard uncertainty of 5.0 × 10⁻⁷ cm⁻¹. Does the spin–orbit term give it with the Thomas half, and what does a plain sum of 13b's boosts and 14c's spins give?

### The calculator's answer

Every figure below is computed by `physics/quantum/thomas/spin_orbit.py` as a quantity with its range: the constants enter with three standard uncertainties either side (CODATA 2022), and the rounding of each operation widens the range. Each truncated doublet carries its first omitted term, computed, as its model error (A16c.3).

1. Without the Thomas half, f = 1 (A16c.2): 0.730060 cm⁻¹, which is 21,886.648 MHz. Against NIST's, the residual is 7.2834e+05 σ: the plain sum is twice the measured doublet.
2. With the Thomas half, f = 1/2: 0.365030 cm⁻¹, which is 10,943.324 MHz. Its residual is -1716.2 σ against the measurement's σ alone. Its first omitted term is the anomaly's 2 a_e of the leading term, 8.4569e-04 cm⁻¹; carried beside σ, the residual is -1.01 combined standard uncertainties: it agrees, as a truncation that knows its own size.
3. With the Thomas half and the anomaly (A16b.3): 0.365876 cm⁻¹, which is 10,968.677 MHz. Against the measurement's σ alone the residual is -24.8 σ; its first omitted term is Dirac's next order, 1.2150e-05 cm⁻¹ (the exact splitting less the leading term, below α² of the leading term, 1.94 × 10⁻⁵ cm⁻¹), and combined with σ the residual is -1.02 combined standard uncertainties: it agrees.

The plain sum's residual, 0.364 cm⁻¹, is 431 combined standard uncertainties even with the anomaly's part as its model error: it disagrees. Its error is a factor of 2 in the physics, which no omitted term of an expansion supplies.

### In the scene

The scene holds one body at rest, named for the doublet, so the sandbox has something to show. The doublet is a closed form, so the scene stops after one second. The code that builds it:

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, the 2P doublet with the Thomas half", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))

### What it shows

The plain sum is twice the measured doublet: the trigger's factor 2. Thomas precession takes away −1/2, which leaves (g_s − 1)/2 = 1/2 of the spin–orbit term, and the doublet falls to alpha⁴ μc²/32, Dirac's leading order. The anomaly then adds its 2 a_e, and the doublet agrees with NIST within its own model error, Dirac's next order, of order alpha⁶ μc²: the residual, −1.24 × 10⁻⁵ cm⁻¹, is that term's size with the opposite sign.

### Try

Set the Thomas half off and read the doublet double; set it on and read the residual in sigma. The residual with the anomaly is about one combined standard uncertainty; the measurement's sigma alone would put it 25 σ out.

### Build it yourself

Recompute the doublet with `spin_orbit.doublet(thomas=True)` and compare it with `spin_orbit.doublet(thomas=False)`; the second is twice the first by the definition of f (A16c.2).

### Sources

- Dirac's levels and Sommerfeld's, as Tier 16b cites them (`docs/notes/tier_notes/tier16b.md`).
- NIST ASD, H I, the record HYDROGEN_LEVELS (Kramida et al., 2024), as Tier 16b reads it.
- Thomas, L. H. (1926), Nature 117, 514: to read; listed in `docs/project/sources/TO_READ.md`.
