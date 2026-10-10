**The question.** Real magnets have three axes. No exact solution of the Ising model in space exists; Onsager's method ends at the plane. Where does the cube order, and how far off is Weiss's mean field, which puts t_c at the number of neighbours, kT_c/J = 6?

**The calculator's answer.** Monte Carlo answers where algebra cannot. Ferrenberg, Xu and Landau (2018) ran Wolff's clusters on cubes up to 1024³ spins and placed the critical coupling at K_c = J/kT_c = 0.221654626 ± 0.000000005: kT_c/J = 4.511523, 25 percent below Weiss's 6. Binder's cumulant at t_c takes the cube's own universal value, U* = 0.4655 (Hasenbusch, 2010), lower than the square's 0.6107: three axes, a different universality class. Below t_c the cube orders, U → 2/3; above, U → 0.

**In the scene.** Three cubes of 16³ = 4096 spins, each with six neighbours, at kT/J = 4, 4.5115 and 5, swept by Wolff's clusters, 500 sweeps, the run stopped at 0.5 ns, half its first length, so that a sandbox finishes it, at the price of errors √(800/300) = 1.6 times wider; averages over the 300 after the first 200 (A12.62, A12.64).

**Look.**

*t = 0.5 ns.* At kT/J = 4, below t_c: energy −1.9054 ± 0.0041 J a spin, ⟨|m|⟩ = 0.7496 ± 0.0013, Binder's U = 0.6655 ± 0.0001, ordered. At t_c: energy −1.035 ± 0.006, ⟨|m|⟩ = 0.258 ± 0.008, susceptibility 16.4 ± 1.0, the largest of the three, heat capacity 2.16 ± 0.15, U = 0.442 ± 0.022, 1.1 standard errors from the cube's U* = 0.4655. At kT/J = 5: energy −0.7620 ± 0.0025, ⟨|m|⟩ = 0.056 ± 0.003, U = −0.15 ± 0.12, disordered. The evidence row sets Weiss's K_c = 1/6 beside Ferrenberg, Xu and Landau's 0.221654626: they disagree.

**What it shows.** The cube orders, as every lattice of two or more axes does, but at a temperature no formula gives: our three axes are the hard case, too few for the mean field and too many for Onsager's method. Its critical exponents are those measured in real uniaxial magnets and at the liquid–vapour critical point of carbon dioxide, which is why van der Waals's mean field missed Andrews's curve near its top.

**Try.** [Spins in four axes](preset:ISING_FOUR_AXES); [Binder's cumulant at Onsager's t_c](preset:ISING_ONSAGERS_TEMPERATURE).

**Build it yourself.**

```python
scene.set_step_size(decimal("1e-11", SECOND))
for name, t, seed in (
    ("16^3 at t = 4", "4", 14),
    ("16^3 at t_c = 4.5115", "4.511523", 15),
    ("16^3 at t = 5", "5", 16),
):
    scene.add_spin_lattice(name, 16, decimal(t, DIMENSIONLESS), axes=3, algorithm="wolff",
                           seed=seed, sweep_time=decimal("1e-12", SECOND))
scene.stop_at_time(decimal("5e-10", SECOND))
```

**Sources.** A. M. Ferrenberg, J. Xu and D. P. Landau, *Physical Review E* 97, 043301 (2018). M. Hasenbusch, *Physical Review B* 82, 174433 (2010). P. Weiss, *Journal de Physique* 6, 661 (1907). M. Kardar, *Statistical Physics of Fields* (2007), ch. 1 and 4.
