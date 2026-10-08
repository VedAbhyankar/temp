**The question.** In 1964 Michel Hénon and Carl Heiles, at Princeton, asked whether a star moving in a galaxy with an axis of symmetry keeps a third conserved quantity besides its energy and its angular momentum about the axis. They cut the problem down to a body in a plane, in the potential

U(x, y) = ½ (x² + y²) + x² y − y³/3,

and marked its state each time it crossed the line x = 0 moving to the right. A third conserved quantity would hold each run's marks on a curve. What do the marks do as the energy rises?

**The calculator's answer.** The section is a plane: at x = 0 with ẋ > 0, the energy E = ½ (ẋ² + ẏ²) + U fixes ẋ once y and p_y = ẏ are given, so each crossing is a point (y, p_y). Near the bottom U is two equal springs, and every orbit keeps two quantities, the energy of each spring; its marks lie on closed curves. The cubic terms couple the springs. Below about E = 1/8 most of the section stays covered by curves (the theorem of Kolmogorov, Arnold and Moser keeps most of them under a small coupling); at 1/6, the energy of the potential's three saddles, where a body can escape, most starts scatter their marks over a region. The energies 1/12, 1/8 and 1/6 are the classic ones of Hénon and Heiles's three figures, as textbooks print them; the paper's own values are untraced (D10.26). There is no closed form for a chaotic run, so the calculator's answer here is the energy, kept by the law, and the sections' shapes.

**In the scene.** Three catalogue "henon heiles" systems, a 1 kg body with ω = 1/s and L = 1 m, so U above in joules. Each starts on the line x = 0, moving along x alone at the speed that gives its energy: **E = 1/12** from y = 0.1 m at 0.39665266081716 m/s, **E = 1/8** from y = −0.2 m at 0.452401002061961 m/s, **E = 1/6** from y = −0.2 m at 0.53665631459995 m/s. Each has a twin 10⁻⁹ m higher and a section at x = 0 crossed upward. RK4 steps each in substeps of 0.025 s, a period of the small swing being 2π s, and the scene stops at 500 s.

**Look.**

*t = 0.* H = 0.0833333 J, 0.125 J and 0.166667 J; each twin 10⁻⁹ m away.

*t = 100 s.* The twin at 1/12 is 6.1 × 10⁻⁹ m away; at 1/8, 3.4 × 10⁻⁶ m; at 1/6, 1.0 × 10⁻³ m. At 1/6 the separation has grown by e^13.8 in 100 s, a Lyapunov exponent near 0.14 s⁻¹ from the run; at 1/8 by e^8.1.

*t = 200 s.* At 1/8 the twins are 0.034 m apart and at 1/6, 0.77 m: each pair now moves independently, across the whole region its energy allows.

*t = 500 s.* The twin at 1/12 is still 1.5 × 10⁻⁸ m away, its separation grown linearly with the time, as on a torus. The sections hold 80 marks at 1/12, 73 at 1/8 and 74 at 1/6, each crossing in a window of 3 × 10⁻¹⁰ m or less (A10.14). The 1/12 run, whose twin separates linearly, lies on a torus, and its marks on the torus's closed curve; the 1/8 and 1/6 marks scatter over an area. H has drifted 1.3 × 10⁻⁸ J, 2.5 × 10⁻⁸ J and 3.8 × 10⁻⁸ J under RK4.

**What it shows.** Two quantities are kept at every energy, the energy and the area of phase space; a third is kept at low energy by the run that starts there and lost at high energy. Hénon and Heiles found the same in 1964: curves at the lowest energy and a scattered sea at the highest. A galaxy's stars have no third integral for every orbit; the regular ones and the chaotic ones live side by side, and which a star is depends on its start. The section at 1/8 shows both from one energy: started at y = 0.1 m, a body of the same energy keeps its twin within 10⁻⁷ m for 500 s (a run read beside this one).

**Try.** Start the 1/6 body at y = 0.1 m: it lies in one of the islands that survive at that energy, and its twin stays within 10⁻⁷ m for 500 s. Raise the energy past 1/6 and the body leaves through a saddle. Turn on the phase view and watch the section fill.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.05", SECOND))
for name, y, speed in (("E = 1/12", "0.1", "0.39665266081716"),
                       ("E = 1/8", "-0.2", "0.452401002061961"),
                       ("E = 1/6", "-0.2", "0.53665631459995")):
    start = ([decimal("0", METRE), decimal(y, METRE)],
             [decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND])
    scene.add_lagrangian_system(name, "henon heiles", start)
    scene.set_system_integrator(name, "rk4", decimal("0.025", SECOND))
    scene.add_twin(f"Twin at {name}", name, "y", 1e-9)
    scene.add_section(f"Section at {name}", name, 0, 0.0, upward=True)
scene.stop_at_time(decimal("500", SECOND))
```

**Sources.** M. Hénon and C. Heiles, "The applicability of the third integral of motion: some numerical experiments", *Astron. J.* 69, 73–79 (1964), its energies untraced (D10.26); H. Poincaré, *Les méthodes nouvelles de la mécanique céleste* (1892–1899); MIT 8.09, Fall 2014, chapter 7; E. Ott, *Chaos in Dynamical Systems*, 2nd ed. (2002), §7.
