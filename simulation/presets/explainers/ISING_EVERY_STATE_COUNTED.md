**The question.** Metropolis's rule visits states at random and keeps a running average. How do we know its averages are Boltzmann's, the weighted mean over every state with weight e^(−E/kT)? On a lattice small enough, every state can be counted and the exact average set beside the sampled one.

**The calculator's answer.** A 4 × 4 torus has 2¹⁶ = 65 536 states, a 2 × 2 × 2 cube 2⁸ = 256. Counting each, with Z = Σ e^(−E/kT) and ⟨A⟩ = Σ A e^(−E/kT) / Z, gives at kT/J = 2.5 on the square: energy −1.379116 J a spin, ⟨|m|⟩ = 0.764712, heat capacity 0.812515 k, susceptibility 0.448261; and at kT/J = 4 on the cube: −2.026579, 0.759327, 0.578892 and 0.186143 (A12.65). Kaufman's formula for the finite torus gives the square's energy and heat capacity again, −1.379116 and 0.812515, from a closed form: two exact methods agree to every printed digit.

**In the scene.** Both lattices swept by Metropolis's flips, ten sweeps a step, for 20 000 sweeps; the averages over the 19 800 after the first 200, their standard errors from the correlation time (A12.62).

**Look.**

*t = 20 ns.* The square: energy −1.3697 ± 0.0089 (1.06 standard errors from the count), ⟨|m|⟩ 0.7607 ± 0.0044 (0.93), heat capacity 0.815 ± 0.010 (0.24), susceptibility 0.4499 ± 0.0078 (0.22). The cube: −2.032 ± 0.014 (0.39), 0.7627 ± 0.0040 (0.83), 0.5766 ± 0.0044 (0.53), 0.1827 ± 0.0021 (1.66). Every one agrees.

**What it shows.** Metropolis's acceptance, min(1, e^(−ΔE/kT)), makes the flow from any state to another equal to the flow back when the states are weighted by Boltzmann's factor: detailed balance. A chain that keeps it, and can reach every state, spends in each state the share Boltzmann gives it. The count proves this on 65 536 states; on a 32 × 32 lattice, 2¹⁰²⁴ states, only the sampling remains, and the count's agreement here is what licenses it there. The magnetization's plain mean is near zero on both, since a finite lattice flips between up and down; its absolute value is what orders.

**Try.** [Spins below, at and above t_c](preset:ISING_ORDER_AND_DISORDER); [Binder's cumulant at t_c](preset:ISING_ONSAGERS_TEMPERATURE).

**Build it yourself.**

```python
scene.set_step_size(decimal("1e-11", SECOND))
scene.add_spin_lattice("Square, 4 x 4", 4, decimal("2.5", DIMENSIONLESS), seed=4,
                       sweep_time=decimal("1e-12", SECOND))
scene.add_spin_lattice("Cube, 2 x 2 x 2", 2, decimal("4", DIMENSIONLESS), axes=3, seed=5,
                       sweep_time=decimal("1e-12", SECOND))
scene.stop_at_time(decimal("2e-8", SECOND))
```

**Sources.** N. Metropolis et al., *Journal of Chemical Physics* 21, 1087 (1953). B. Kaufman, *Physical Review* 76, 1232 (1949). D. P. Landau and K. Binder, *A Guide to Monte Carlo Simulations in Statistical Physics* (2000), ch. 4. Stanford Statistical Mechanics (Susskind), Lec. 4 (Boltzmann's distribution).
