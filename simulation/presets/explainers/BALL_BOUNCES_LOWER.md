**The question.** The same ball, dropped from 1 m onto the same floor, now with e = 0.5: the floor gives back half the speed it meets. How high is each bounce?

**The calculator's answer.** The ball meets the floor at u = √(2gh) and leaves at e u. Rising, it turns kinetic energy back into height: ½ (e u)² = g h', so h' = e² u² / 2g = **e² h**. Each bounce is a quarter as high as the one before: **0.25 m, 0.0625 m, 0.015625 m**. The law behind the uniform g is the Earth's 1/r potential, and in it h' = e² h / (1 + (1 − e²) h / R), R = 6371 km: for h = 1 m the factor is 1 − 1.2 × 10⁻⁷, 0.03 µm on the first bounce, far inside the ranges. Each flight up and down takes 2 e times the one before: the tops come at T (1 + e) = **0.6769 s**, then **1.0154 s** and **1.1846 s**, with T = 0.4513 s.

**In the scene.** As in [A ball bounces back to its height](preset:BALL_BOUNCES_BACK), with e = 0.5, stopped at 1.2 s, before the bounces shrink below a millimetre. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0345 m/s² to a body's acceleration, 0.35% of its pull, at 4.43 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.4514.* The contact: the ball meets the floor at 4.43285 m/s and leaves at 2.21642 ± 0.0029 m/s, half as fast. Its kinetic energy falls from 4.91253 J to 1.22813 ± 0.0033 J, a quarter: e² of it. The Laws row for energy now reads *changes, as the environment allows*, since a contact with e below 1 loses kinetic energy.

*t = 0.6772.* The first top, **validated**: the window 0.677 ± 0.0004 s holds the calculator's 0.67710 s, and the ideal 0.6769 s too. The ball's centre is at 0.350294 ± 0.0027 m: its bottom 0.2503 ± 0.0027 m up, which holds 0.25 m.

*t = 1.016.* The second top, validated, at 0.162701 ± 0.0048 m: 0.0627 ± 0.0048 m, which holds 0.0625 m.

*t = 1.186.* The third top, validated, at 0.115637 ± 0.0061 m: 0.0156 ± 0.0061 m, which holds 0.015625 m. Each bounce's range grows by about 2 mm: the contact is found at the end of a step and began up to a step before, and the ranges declare the difference.

**What it shows.** The restitution is the ratio of speeds after and before, e = −u'/u, and the heights go as its square, h' = e² h, from the energy the ball carries up. The flights shorten as 2 eⁿ T, and their sum, T (1 + 2e / (1 − e)) = 1.354 s, is finite: infinitely many bounces end in a finite time, after which the ball rests on the floor. The ratio is a property of the two bodies, measured first by Newton with balls hung as pendulums and let swing into each other (Principia, the Scholium to the Laws of Motion): balls of wound wool parted with about 5/9 of the speed they met with, e ≈ 0.56; steel with nearly the same; cork with a little less; glass with about 15/16, e ≈ 0.94. The 0.5 here is the spec's figure, a little below Newton's wool.

**Try.** Set e = 0.8 before running: the first top comes at 0.81 s, 0.64 m up, e² of the drop.

Measured. The Evidence panel sets this floor's e = 0.5 beside real balls. Martin and Bruce Allen dropped a basketball from 2.05 m (the top of a door), filmed it with a phone, and read the rebound height from the frames; the coefficient of restitution is ε = √(rebound height / release height), and they give each figure's estimated uncertainty (arXiv:2202.03034v2, Tables I and II). They fit their model to each table by χ², the squared residuals weighted by the squares of those uncertainties (their Eq. 15), and find 13.4 for the fifteen basketball points and 3.3 for the seven tennis points; that statistic counts residuals in standard deviations, so the uncertainties are read here as standard ones. The balls fell through air, which slows a ball on the way down and again on the way up, so the ε the frames give lies below the ball's own e, the ratio of the speeds at the floor, which is what this scene's e is. The prediction is therefore a range, from the drag's bound up to e (decisions 9, `simulation/presets/bounce_drag.py`). A ball falls through the drag κ v², κ = ρ A C/(2 m), with a small constant part a₀ that holds the drag at low speeds. Falling a height h from rest it reaches v² = ((g − a₀)/κ)(1 − exp(−2 κ h)), leaves the floor at e v and rises ln(1 + κ e² v²/(g + a₀))/(2 κ), so ε² = ln(1 + e² ((g − a₀)/(g + a₀))(1 − exp(−2 κ h)))/(2 κ h). The paper names no mass or size for its balls, so the bound takes the largest, lightest ball the rules allow, and assumes the balls were regulation (A7.22): a size 7 basketball of 770 mm circumference (245 mm across) and 580 g (FIBA, Official Basketball Rules 2026, Equipment, Table 1), a tennis ball 73.0 mm across and 56.0 g (ITF, Rules of Tennis 2026, Appendix I, the size of type 3). The air is the densest a room holds, 1.2930 kg/m³ (dry air at 0 °C and 760 mm Hg, the CRC Handbook as the Physics Factbook quotes it, to 3σ), with Maxwell's viscosity, 1.878 × 10⁻⁵ Pa s at 0 °C and his temperature coefficient over 0 to 40 °C. C is the greatest value of Morrison's correlation for a smooth sphere's drag coefficient over the Reynolds numbers the drop reaches, 10⁴ to 1.09 × 10⁵ for the basketball, 0.429 (the drop stays below the drag crisis at 2 × 10⁵), and 10⁴ to 3.25 × 10⁴ for the tennis ball, 0.399; a₀ is the excess of the correlation's force at lower Reynolds numbers over that quadratic part, 1.7 × 10⁻⁶ of g for the basketball and 4.9 × 10⁻⁵ for the tennis ball. κ h is 0.0463 for the basketball and 0.0395 for the tennis ball, so the least ε is 0.9567 at e = 1 and 0.4860 at e = 0.5 for the basketball, 0.9626 and 0.4880 for the tennis ball. A ball's seams, grooves, felt and spin are not in a smooth sphere's correlation, and the balls' measured drag is not read (docs/sources/TO_READ.md). The range's middle is the nominal value in the separations below. The basketball's e rises with its pressure, 0.407 ± 0.009 at 14.7 psi and 0.582 ± 0.012 at 15.7 psi, so e = 0.5, with its range 0.4860 to 0.5000, lies between them: 9.55σ from the middle of the range above the first (at least 8.78σ) and 7.42σ below the second (at least 6.83σ): it disagrees with both. The tennis ball's e rises with its temperature, 0.447 ± 0.023 at 251 K and 0.621 ± 0.014 at 274 K; against 0.4880 to 0.5000 the first stands 2.04σ away (at least 1.78σ), which agrees, and the second 9.07σ (at least 8.64σ), which disagrees. A tennis ball cooled to about 251 K bounces as this preset's ball does, to a quarter of its height each time. The coefficient belongs to the ball and to its state; the scene takes it as a number chosen before the run (A7.14).

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0002", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0.5", DIMENSIONLESS))
scene.add_static_body(
    "Floor",
    x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
)
ball = scene.add_rigid_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("1.1", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.5", KILOGRAM),
    shape=shapes.Disc(decimal("0.1", METRE)),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_at_time(decimal("1.2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic and inelastic collisions); Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006); Isaac Newton, *Philosophiae Naturalis Principia Mathematica* (1687), Book I, Axioms or Laws of Motion, the Scholium after Corollary VI (the ratios 5 to 9 and 15 to 16).
