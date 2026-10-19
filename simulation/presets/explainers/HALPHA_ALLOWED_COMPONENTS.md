### The question

The Balmer-alpha line, 3 → 2, is one line in the Schrödinger atom: 656.288315 nm in air. NIST's table resolves it into components. Which components does the dipole rule allow, how far is the single Schrödinger line from each one in NIST's standard uncertainty, and what carries the difference?

### The calculator's answer

The Schrödinger line is 1/λ = R_M (1/4 − 1/9) in vacuum, 656.469606 nm, and 656.288315 nm in standard air by Edlén's index. Of the six pairs of levels between n = 3 and n = 2, the dipole rule Δl = ±1 allows three: 3s – 2p, 3p – 2s and 3d – 2p (A14b.6). With the two spin states of each, they give the seven allowed components of NIST's table: four with an observed wavelength (2p 1/2 – 3d 3/2, 2s 1/2 – 3p 3/2, 2s 1/2 – 3p 1/2, 2p 3/2 – 3d 5/2) and three printed only as the ASD's Ritz values, computed from its fitted levels (2p 1/2 – 3s 1/2, 2p 3/2 – 3d 3/2, 2p 3/2 – 3s 1/2). The eighth row, the 2s – 3s magnetic-dipole line at 656.276701 nm, is forbidden (Δl = 0) and is not compared.

Taken bare, each component disagrees with the Schrödinger line by 449 to 5 277 standard uncertainties. The difference is the fine structure of the n = 2 and n = 3 levels. Carried as the model error, the first omitted term, the difference between each component's Dirac position and the Schrödinger line (A14b.7), it is 0.002 to 0.017 nm, and every component agrees, between 0.86σ and 1.04σ.

### In the scene

The same calculator body at rest, one second. The evidence rows are the seven allowed components, each set beside the Schrödinger line on its own, with the first omitted term of that component carried in quadrature with its NIST σ.

### Look

At t = 1.000 s, the component 2p 1/2 – 3d 3/2, at 656.270970 nm, lies 0.017328 nm from the Schrödinger line. Its model error is the same size, so the separation is 1.00σ.

At t = 1.000 s, the component 2s 1/2 – 3p 3/2, at 656.272483 nm, has the largest model error of the two n = 2 s families, 0.017328 nm, and a separation of 0.91σ.

At t = 1.000 s, the component 2p 3/2 – 3d 3/2, at 656.286734 nm (a Ritz value), has a model error of 0.001602 nm, the smallest, and a separation of 0.99σ.

### What it shows

The fine structure is the model error. Taking the Dirac positions of the components, each lies within the first omitted term of the Schrödinger line, and the seven agree with the measurements with the σ NIST gives. The comparison does not test the Dirac formula further than that: its residuals are the next terms, of the order of the Lamb shift. For the components from the 2s level, the Dirac position lies 1.5 × 10⁻³ nm from NIST's, and for those from the 3s level 4.6 × 10⁻⁴ nm; for the 3d components the residual is 2 × 10⁻⁵ nm, at the level of the NIST uncertainty. Those residuals are left to Tier 16 and its QED, and the record holds no Lamb shift of the n = 3 levels.

### Try

[The Lyman-alpha line against the Schrödinger line](preset:LYMAN_ALPHA_SCHRODINGER); [the run's levels for every l below n](preset:HYDROGEN_LEVELS_BY_L).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1", SECOND))
scene.stop_at_time(decimal("1", SECOND))
```
