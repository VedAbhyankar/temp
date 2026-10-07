**The question.** Noether's theorem ties each conservation law to a symmetry of L. Bend one law of the universe and keep the others: which conserved quantities survive, and does the engine know which before the run begins?

**The calculator's answer.** A body of 1 kg about a fixed centre that pulls 1 N at 1 m. In our universe the pull falls as r⁻², and L = ½ m (ṙ² + r² φ̇²) + k/r has three symmetries. A shift in time leaves L unchanged, so the energy function h is kept (A10.5). A turn, φ → φ + ε, leaves it unchanged, so p_φ = m r² φ̇ is kept. And the inverse square has a third, hidden symmetry, which keeps the eccentricity vector e = ((l²/r − m k) r̂ − l p_r φ̂)/(m k), pointing at the perihelion (Laplace, Hamilton, Runge, Lenz; A10.16). Bend gravitation's power to 3 (A5.3): U = −F₀ a (a/r)²/2. U still has no t and no φ, so h and p_φ are still promised, by L's form, before a step is taken (A10.6). The hidden symmetry belongs to r⁻² alone: its Poisson bracket {e, H} is a multiple of F(r) − k/r², zero only at r = a, so e is promised nothing. Started at r = 1 m with φ̇ = 1.01 rad/s, 1% faster than the circular orbit's 1 rad/s, the body's energy is T + U = ½ (1.01)² − ½ = 0.01005 J, above zero: in an r⁻³ pull every orbit that starts outside the circle with that energy spirals away (Cotes's spirals).

**In the scene.** `scene.bend("A5.3", 3)` before the run; the **Orbit** is the catalogue's central-power system, which takes its exponent from the scene's universe where none is given, so the Laws table can name the bend. RK4 at 10 ms, its shadow at 5 ms for Richardson's estimate. The scene stops at 15 s.

**Look.**

*t = 0.* r = 1 m, φ = 0, ṙ = 0, φ̇ = 1.01 rad/s. The Laws table: the energy function from a shift in time, promised; p_φ from a shift of φ, promised; the eccentricity vector from the inverse square's hidden symmetry, unpromised, its reason "the pull falls as r^-3, which has no such symmetry (A5.3 bent)". e = 0.0201, at 0°.

*t = 5 s.* r = 1.22577 m, moving out at 0.08199 m/s. p_φ = 1.01 kg m²/s, as at the start; h = 0.0100499999999 J, 1.1 × 10⁻¹³ J from its start, within Richardson's estimate 1.2 × 10⁻¹³ J. e has grown to 0.1871 and turned to 97.97°: the Laws table now reads it "changes, as L allows".

*t = 10 s.* r = 1.73494 m. p_φ = 1.01, h kept within 6 × 10⁻¹⁴ J; e = 0.4283 at −133.73°.

*t = 15 s.* r = 2.35 m, moving out at 0.1283 m/s, φ̇ = 0.1829 rad/s: the turn slows as r² φ̇ holds at 1.01. e = 0.5806 at −65.36°: in 15 s it has swept round more than once and grown 29 times.

**What it shows.** The engine sorts the laws before the run, by L's form: the two that come from symmetries of space and time survive a bent power, and the one that comes from the inverse square's own symmetry does not. The run then confirms both halves: h and p_φ hold to 10⁻¹³, while e wanders by its whole size. Bertrand's theorem says the same from the other side: only r⁻² and r among power laws close every bound orbit, and the eccentricity vector is what closes them. In our universe the same start gives an ellipse of eccentricity 0.0201 whose vector stays at 0° for every orbit (the [inverse square's closed ellipse](preset:INVERSE_CUBE_UNIVERSE) shows it beside r⁻²·¹ and r⁻³).

**Try.** Unbend A5.3 (the Universe tab, or `scene.unbend("A5.3")`): all three laws are expected and kept, e fixed at 0.0201 and 0°. Bend it to 4: h and p_φ still hold and e again wanders. Start the body at 0.99 rad/s under r⁻³: its energy is below zero, and it spirals in toward the centre, Cotes's other spiral. Bend the metric of space instead (A1.3, Manhattan's): the pull's distance r (|cos φ| + |sin φ|) depends on φ, the turn is no symmetry, and p_φ is promised nothing; the pull has a kink at each axis, so a step of 0.5 ms is needed for the run's error to stay below the change it shows.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.01", SECOND))
scene.bend("A5.3", 3)
start = ([decimal("1", METRE), decimal("0", DIMENSIONLESS)],
         [0.0 * METRE_PER_SECOND, decimal("1.01", DIMENSIONLESS / SECOND)])
scene.add_lagrangian_system("Orbit", "central power", start)
scene.set_system_integrator("Orbit", "rk4")
scene.stop_at_time(decimal("15", SECOND))
```

**Sources.** E. Noether, "Invariante Variationsprobleme", *Nachr. Ges. Wiss. Göttingen* (1918), 235; J. Bertrand, *Comptes rendus* 77, 849 (1873); H. Goldstein, C. Poole and J. Safko, *Classical Mechanics*, 3rd ed., sections 3.6 and 3.9 (Bertrand, the Laplace–Runge–Lenz vector); MIT 8.09 (Fall 2014), Chapter 2, symmetries and Noether's theorem; R. Cotes, *Harmonia mensurarum* (1722), the spirals.
