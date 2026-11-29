# The W mass at tree level

### The question

Given G_F, the fine-structure constant at the Z mass, and m_Z, what is the W boson's mass at tree level? The W and Z exchanges, compared at tree level with G_F as the four-fermion limit of the W's coupling, fix the W mass by m_W²(1 − m_W²/m_Z²) = πα/(√2 G_F). The world average without CDF is 80.3625 ± 0.0077 GeV (PDG 2026, eq. 10.33). CDF's measurement of 2022 is 80.4335 ± 0.0094 GeV (Science 376, 170 (2022)).

### The calculator's answer

The relation has two roots, and the one above m_Z/2 is m_W² = (m_Z²/2)(1 + √(1 − 4A/m_Z²)), with A = πα/(√2 G_F). With α(m_Z) = 1/127.930 (PDG 2024, MS-bar) and m_Z = 91.1876 GeV the tree value is m_W = 79.8286 GeV. The input α(m_Z)⁻¹ = 127.930 ± 0.008 spreads it by ±0.0011 GeV. The uncertainty of m_Z is not carried here.

With the on-shell fine-structure constant at zero, α(0) = 1/137.035999177 (CODATA 2022), the same relation gives 80.9389 GeV, the textbook tree value. The constant A₀ = (πα(0)/(√2 G_F))^½ is 37.28038 GeV.

Against the world average, the tree value with α(m_Z) is 0.5339 GeV low, which is 69.3σ before its model error, a residual: the loops (Δr below) are the model error, and no theory value of them is recorded here, so no verdict is given. Against CDF it is 0.6049 GeV low, which is 64.4σ. The tree value with α(0) is 0.5764 GeV high, which is 74.9σ against the world average.

### In the scene

The scene holds one body, the W boson at rest at tree level, with no acceleration, so that the sandbox has something to show. The mass is a closed form, and the body's motion plays no part in it, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("W boson at rest, tree level", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

The two tree values bracket the measurement. The tree with α(0) lies above the world average and the tree with α(m_Z) lies below it, by about the same amount. The difference between them is the running of α from zero to m_Z, since α(m_Z) is the larger; the tree calculator's choice of α(m_Z) absorbs that running.

The loop correction Δr is the remaining factor the measured mass implies: m_W²(1 − m_W²/m_Z²) = A₀²/(1 − Δr). With the world average, Δr = 0.03639, which is 3.6%. With CDF's value, Δr = 0.03214, which is 3.2%. The two measurements differ by 0.00425 in Δr, and CDF lies 5.8σ above the world average in quadrature. PDG 2026 (eq. 10.18 and its text) splits the world average's Δr into the running of α, about +6%, and the top quark's contribution, about −3%, with a small remainder. The tree calculator takes α at m_Z, so the running is inside its input, and the residual of −0.534 GeV is mostly the top quark's Δρ.

### Try

Change α from α(m_Z) to α(0) in the code's calculator: the tree mass rises by 1.11 GeV, from 79.83 to 80.94 GeV, and the residual against the world average becomes +0.58 GeV. The choice of α is the largest single change the tree calculator allows.

### Build it yourself

`tree_w_mass(z, G_F, α)` in `physics/fields/standard_model/wmass.py` gives the tree root; `loop_residual(m_W, z, G_F, α(0))` gives Δr for a measured W mass. The records and their sources are in `simulation/datasets/electroweak.py`.

### Sources

- Particle Data Group, Review of Particle Physics (rev. May 2026), Electroweak model: eq. (10.33) (m_W, world average without CDF), eq. (10.18) and its text (the split of Δr), eq. (10.42b) (A₀ and Δr).
- Particle Data Group, Review of Particle Physics (2024), section 10.2: α̂(5)(M_Z)⁻¹ = 127.930 ± 0.008.
- CDF Collaboration, *High-precision measurement of the W boson mass with the CDF II detector*, Science 376, 170 (2022), doi:10.1126/science.abk1781: m_W = 80.4335 ± 0.0094 GeV.
- The tier's account, with the derivation and the open points, is in `docs/notes/tier_notes/tier17d.md`.
