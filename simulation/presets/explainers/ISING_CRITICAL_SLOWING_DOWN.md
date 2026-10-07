**The question.** At t_c the lattice is a froth of clusters of every size, up to the lattice itself. Metropolis's rule turns one spin at a time. How long does it take to turn a cluster of a thousand spins, and is there a faster way?

**The calculator's answer.** A single flip inside a large aligned cluster raises the energy by 8J and is rarely taken; a cluster changes only by its edge, spin by spin, and its sign wanders as a random walk of its boundary. The time for the lattice to forget its magnetization grows as L^z sweeps, z ≈ 2.17 for Metropolis on the square lattice, so a 32 × 32 lattice needs hundreds of sweeps. Wolff (1989) grows a cluster from a random seed: each aligned neighbour joins with chance p = 1 − e^(−2J/kT), at t_c 1 − e^(−0.8814) = 0.5858, and the whole cluster is turned at once. That choice of p makes the turn always accepted and keeps detailed balance (A12.64), and the clusters it grows are the lattice's own, so a few steps forget the magnetization. Both sample the same Boltzmann distribution; Kaufman's torus gives energy −1.433659 J and heat capacity 1.846766 k a spin at t_c.

**In the scene.** The same 32 × 32 lattice at kT/J = 2.269185, from the same seed, swept by Metropolis's flips and by Wolff's clusters, 4000 sweeps each (for Wolff, a sweep is a number of clusters fixed from 50 trial clusters to turn about as many spins as the lattice holds, A12.64); averages over the 3800 after the first 200, their standard errors from the correlation time (A12.62).

**Look.**

*t = 4 ns.* Metropolis: energy −1.4486 ± 0.0099 (1.51 standard errors from Kaufman), heat capacity 1.63 ± 0.14 (1.54), magnetization 0.691 ± 0.017: the plain mean equals the mean of |m|, so in 3800 sweeps the lattice never turned over. Wolff: energy −1.4356 ± 0.0016 (1.23), heat capacity 1.861 ± 0.048 (0.31), magnetization −0.007 ± 0.011 against ⟨|m|⟩ 0.659: it turned over many times, and its plain mean is the symmetric zero. The same number of samples gives Metropolis an energy error 6.2 times larger: it needs 38 times as many sweeps for the same precision.

**What it shows.** Near a critical point the system's slow motions are its large clusters, and a method that moves one spin at a time is slowed as the clusters grow: critical slowing down. The cure is a move matched to the physics. Wolff's clusters are the Fortuin–Kasteleyn clusters of the lattice, so the move is as large as the correlations it must undo. Both samplers agree with the exact answer; they differ only in how many sweeps the agreement costs.

**Try.** [Binder's cumulant at Onsager's t_c](preset:ISING_ONSAGERS_TEMPERATURE); [spins below, at and above t_c](preset:ISING_ORDER_AND_DISORDER).

**Build it yourself.**

```python
scene.set_step_size(decimal("1e-11", SECOND))
scene.add_spin_lattice("Metropolis at t_c", 32, decimal("2.269185", DIMENSIONLESS), seed=19,
                       sweep_time=decimal("1e-12", SECOND))
scene.add_spin_lattice("Wolff at t_c", 32, decimal("2.269185", DIMENSIONLESS),
                       algorithm="wolff", seed=19, sweep_time=decimal("1e-12", SECOND))
scene.stop_at_time(decimal("4e-9", SECOND))
```

**Sources.** U. Wolff, *Physical Review Letters* 62, 361 (1989). R. H. Swendsen and J.-S. Wang, *Physical Review Letters* 58, 86 (1987). M. P. Nightingale and H. W. J. Blöte, *Physical Review Letters* 76, 4548 (1996). B. Kaufman, *Physical Review* 76, 1232 (1949).
