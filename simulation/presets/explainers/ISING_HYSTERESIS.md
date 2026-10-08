### The question

A magnet magnetized one way and then pushed the other way by a field does not follow the field at once: it holds on until the field is strong, then turns over. J. A. Ewing named this hysteresis in the 1880s, from loops he traced in iron. Does the Ising lattice remember its field too, and why only below t_c?

### The calculator's answer

In a field h = μB/J the energy is E = −J Σ s_i s_j − μB Σ s_i. Above t_c the equilibrium magnetization is a single smooth function of h, odd in h, so a slow sweep up and down retraces it: no loop. Below t_c the free energy at h = 0 has two minima, m = ±0.9865 at kT/J = 1.5 (Yang's formula: sinh(4/3) = 1.7650, sinh⁻⁴ = 0.1030, m = 0.8970^(1/8) = 0.9865). A small opposing field makes the other minimum lower without removing the barrier between them: to turn over, the lattice must grow a droplet of the new sign larger than a critical size, whose wall costs 2J a bond. At kT/J = 1.5 that wait is far longer than the sweep, so the lattice turns over only when the field is strong enough to make the droplets small.

### In the scene

Two 32 × 32 lattices started all up in h = +0.6, one at kT/J = 1.5 and one at 3. The field is ramped from +0.6 to −0.6 between 0.1 and 0.8 ns and back to +0.6 between 0.9 and 1.6 ns, ten Metropolis sweeps a step. The plots are each lattice's energy and magnetization against time.

### Look

At t = 0.5 ns, h = −0.08. The cold lattice still holds m = 0.988, against the field; the hot one has followed it to m = −0.20.

At t = 1.0 ns, h = −0.43, on the way back. Both point down: the cold lattice turned over during the strong-field stretch, now m = −0.998; the hot one has m = −0.68.

At t = 1.5 ns, h = +0.43. The cold lattice still points down, m = −0.893, holding against a field that has been positive for 0.4 ns; the hot one already points up, m = +0.78.

At t = 1.7 ns, h = +0.6. Both point up again: m = 0.996 and 0.818. The cold lattice traced a loop; the hot one traced its curve twice.

### What it shows

Below t_c the lattice has two ordered states and a barrier between them, so its state depends on its history: a memory. This is the memory of a magnetic tape or a hard disk, written by a field and kept at room temperature because the barrier is many k T high. Above t_c there is one state for each field and nothing to remember.

### Try

[Spins below, at and above t_c](preset:ISING_ORDER_AND_DISORDER); [domains coarsen after a quench](preset:ISING_QUENCH).

### Build it yourself

```python
scene.set_step_size(decimal("1e-11", SECOND))
for name, t, seed in (("Below t_c, t = 1.5", "1.5", 11), ("Above t_c, t = 3", "3", 12)):
    scene.add_spin_lattice(name, 32, decimal(t, DIMENSIONLESS),
                           field=decimal("0.6", DIMENSIONLESS), start="up", seed=seed,
                           sweep_time=decimal("1e-12", SECOND))
    scene.ramp_spin_field(name, decimal("1e-10", SECOND), decimal("8e-10", SECOND),
                          decimal("0.6", DIMENSIONLESS), decimal("-0.6", DIMENSIONLESS))
    scene.ramp_spin_field(name, decimal("9e-10", SECOND), decimal("1.6e-9", SECOND),
                          decimal("-0.6", DIMENSIONLESS), decimal("0.6", DIMENSIONLESS))
scene.stop_at_time(decimal("1.7e-9", SECOND))
```

### Sources

C. N. Yang, *Physical Review* 85, 808 (1952). P. A. Rikvold et al., *Physical Review E* 49, 5080 (1994). M. Kardar, *Statistical Physics of Fields* (2007), ch. 1.
