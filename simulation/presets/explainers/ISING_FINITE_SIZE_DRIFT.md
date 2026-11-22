### The question

A lattice has a finite size, and its critical point can only be found by a crossing of curves of finite lattices. How far does the crossing of neighbouring sizes move from Onsager's exact kT_c/J = 2.269185 as the lattices grow from 4 to 32 spins a side?

### The calculator's answer

Onsager's value is the closed form 2/ln(1 + √2) = 2.269185314213022, exact. The crossings of Binder's cumulant for two finite sizes are not exact: they are estimates whose difference from the infinite lattice is the finite-size drift, which the calculator does not compute. Its size is what the runs measure, with their statistical standard errors.

### In the scene

Lattices of 4, 8, 16 and 32 spins a side, placed at kT/J = 2.269185 and swept by Wolff's clusters, ten sweeps a step. For every size, a chain of Metropolis sweeps at eight temperatures from 2.20 to 2.34 in steps of 0.02: 2 000 sweeps discarded, 20 000 sampled. The three neighbouring pairs, 4 with 8, 8 with 16 and 16 with 32, each give a crossing by linear interpolation between grid points, with its jackknife standard error over 20 blocks.

### Look

Each pair's crossing, with its standard error and its distance from Onsager's value in standard errors:

- 4 and 8: 2.24076 ± 0.01439, 1.97 standard errors below Onsager's value.
- 8 and 16: 2.27287 ± 0.01739, 0.21 standard errors above.
- 16 and 32: 2.30065 ± 0.01226, 2.56 standard errors above.

All three verdicts are "agrees", within 3σ. The sequence does not approach Onsager's value monotonically: it crosses it between the 4 and 8 pair and the 8 and 16 pair, and rises above it at 16 and 32. This sample does not settle the direction of the drift, and the report claims none.

### What it shows

The crossing of two sizes moves with the size, and at these sizes its standard error is between 0.5 and 0.8 per cent of the value. The move from 4 and 8 to 16 and 32 is about 0.06 in kT/J, which is larger than the standard error of any one pair. Two sources of error are outside these standard errors: the linear interpolation between grid points 0.02 apart, which the run does not bound, and the correlation between sweeps, which the 20 blocks may not fully absorb at the largest size, where the chains are longest. Those are the open items of this preset, and the figures carry them as they stand.

### Try

Load [the critical coupling by Monte Carlo](preset:ISING_CRITICAL_COUPLING_BY_MONTE_CARLO), which uses the 8 and 16 pair alone, and compare its standard error with the 8 and 16 row here: they are the same run.

### Build it yourself

```python
scene.set_step_size(decimal("1e-11", SECOND))
for side in (4, 8, 16, 32):
    scene.add_spin_lattice(f"{side} x {side} at t_c", side, decimal("2.269185", DIMENSIONLESS),
                           algorithm="wolff", seed=side, sweep_time=decimal("1e-12", SECOND))
scene.stop_at_time(decimal("1.5e-8", SECOND))
```

### Sources

L. Onsager, Phys. Rev. 65, 117 (1944), the exact square-lattice critical temperature. K. Binder, Z. Phys. B 43, 119 (1981), the cumulant and its crossings; the finite-size use of the crossings is the module's (`physics/fields/monte_carlo/criticality.py`). Neither paper was opened for this tier.
