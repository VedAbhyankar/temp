### The question

The Balmer-alpha line, 3 → 2, is one line in the Schrödinger atom: 656.288315 nm in air. NIST's table resolves it into components. Which of them does the dipole rule allow, and how far is the single Schrödinger line from each?

### The calculator's answer

The Schrödinger line is 1/λ = R_M (1/4 − 1/9) in vacuum, 656.469606 nm, and 656.288315 nm in standard air by Edlén's index. Of the six pairs of levels between n = 3 and n = 2, the dipole rule Δl = ±1 allows three: 3s – 2p, 3p – 2s and 3d – 2p (A14b.6). Those three pairs, with the two spin states, give the seven allowed components of NIST's table; the eighth row, the 2s – 3s magnetic-dipole line at 656.276701 nm, is forbidden (Δl = 0).

NIST's observed components lie from 656.270970 nm to 656.290944 nm, a span of 0.0200 nm, each with a printed standard uncertainty of 3 to 7 × 10⁻⁶ nm. The Schrödinger line sits inside that span, but the separation from each component is hundreds to thousands of standard uncertainties.

### In the scene

The same calculator body at rest, one second. The evidence rows are the seven allowed components, each set beside the Schrödinger line on its own, so each verdict is a separate statistical comparison.

### Look

At t = 1.000 s, the component 2p 1/2 – 3d 3/2, at 656.270970 nm, is 4 336σ from the Schrödinger line.

At the component 2s 1/2 – 3p 3/2, at 656.272483 nm, the separation is 5 277σ, the largest of the seven.

At the component 2p 3/2 – 3d 5/2, at 656.285175 nm, the separation is 449σ, the nearest of the seven.

The M1 line at 656.276701 nm is not in the list: the rule refuses it, and it is not compared.

### What it shows

The Schrödinger atom gives one line where NIST has seven allowed ones, spread over 0.02 nm. The spread is the fine structure of the n = 2 and n = 3 levels, which Tier 16 supplies. Each component disagrees with the single line by hundreds of standard uncertainties: the line is not a disagreement with one component, it is missing the splitting that gives the components their places. The selection rule is what decides which of the splittings appear: the allowed components are the seven, and the M1 line is not one of them.

### Try

[The Lyman-alpha line against the Schrödinger line](preset:LYMAN_ALPHA_SCHRODINGER); [the run's levels for every l below n](preset:HYDROGEN_LEVELS_BY_L).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1", SECOND))
scene.stop_at_time(decimal("1", SECOND))
```
