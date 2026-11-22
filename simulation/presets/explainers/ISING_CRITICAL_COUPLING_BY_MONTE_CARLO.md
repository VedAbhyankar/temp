### The question

Onsager solved the two-dimensional Ising model exactly in 1944: the spins order below kT_c/J = 2/ln(1 + √2). Can a Monte Carlo of lattices of 8 and 16 spins a side find that coupling, and how close does it come, with its own statistical error?

### The calculator's answer

Onsager's value is a closed form: kT_c/J = 2/ln(1 + √2) = 2.269185314213022, proven within [2.2691853142130203, 2.2691853142130234] (the range of the float evaluation). Binder's cumulant U₄ = 1 − ⟨m⁴⟩/(3⟨m²⟩²) is 2/3 for a magnetization of fixed size and 0 for a Gaussian one. For two sizes, U₄ is a curve of the temperature, and the curves cross at the critical point, where the lattice looks alike at every scale. The calculator gives the crossing as the closed form's value, with no Monte Carlo.

### In the scene

Two lattices, 8 x 8 and 16 x 16, are placed at kT/J = 2.269185, swept by Wolff's clusters, ten sweeps a step: the spins are on the screen. The figures come from the runs. For each size, a chain of Metropolis sweeps is run at eight temperatures from 2.20 to 2.34 in steps of 0.02: 2 000 sweeps are discarded, then 20 000 are sampled, one per sweep. Each chain's m, m² and m⁴ per site give U₄ at each temperature. The crossing of the two curves is found by linear interpolation at the sign change between grid neighbours, and its standard error by the jackknife over 20 blocks.

### Look

The crossing of the 8 and 16 curves is at kT/J = 2.27287 ± 0.01739. Onsager's value lies 0.00368 below it, which is 0.21 of its standard error: the verdict is "agrees", within 3σ.

The standard error is statistical: it comes from the scatter of the chains. It does not contain the error of the linear interpolation between grid points 0.02 apart, which the run does not bound, nor any error from the correlation between sweeps that is longer than a block. The agreement is therefore a statistical one, and it is not a proof of the exact value.

### What it shows

The critical coupling is where the Binder curves of two sizes cross, and a Monte Carlo finds it to 0.2 per cent here, with a statistical error of 0.8 per cent. Weiss's mean field, which puts kT_c/J at 2d = 4, is about a hundred standard errors away: the mean field is not in the picture. The Binder crossing needs no exact solution to be found, and the exact solution is the check on it.

### Try

Set the grid's spacing to 0.01 (in the module's GRID) and sample twice as many sweeps: the standard error falls by about √2, and the linear interpolation's error falls with the spacing. Then load [the drift of the crossing with the size](preset:ISING_FINITE_SIZE_DRIFT) to see the same crossing for other pairs of sizes.

### Build it yourself

```python
scene.set_step_size(decimal("1e-11", SECOND))
scene.add_spin_lattice("8 x 8 at t_c", 8, decimal("2.269185", DIMENSIONLESS),
                       algorithm="wolff", seed=8, sweep_time=decimal("1e-12", SECOND))
scene.add_spin_lattice("16 x 16 at t_c", 16, decimal("2.269185", DIMENSIONLESS),
                       algorithm="wolff", seed=16, sweep_time=decimal("1e-12", SECOND))
scene.stop_at_time(decimal("1.5e-8", SECOND))
```

### Sources

L. Onsager, Phys. Rev. 65, 117 (1944), the exact square-lattice critical temperature. K. Binder, Z. Phys. B 43, 119 (1981), the cumulant U₄ and its crossing. Neither paper was opened for this tier: the formulas are as the module cites them (`physics/fields/monte_carlo/criticality.py`), and the Onsager value is checked against the closed form in the tests.
