### The question

Ising set his model in 1925 on a chain, solved it, found no magnet at any temperature above zero, and concluded wrongly that the model could never explain ferromagnetism. Why does a chain fail where a square lattice orders?

### The calculator's answer

Peierls's argument: in a chain, one wall between an up domain and a down domain costs 2J of energy, and can sit at any of N bonds, an entropy of k ln N. Its free energy is

    ΔF = 2J − kT ln N,

negative for any T > 0 once N is large. Here, N = 256 and kT/J = 0.8: ΔF = 2 − 0.8 × 5.545 = −2.44 J. Walls appear and break the chain into domains, and the magnetization averages to zero. Kramers and Wannier's transfer matrix gives the chain exactly: energy −tanh(J/kT) = −tanh(1.25) = −0.848284 J a spin; a share (1 − tanh(1.25))/2 = 0.0759 of the bonds are walls, about 19 on the ring, domains about 13 sites long; correlations fall as e^(−r/ξ), ξ = −1/ln tanh(1.25) = 6.08 sites; and the susceptibility N⟨m²⟩/t = e^(2J/kT)/t = 15.23. In a square lattice a wall around a domain of L sites across costs 2J × 4L, growing with L faster than its entropy for kT below t_c, which is why two axes order.

### In the scene

A ring of 256 spins, the most a lattice holds on a side (A12.63), cut from the 1000 the preset first asked; ξ = 6.08 sites is 42 times shorter than the ring, and the ring's departure from the endless chain goes as tanh(1.25)^256, below 10⁻¹⁸. Started all up, at kT/J = 0.8, swept by Metropolis's flips for 4000 sweeps; the averages over the 3800 after the first 200.

### Look

At t = 0.5 ns, 500 sweeps: the all-up start has broken into domains, the magnetization now −0.21; the energy −0.8533 ± 0.0049 against −0.848284, agrees.

At t = 4 ns, 3800 samples: energy −0.8496 ± 0.0018 (0.76 standard errors from the transfer matrix), magnetization −0.005 ± 0.023 against 0 (0.21), ⟨m²⟩ = 0.0494 ± 0.0053, so N⟨m²⟩/t = 15.8 ± 1.7 against 15.23 (0.33). The magnetization has no preferred sign.

### What it shows

Order needs walls to be dear. In a chain a wall is a point, its cost fixed and its entropy growing with the chain: disorder always wins, at any temperature above zero. In two axes a wall is a line whose cost grows with its length, and below t_c it is too dear. The number of axes decides whether a phase transition exists.

### Try

[Spins below, at and above t_c](preset:ISING_ORDER_AND_DISORDER); [spins in three axes](preset:ISING_IN_SPACE).

### Build it yourself

```python
scene.set_step_size(decimal("1e-11", SECOND))
scene.add_spin_lattice("A ring of 256 at t = 0.8", 256, decimal("0.8", DIMENSIONLESS), axes=1,
                       start="up", seed=13, sweep_time=decimal("1e-12", SECOND))
scene.stop_at_time(decimal("4e-9", SECOND))
```

### Sources

E. Ising, *Zeitschrift für Physik* 31, 253 (1925). H. A. Kramers and G. H. Wannier, *Physical Review* 60, 252 (1941). R. Peierls, *Proceedings of the Cambridge Philosophical Society* 32, 477 (1936). M. Kardar, *Statistical Physics of Fields* (2007), ch. 7.
