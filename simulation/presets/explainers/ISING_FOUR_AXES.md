**The question.** Weiss's mean field replaces a spin's neighbours by their average and predicts order below kT_c/J = 2d, the number of neighbours: 4 on the square, 6 on the cube. It is wrong by 43 percent in a plane (Onsager's 2.269) and 25 percent in space (4.5115). What happens in a universe of four axes, where each spin has eight neighbours?

**The calculator's answer.** The more neighbours a spin has, the more of them its field averages over, and the smaller that field's fluctuation compared with its mean: the law of large numbers working on the neighbourhood. The mean field should improve with the number of axes. In four axes Weiss gives kT_c/J = 8. Monte Carlo on the four-axis lattice places it at K_c = J/kT_c = 0.1496947, kT_c/J = 6.680, 16.5 percent below Weiss: the error falls from 43 to 25 to 16.5 percent as the axes go from two to four. Four is the dimension where the mean field's exponents, β = 1/2 among them, become right, up to slowly varying logarithms. The lattice code is the same in every number of axes: each site has 2d neighbours on a torus (A12.63).

**In the scene.** Two lattices of 8⁴ = 4096 spins, each with eight neighbours, swept by Wolff's clusters: one at kT/J = 6.68, the four-axis t_c, and one at 8, Weiss's t_c. Averages over the 800 sweeps after the first 200.

**Look.**

*t = 1 ns.* At kT/J = 6.68: energy −0.836 ± 0.004 J a spin, ⟨|m|⟩ = 0.174 ± 0.004, susceptibility 6.0 ± 0.3, heat capacity 1.03 ± 0.08, Binder's cumulant 0.372 ± 0.019: a lattice at its critical point, clusters of every size. At kT/J = 8: energy −0.566 ± 0.001, ⟨|m|⟩ = 0.035 ± 0.001, susceptibility 0.35 ± 0.02, Binder's cumulant 0.05 ± 0.05: disordered, its magnetization the noise of a finite lattice, of order 1/√N. At Weiss's own t_c the four-axis lattice is far above its true one.

**What it shows.** Mean field is a theory of a spin with infinitely many neighbours, and each added axis brings the real lattice closer to it. This is why the mean field of van der Waals and Weiss gets the shape of a phase transition right and its numbers wrong in our three axes. A universe of four axes would have a simpler critical point: its exponents those of Landau's theory.

**Try.** [Spins in three axes](preset:ISING_IN_SPACE); [Yang's magnetization, and β = 1/8](preset:ISING_SPONTANEOUS_MAGNETIZATION).

**Build it yourself.**

```python
scene.set_step_size(decimal("1e-11", SECOND))
for name, t, seed in (("8^4 at t = 6.68", "6.68", 17), ("8^4 at t = 8, Weiss's t_c", "8", 18)):
    scene.add_spin_lattice(name, 8, decimal(t, DIMENSIONLESS), axes=4, algorithm="wolff",
                           seed=seed, sweep_time=decimal("1e-12", SECOND))
scene.stop_at_time(decimal("1e-9", SECOND))
```

**Sources.** P. Weiss, *Journal de Physique* 6, 661 (1907). P. H. Lundow and K. Markström, *Physical Review E* 80, 031104 (2009), the computed K_c of the four-axis lattice. L. Onsager, *Physical Review* 65, 117 (1944). A. M. Ferrenberg, J. Xu and D. P. Landau, *Physical Review E* 97, 043301 (2018). M. Kardar, *Statistical Physics of Fields* (2007), ch. 3 and 4.
