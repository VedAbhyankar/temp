### The question

Below t_c the square lattice magnetizes itself with no field. How much? And as t rises to t_c, how does the magnetization vanish: steeply, as a power of the distance to t_c, and with what power? Real magnets answer the second question in the laboratory.

### The calculator's answer

Yang (1952) proved the spontaneous magnetization of the infinite square lattice:

    m = [1 − sinh⁻⁴(2J/kT)]^(1/8).

At kT/J = 2, sinh(1) = 1.175201, sinh⁻⁴ = 0.524265, and m = 0.475735^(1/8) = 0.911319. At kT/J = 2.2, sinh(0.909091) = 1.039587, sinh⁻⁴ = 0.856162, m = 0.143838^(1/8) = 0.784755. Near t_c the bracket falls in proportion to t_c − t, so m ∝ (t_c − t)^β with β = 1/8 exactly. Weiss's mean field, which replaces each neighbour by the average, gives β = 1/2 in any number of axes.

### In the scene

Two 64 × 64 lattices started all up, at kT/J = 2 and 2.2, swept by Metropolis's flips for 1000 sweeps; the averages run over the last 800 (A12.62). On a 64 × 64 lattice below t_c the magnetization does not turn over within the run, so its mean is the spontaneous one.

### Look

At t = 1 ns, at kT/J = 2: m = 0.9112 ± 0.0035 against Yang's 0.9113, 0.04 standard errors; energy −1.7464 ± 0.0035 against Kaufman's −1.745565, agrees. At kT/J = 2.2: m = 0.790 ± 0.013 against 0.7848, 0.41 standard errors; energy −1.551 ± 0.011 against −1.546479, agrees.

#### The exponent beside real magnets

β = 1/8 against K₂CoF₄'s 0.123 ± 0.008, 0.25 standard errors, agrees; Rb₂CoF₄'s 0.119 ± 0.008, 0.75, agrees; an iron film one atom thick on tungsten, 0.124 ± 0.001, 1.00, agrees. Mean field's 1/2 is 47, 48 and 376 standard errors from them: disagrees.

### What it shows

K₂CoF₄ is a stack of square layers of cobalt ions, coupled strongly within a layer and weakly between: a two-axis magnet. Its exponent is Onsager and Yang's 1/8, set by the lattice's two axes and the spins' up-or-down choice, with no trace of cobalt, fluorine or the coupling's size. That is universality: near a critical point only the number of axes and the symmetry of the order matter. Mean field fails because in two axes a spin's four neighbours fluctuate together and are poorly stood for by their average.

### Try

[Spins in three axes](preset:ISING_IN_SPACE); [spins in four axes](preset:ISING_FOUR_AXES), where mean field comes close.

### Build it yourself

```python
scene.set_step_size(decimal("1e-11", SECOND))
scene.add_spin_lattice("64 x 64 at t = 2", 64, decimal("2", DIMENSIONLESS), start="up", seed=9,
                       sweep_time=decimal("1e-12", SECOND))
scene.add_spin_lattice("64 x 64 at t = 2.2", 64, decimal("2.2", DIMENSIONLESS), start="up",
                       seed=10, sweep_time=decimal("1e-12", SECOND))
scene.stop_at_time(decimal("1e-9", SECOND))
```

### Sources

C. N. Yang, *Physical Review* 85, 808 (1952). L. Onsager, *Physical Review* 65, 117 (1944). P. Weiss, *Journal de Physique* 6, 661 (1907). The magnets' exponents as listed in `simulation/datasets/ising.py`, each with its source. M. Kardar, *Statistical Physics of Fields* (2007), ch. 1 and 7.
