**The question.** Two beads slide without friction from one point to another 1 m lower and π/2 m along, in the Earth's real pull: one down a straight wire, the shortest path, one down an upturned cycloid, the curve a point on the rim of a rolling wheel of radius 0.5 m traces. Which arrives first? And a third bead, let go a quarter of the way up the cycloid, how long does it take?

**The calculator's answer.** On the straight wire of length L = √(1 + π²/4) = 1.862096 m the bead has the constant acceleration g sin α = g/L = 5.27374 m/s², so it arrives at t = L √(2/g) = **0.840351 s**. On the cycloid x = R(θ + sin θ), y = R(1 − cos θ), the arc length from the bottom is s = 4R sin(θ/2) and the height y = s²/(8R): the bead's equation in s is s̈ = −(g/4R) s, a linear oscillator of ω = √(g/(4R)) whatever its amplitude. From rest anywhere on the arc it reaches the bottom in a quarter period, π √(R/g) = **0.708885 s**: from the cusp, and from a quarter of the way up alike. Johann Bernoulli posed the quickest descent in 1696 and found the cycloid; Huygens had found in 1659 that it is also the tautochrone, the curve of equal times.

**In the scene.** Three systems from the catalogue: **Cycloid**, a bead on the cycloid let go at θ = −179°, 0.999924 m above the bottom, just inside the cusp where the mass matrix 2 m R²(1 + cos θ) is zero and the state would be refused (A10.3); **Wire**, a bead on the straight wire let go at its top; **Low on the cycloid**, let go at θ = −60°, 0.25 m above the bottom. The cycloid's beads are stepped by RK4, the wire's by Störmer–Verlet, every 1 ms, and the scene stops at 0.85 s.

**Look.**

*t = 0.3.* The Cycloid bead has dropped to y = 0.619 m, already moving at θ̇ = 4.4313 rad/s; the Wire bead has covered 0.237 m of its 1.862 m and is still 0.873 m up.

*t = 0.6.* The Cycloid bead is 0.057 m above the bottom; the Wire bead is at y = 0.490 m, halfway down.

*t = 0.709.* The first step past the calculator's 0.708885 s. Both cycloid beads have just passed the bottom: θ = 5.20 × 10⁻⁴ rad at 4.43159 rad/s and θ = 2.61 × 10⁻⁴ rad at 2.21588 rad/s. Run back to θ = 0 at those rates, the two crossings are at 0.708883 s and 0.708882 s, together, and within 3 × 10⁻⁶ s of π √(R/g). The Wire bead is still 0.288 m up.

*t = 0.85.* The Wire bead is at s = 1.905141 m, past the wire's end at 1.862 m, where ½ (g/L) t² puts it to the last digit shown. It crossed the end at 0.840351 s, 0.131 s after the cycloid's bead. Each bead's H stayed at its start within 6 × 10⁻⁸ J, the Noether table's promise from a shift in time.

**What it shows.** The shortest path is the slower one. The cycloid drops steeply first, and the bead's speed, √(2 g h) at each depth, is gained early and carried over the longer arc. Both arrive with the same speed, 4.43 m/s, the energy of a 1 m drop; the cycloid's bead arrives 15.6% sooner. In the cycloid's arc length the bead is a linear oscillator, and a linear oscillator's period does not depend on its amplitude: so a bead let go from a quarter of the height arrives with the one from the top. Tier 10 sees both facts in one Lagrangian, written once with the places of the bead as functions of θ.

**Try.** Let the wire go straight down a 1 m drop: t = √(2/g) = 0.4513 s, faster than the cycloid, which ends π/2 m along. Release the low bead at −10°, then at −170°: it arrives at 0.708885 s each time.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
rest = [0.0 * (DIMENSIONLESS / SECOND)]
scene.add_lagrangian_system("Cycloid", "bead on a cycloid", ([Quantity(math.radians(-179.0))], rest))
scene.set_system_integrator("Cycloid", "rk4")
scene.add_lagrangian_system("Wire", "bead on a line", ([0.0 * METRE], [0.0 * METRE_PER_SECOND]))
scene.add_lagrangian_system("Low on the cycloid", "bead on a cycloid", ([Quantity(math.radians(-60.0))], rest))
scene.set_system_integrator("Low on the cycloid", "rk4")
scene.stop_at_time(decimal("0.85", SECOND))
```

**Sources.** H. Goldstein, C. Poole and J. Safko, *Classical Mechanics*, 3rd ed., §2.2 (the brachistochrone); MIT 8.223 (IAP 2017, M. Evans), Lec. 2 and 3, building up to the principle of least action; J. Bernoulli, *Acta Eruditorum*, June 1696, the problem posed; C. Huygens, *Horologium Oscillatorium* (1673), the tautochrone (D10.12).
