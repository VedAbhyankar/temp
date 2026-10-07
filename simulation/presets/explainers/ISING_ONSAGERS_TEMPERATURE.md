### The question

A finite lattice has no sharp phase transition: its heat capacity peaks, but smoothly, and the peak moves with the lattice's size. How, then, can a run on lattices of a few hundred spins locate the infinite lattice's critical point, and test Onsager's kT_c/J = 2/ln(1 + √2) = 2.269185?

### The calculator's answer

Binder (1981) found a number that does not care about size at t_c. His cumulant,

    U = 1 − ⟨m⁴⟩ / (3 ⟨m²⟩²),

is 2/3 for an ordered lattice, whose m is ±m₀ (⟨m⁴⟩ = ⟨m²⟩²), and tends to 0 for a disordered one, whose m is Gaussian (⟨m⁴⟩ = 3⟨m²⟩²). At t_c the lattice looks alike at every scale, so the distribution of m, rescaled by its spread, is the same on a lattice of any size: U takes one value, U* = 0.61069 for the square torus (Kamieniarz and Blöte's transfer matrix, 1993; Malakis and colleagues' clusters, 0.61067 ± 0.00024). Below t_c, U rises toward 2/3 with size; above, falls toward 0; the curves for different sizes cross at t_c. Kaufman's torus gives each lattice's exact energy and heat capacity at t_c: −1.491589, −1.453065 and −1.433659 J a spin, and 1.145559, 1.498704 and 1.846766 k, the heat capacity growing as ln L.

### In the scene

Lattices of 8, 16 and 32 a side at kT/J = 2.269185, each swept by Wolff's clusters (A12.64) for 1500 steps of ten sweeps; the run stopped at 15 ns, half its first length, so that a sandbox finishes it; averages over the 14 800 sweeps after the first 200, their standard errors from the correlation time (A12.62).

### Look

At t = 5 ns, 4800 samples each: U = 0.6105 ± 0.0019, 0.6087 ± 0.0021, 0.6108 ± 0.0013.

At t = 15 ns, 14 800 samples each: U = 0.6129 ± 0.0010 on the 8 × 8, 0.6096 ± 0.0013 on the 16 × 16, 0.6110 ± 0.0007 on the 32 × 32; beside U* = 0.61067 ± 0.00024, they lie 2.3, 0.8 and 0.4 standard errors away. The energies agree with Kaufman at 0.78, 1.66 and 0.97 standard errors, the heat capacities at 0.15, 1.83 and 0.05. The heat capacity grows with size, 1.143, 1.550 and 1.848 k a spin; U does not.

### What it shows

At the critical point a lattice has no length of its own: its clusters come in every size up to the lattice itself, so a small lattice is a scaled copy of a large one, and any ratio that measures the shape of the distribution, Binder's U among them, is the same at every size. The crossing of U is how Monte Carlo places critical points where no exact solution exists, as Ferrenberg, Xu and Landau did for the cube ([spins in three axes](preset:ISING_IN_SPACE)).

### Try

[Single flips slow down at t_c](preset:ISING_CRITICAL_SLOWING_DOWN); [spins below, at and above t_c](preset:ISING_ORDER_AND_DISORDER).

### Build it yourself

```python
scene.set_step_size(decimal("1e-11", SECOND))
for side, seed in ((8, 6), (16, 7), (32, 8)):
    scene.add_spin_lattice(f"{side} x {side} at t_c", side, decimal("2.269185", DIMENSIONLESS),
                           algorithm="wolff", seed=seed, sweep_time=decimal("1e-12", SECOND))
scene.stop_at_time(decimal("1.5e-8", SECOND))
```

### Sources

K. Binder, *Zeitschrift für Physik B* 43, 119 (1981). G. Kamieniarz and H. W. J. Blöte, *Journal of Physics A* 26, 201 (1993). A. Malakis, N. G. Fytas and G. Gülpinar, *Physical Review E* 89, 042103 (2014). L. Onsager, *Physical Review* 65, 117 (1944). B. Kaufman, *Physical Review* 76, 1232 (1949).
