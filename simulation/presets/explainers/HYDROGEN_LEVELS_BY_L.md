### The question

The radial equation for hydrogen, solved for angular momentum l = 0, 1, 2 and 3 and for n = 2, 3 and 4: do the levels come out at the Coulomb values −1/(2 n²) for every l below n, as the Schrödinger atom's degeneracy in l requires, and to what error?

### The calculator's answer

Every level of the run lies on −1/(2 n²) to better than 2 × 10⁻¹⁰ hartree. The labelled error of each is the larger of the step's difference (h against h/2) and the wall's tail exp(−κ r_max), which is below e⁻²⁵ at the box of 25 n bohr (A14b.5). The levels with n = 2 are −0.125 hartree; with n = 3, −0.0555556; with n = 4, −0.03125.

### In the scene

The same calculator body at rest. The levels are the run's readings, quoted in the look below.

### Look

At t = 1.000 s, the run's levels are these, read at the calculator's stop. For n = 2: the level l = 0 gives −0.1249999998 hartree, error 1.8 × 10⁻¹⁰; the level l = 1 gives −0.125000000, error 2.9 × 10⁻¹³.

For n = 3: l = 0 gives −0.0555555555, error 4.4 × 10⁻¹¹; l = 1 and l = 2 each give −0.0555555556, error 2.3 × 10⁻¹³.

For n = 4: l = 0 gives −0.03125000000, error 1.7 × 10⁻¹¹; l = 1, 2 and 3 each give −0.03125000000, error 2.9 × 10⁻¹³.

The l = 0 levels carry a larger error, 2 × 10⁻¹⁰ against 3 × 10⁻¹³ for l ≥ 1; the cause is not isolated here and is left as the labelled error.

### What it shows

The degeneracy in l holds for the run to the labelled error: a level with n − l − 1 nodes sits at the same energy whatever l is, so the energy of 2p is the energy of 2s. The n = 2 l = 0 level is the one the tier had alone before this slice; now the solver takes any l, and the spectrum's selection rule (A14b.6) decides which pairs of these levels can make a line. The Schrödinger atom has no spin, so the degeneracy holds exactly; the fine-structure shifts come in Tier 16.

### Try

[The Lyman-alpha line against the Schrödinger line](preset:LYMAN_ALPHA_SCHRODINGER); [the H-alpha components](preset:HALPHA_ALLOWED_COMPONENTS).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1", SECOND))
scene.stop_at_time(decimal("1", SECOND))
```
