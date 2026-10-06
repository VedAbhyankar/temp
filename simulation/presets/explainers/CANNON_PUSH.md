**The question.** Tier 1 launched a ball by giving it 20 m/s at 45° at the start. A cannon does it by pushing. Push a 5 kg cannonball, at rest, along a barrel at 45° for one step of 1 ms, then leave it to its weight. How hard must the cannon push, and does the ball then fly as Tier 1's launched ball does?

**The calculator's answer.** To give 20 m/s in Δt = 0.001 s the push must be F = m·Δv/Δt = 5 × 20/0.001 = **100 000 N** along the barrel, (70 710.678, 70 710.678) N. The weight in the Earth's real pull, 5 × 9.82022 = 49.1011 N at the ground, acts during the push too, so for that millisecond the net force is (70 710.678, 70 661.577) N and a = (14 142.136, 14 132.315) m/s². After it the ball moves at (14.1421, 14.1323) m/s: exactly the velocity a ball launched at 20 m/s has after falling for 1 ms. From then on both fall, so their velocities keep together, and both are at the top at **t = 1.44010 s**, 14.1421/9.82022 s after the launch. But during the push the ball, starting from rest, averaged 10 m/s and moved ½ × 20 × 0.001 = **1 cm** up the barrel, while the launched ball moved 2 cm. So the cannonball flies the launched ball's path 1 cm behind it along the barrel: its top is (20.359, 10.176) m, 7 mm lower than the launched ball's 10.183 m, and it lands at **t = 2.87971 s**, **40.718 m** away, 1.4 cm short of the launched ball's 40.732 m and half a millisecond earlier.

**In the scene.** A flat scene, x along and y up, stepped every 1 ms, standing on the Earth: its real pull, G M / r² toward its centre below the origin, 9.82022 m/s² at the ground. The **Launched ball** is Tier 1's: a body without a mass, whose acceleration is given directly. It starts at (0, 0) m and is given `polar(20 m/s, 45°)` and, as its acceleration, the Earth's pull where it starts (`field_at` the origin), (0, −9.82022) m/s². The pull does not act on it, since it has no mass to pull (A2.14); its acceleration is given, and stays that of the ground. The **Cannonball** has a mass of 5 kg. It starts at rest at (0, 0) m with a force "cannon" of `polar(100 000 N, 45°)`, scheduled to end at 0.001 s, the end of the first step. Three watches ask when the cannonball's v_y reaches 0, when it reaches y = 0, and when the launched ball does; the scene stops at the last. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.38% of its pull, at 20 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.* The cannonball's net force is the cannon's push plus its weight, (70 710.7, 70 661.6) N, and its acceleration (14 142.1, 14 132.3) m/s². The launched ball has no forces and no weight: it has no mass.

*t = 0.001.* The push is over. The schedule has ended it, and the forces gathered for the step were cleared after it (A2.5): from now on only the weight is applied. The cannonball moves at (14.1421, 14.1323) m/s, the launched ball's velocity to every digit shown. Euler has left it at (0, 0) ± 0.0071 m, since in its one step it moved at the velocity the step began with, none. The calculator has it at (0.00707, 0.00707) m, 1 cm up the barrel; the launched ball is at (0.01414, 0.01414) m. Euler's declared error, ½·|a|·dt² = 0.00707 m on each axis, is that gap exactly.

*t = 1.441.* The cannonball's top is noticed, an event. Its window runs from 1.440 s to 1.441 s and holds the calculator's 1.44010 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the ball is between 20.3435 and 20.3717 m along and between 10.1619 and 10.1902 m up, which holds (20.3591, 10.1760) m. Both balls move at 14.1421 m/s along; the cannonball falls at 0.008776 m/s, the launched ball at 0.008806 m/s. The real pull, 10 m up, is weaker than the ground's by 3 × 10⁻⁵ m/s², and the launched ball, given the ground's pull, has gained 3 × 10⁻⁵ m/s more speed downward.

*t = 2.881.* The cannonball's landing is noticed. The window, 2.878 s to 2.882 s, holds 2.87971 s: **validated**. Over it the ball is between 40.6798 and 40.7505 m along, which holds 40.7181 m.

*t = 2.882.* The launched ball lands. Its window, 2.880 s to 2.883 s, holds 2.88021 s: **validated**, between 40.7294 and 40.7718 m along, which holds 40.7323 m. Both move down at 14.1597 m/s, and along at 14.1421 and 14.1420 m/s: 40 m along, the real pull leans back toward the Earth's centre by x/R of itself, 6 × 10⁻⁵ m/s², and has slowed the cannonball along by 9 × 10⁻⁵ m/s. The scene stops.

**What it shows.** A force acting for a time changes a velocity, by F·Δt/m, and the spec's accumulate-and-clear pattern does it: the cannon's push and the weight are gathered for one step, act through it, and are cleared, and after that the motion is Tier 1's. What a push cannot do is give its velocity instantly: the ball speeds up through the push and trails a ball that had its speed from the start by ½·v·Δt, 1 cm here. The shorter the push, the smaller the gap. Beside it, the launched ball's given acceleration, the ground's pull held fixed, is Tier 1's uniform stand-in for the Earth's pull: over this 10 m high, 40 m long flight it parts from the real pull by a tenth of a millimetre.

**Try.** Spread the same push over 10 ms: a force of 10 000 N, its end scheduled at 0.01 s. The ball still leaves at 20 m/s and still tops out at 1.44010 s, but it now trails by ½ × 20 × 0.01 = 10 cm: its top is (20.295, 10.112) m, and it lands at 2.87520 s, 40.591 m away.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
launched = scene.add_object(
    "Launched ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
    a=scene.field_at(Vector2(0.0 * METRE, 0.0 * METRE)),
)
ball = scene.add_body(
    "Cannonball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("5", KILOGRAM),
)
scene.set_force(
    ball.id, "cannon", polar(decimal("100000", NEWTON), degrees(decimal("45", DIMENSIONLESS)))
)
scene.schedule_force(ball.id, decimal("0.001", SECOND), "cannon", None)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(scene.watch_position(launched.id, 0.0 * METRE, axis=1))
```

**Sources.** The spec's third Tier 2 scenario; Newton, *Principia* (1687), Law II ("The alteration of motion is ever proportional to the motive force impress'd", Motte's translation, 1729); Shiffman, *The Nature of Code*, Chapter 2, "Forces" ("Force Accumulation": the forces are summed and the acceleration cleared before each update); MIT 8.01 Fall 1999 (Lewin), Lecture 4, "The Motion of Projectiles" (the launched ball's flight); G. Petit and B. Luzum (eds.), IERS Conventions (2010), table 1.1 (the Earth's G M).
