### The question

Plunge a hot magnet, its spins random, into a bath far below t_c. Every spin wants to align with its neighbours, but up and down are equally good, and distant parts of the lattice choose independently. What does the lattice look like as it orders, and how fast does it get there?

### The calculator's answer

At kT/J = 1 the equilibrium energy is Kaufman's −1.99716 J a spin, nearly the ground state's −2. Right after the quench, regions of each sign form, separated by walls. Each bond across a wall costs 2J over an aligned one, so in domains about L sites across, with about 2/L wall bonds a site, the energy lies above equilibrium by

    Δe ≈ 2J × 2/L = 4J / L.

A wall moves to shorten itself, at a speed set by its curvature, 1/L, so dL/dt ∝ 1/L and L ∝ √t: Allen and Cahn's law (1979). The excess energy then falls as t^(−1/2).

### In the scene

A 64 × 64 lattice of random spins, as if infinitely hot, at kT/J = 1 from the first sweep, ten Metropolis sweeps a step. With no sweeps left out of the averages (settle = 0), the averages mix the ordering with the ordered state: they read the history, and their verdicts beside Kaufman's equilibrium mean nothing here. The energy now is what to watch.

### Look

At t = 10 s ps, 10 sweeps: e = −1.633, Δe = 0.364, domains about 4J/Δe = 11 sites across; m = −0.08.

At t = 50 s ps, 50 sweeps: e = −1.815, Δe = 0.182, L ≈ 22. Five times the time, the excess down by 2.0, near √5 = 2.24.

At t = 0.2 ns, 200 sweeps: e = −1.912, Δe = 0.085, L ≈ 47, three quarters of the lattice's side. Four times the time from 50 sweeps, the excess down by 2.14, near √4 = 2.

At t = 1 ns, 1000 sweeps: e = −1.9961 and m = −0.9990: one domain fills the torus, and the energy sits within 0.001 J of equilibrium, its thermal flips alone.

### What it shows

Order after a quench is a growth process: the system settles locally at once and globally slowly, limited by the walls' motion, with domains whose size grows as the square root of time. The same law describes the coarsening of an alloy that separates as it cools. A large enough lattice could stay in this coarsening state for any time one cares to wait.

### Try

[A magnet remembers its field](preset:ISING_HYSTERESIS); [spins below, at and above t_c](preset:ISING_ORDER_AND_DISORDER).

### Build it yourself

```python
scene.set_step_size(decimal("1e-11", SECOND))
scene.add_spin_lattice("Quenched to t = 1", 64, decimal("1", DIMENSIONLESS), start="random",
                       seed=20, sweep_time=decimal("1e-12", SECOND), settle=0)
scene.stop_at_time(decimal("1e-9", SECOND))
```

### Sources

S. M. Allen and J. W. Cahn, *Acta Metallurgica* 27, 1085 (1979). A. J. Bray, *Advances in Physics* 43, 357 (1994). B. Kaufman, *Physical Review* 76, 1232 (1949).
