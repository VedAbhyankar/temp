**The question.** A lump of iron heated past a definite temperature stops being a magnet, as Pierre Curie measured in 1895. Each atom's spin prefers to point along its neighbours'; heat jostles them. Can that alone, a pull to align and a temperature, make a sharp change of state? Ising (1925) proposed the simplest model: spins of ±1 on a lattice, energy −J for each pair of aligned neighbours and +J for each opposed pair.

**The calculator's answer.** On the square lattice Onsager (1944) found the free energy exactly: the lattice orders below kT_c/J = 2/ln(1 + √2) = 2.269185. Kaufman (1949) solved the finite torus too: a 32 × 32 lattice at kT/J = 1.8, 2.269 and 3.2 has energies −1.859304, −1.434001 and −0.745148 J a spin, and heat capacities 0.439218, 1.845945 and 0.324784 k a spin. Below t_c the energy sits near the ground state's −2; above, near the disordered 0; at t_c the heat capacity peaks, since energy fluctuates most where the lattice is undecided: C = (⟨E²⟩ − ⟨E⟩²) / (k T²).

**In the scene.** Three 32 × 32 lattices closed on themselves, each swept ten times a step by Metropolis's single flips: a flip that lowers the energy is taken, one that raises it by ΔE is taken with chance e^(−ΔE/kT) (A12.63, A12.64). The cold one starts all up, the others random; the averages run over the stretch after 200 sweeps, with standard errors from the samples' correlation time (A12.62).

**Look.**

*t = 0.5 ns.* 500 sweeps. The cold lattice holds 0.960 of its spins aligned; its energy −1.865 ± 0.004 against Kaufman's −1.8593, agrees. The critical lattice is a froth of clusters, its energy −1.328 ± 0.027 against −1.434: 3.97 standard errors, in tension, still settling.

*t = 1.5 ns.* 1300 samples each. Cold: energy −1.8598 ± 0.0020 (0.24 standard errors), heat capacity 0.410 ± 0.019 (1.53), magnetization 0.957. Critical: energy −1.423 ± 0.032 (0.35), heat capacity 1.89 ± 0.28 (0.15), the magnetization wandering, 0.64 ± 0.07, susceptibility 12.8 ± 3.5. Hot: energy −0.7440 ± 0.0026 (0.42), heat capacity 0.315 ± 0.015 (0.66), magnetization 0.023 ± 0.011, zero.

**What it shows.** Order is a contest between energy, which favours aligned spins, and entropy, which favours the many disordered arrangements; the temperature sets the exchange rate, F = E − T S. At kT/J = 1.8 energy wins, at 3.2 entropy, and at 2.269 the two balance and the lattice looks alike at every scale. The critical lattice's errors are the largest of the three: single flips decorrelate slowest there ([critical slowing down](preset:ISING_CRITICAL_SLOWING_DOWN)).

**Try.** [Every state counted](preset:ISING_EVERY_STATE_COUNTED); [Yang's magnetization](preset:ISING_SPONTANEOUS_MAGNETIZATION); [a chain never orders](preset:ISING_CHAIN_NEVER_ORDERS).

**Build it yourself.**

```python
scene.set_step_size(decimal("1e-11", SECOND))
for name, t, start, seed in (
    ("Cold, t = 1.8", "1.8", "up", 1),
    ("Critical, t = 2.269", "2.269", "random", 2),
    ("Hot, t = 3.2", "3.2", "random", 3),
):
    scene.add_spin_lattice(name, 32, decimal(t, DIMENSIONLESS), start=start, seed=seed,
                           sweep_time=decimal("1e-12", SECOND))
scene.stop_at_time(decimal("1.5e-9", SECOND))
```

**Sources.** E. Ising, *Zeitschrift für Physik* 31, 253 (1925). L. Onsager, *Physical Review* 65, 117 (1944). B. Kaufman, *Physical Review* 76, 1232 (1949). N. Metropolis et al., *Journal of Chemical Physics* 21, 1087 (1953). M. Kardar, *Statistical Physics of Fields* (2007), ch. 1 and 7.
