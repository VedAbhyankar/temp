**The question.** Tier 1 launched a ball by giving it 20 m/s at 45° at the start. A cannon does it by pushing. Push a 5 kg cannonball, at rest, along a barrel at 45° for one step of 1 ms, then leave it to its weight. How hard must the cannon push, and does the ball then fly as Tier 1's launched ball does?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. To give 20 m/s in Δt = 0.001 s the push must be F = m·Δv/Δt = 5 × 20/0.001 = **100 000 N** along the barrel, (70 710.678, 70 710.678) N. The weight, (0, −49) N, acts during the push too, so for that millisecond the net force is (70 710.678, 70 661.678) N and a = (14 142.136, 14 132.336) m/s². After it the ball moves at (14.1421, 14.1323) m/s: exactly the velocity a ball launched at 20 m/s has after falling for 1 ms. From then on both feel only g, so their velocities agree at every moment, and both are at the top at **t = 1.443075 s**. But during the push the ball, starting from rest, averaged 10 m/s and moved ½ × 20 × 0.001 = **1 cm** up the barrel, while the launched ball moved 2 cm. So the cannonball flies the launched ball's path 1 cm behind it along the barrel: its top is (20.401, 10.197) m, 7 mm lower than 10.204 m, and it lands at **t = 2.885650 s**, **40.802 m** away, 1.4 cm short of the launched ball's 40.816 m and half a millisecond earlier.

**In the scene.** A flat scene, x along and y up, stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock), in Earth's field, (0, −9.8) m/s². The **Launched ball** is Tier 1's: a body without a mass, whose acceleration is given directly. It starts at (0, 0) m and is given `polar(20 m/s, 45°)` and an acceleration of (0, −9.8) m/s². The field does not pull it, since it has no mass to pull (S2.4); its acceleration is given. The **Cannonball**, 5 kg, is a body with a mass, whose acceleration is the net force over its mass. It starts at rest at (0, 0) m with a force "cannon" of `polar(100 000 N, 45°)`, scheduled to end at 0.001 s, the end of the first step. Three watches, questions the scene asks as it runs, ask when the cannonball's v_y reaches 0, when it reaches y = 0, and when the launched ball does; the scene stops at the last.

**Look.**

*t = 0.* The cannonball's net force is the cannon's push plus its weight, (70 710.678, 70 661.678) N, and its acceleration (14 142.136, 14 132.336) m/s². The launched ball has no forces and no weight: it has no mass.

*t = 0.001.* The push is over. The schedule has ended it, and the forces gathered for the step were cleared after it (T2.4): from now on only the weight is applied. The cannonball moves at (14.1421, 14.1323) m/s, the launched ball's velocity to every digit shown. Euler has left it at (0, 0) ± 0.0071 m, a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), since in its one step it moved at the velocity the step began with, none. The calculator has it at (0.00707, 0.00707) m, 1 cm up the barrel; the launched ball is at (0.01414, 0.01414) m. Euler's declared error, ½·|a|·dt² = 0.00707 m on each axis, is that gap exactly.

*t = 1.444.* The cannonball's top is noticed, an event. Its window, the stretch of time it surely lies in, runs from 1.443 s to 1.444 s and holds the calculator's 1.443075 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the ball is between 20.3859 and 20.4142 m along and between 10.1829 and 10.2111 m up, which holds (20.401, 10.197) m. Both balls move at (14.1421, −0.0091) m/s: they top out together.

*t = 2.887.* The cannonball's landing is noticed. The window, 2.884 s to 2.888 s, holds 2.885650 s: **validated**. Over it the ball is between 40.7647 and 40.8354 m along, which holds 40.802 m.

*t = 2.888.* The launched ball lands. Its window, 2.886 s to 2.889 s, holds 2.886150 s: **validated**, between 40.8142 and 40.8566 m along, which holds 40.816 m. Both still move at (14.1421, −14.1603) m/s. The scene stops.

**What it shows.** A force acting for a time changes a velocity, by F·Δt/m, and the spec's accumulate-and-clear pattern does it: the cannon's push and the weight are gathered for one step, act through it, and are cleared, and after that the motion is Tier 1's. What a push cannot do is give its velocity instantly: the ball speeds up through the push and trails a ball that had its speed from the start by ½·v·Δt, 1 cm here. The shorter the push, the smaller the gap.

**Try.** Spread the same push over 10 ms: a force of 10 000 N, its end scheduled at 0.01 s. The ball still leaves at 20 m/s and still tops out at 1.443075 s, but it now trails by ½ × 20 × 0.01 = 10 cm: its top is (20.337, 10.133) m, and it lands at 2.881141 s, 40.675 m away.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
launched = scene.add_object(
    "Launched ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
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

**Sources.** The spec's third Tier 2 scenario; Newton, *Principia* (1687), Law II ("The alteration of motion is ever proportional to the motive force impress'd", Motte's translation, 1729); Shiffman, *The Nature of Code*, Chapter 2, "Forces" ("Force Accumulation": the forces are summed and the acceleration cleared before each update); MIT 8.01 Fall 1999 (Lewin), Lecture 4, "The Motion of Projectiles" (the launched ball's flight).
