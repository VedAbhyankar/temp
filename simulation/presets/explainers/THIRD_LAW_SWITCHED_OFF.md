**The question.** Two pucks float in deep space, a 2 kg puck and a 1 kg puck 1 m from it, with a compressed spring between them. Released, the spring pushes them apart with 6 N for 1 s. Newton's third law says the spring pushes on both, equally and oppositely. What if it did not, and the push acted on the light puck alone? Could a pair of bodies then drive itself through space?

**The calculator's answer.** With the third law, the light puck gets +6 N and the heavy one −6 N for 1 s: accelerations of +6 and −3 m/s², velocities after the push of **+6 and −3 m/s**. Their momenta, 1 × 6 = +6 and 2 × (−3) = −6 kg m/s, sum to **zero**, as they did at rest, and their centre of mass stays at (2 × 0 + 1 × 1)/3 = **1/3 m** all the way. With the push on the light puck alone, it reaches 6 m/s as before, the heavy puck stays at rest, and the pair's momentum grows to **6 kg m/s** in 1 s with nothing pushed the other way. Its centre of mass accelerates at 6/3 = 2 m/s² for the second the push lasts and then moves on at **2 m/s**: it is 1/3 + 1 + 4 = **5⅓ m** along at 3 s. The pair has propelled itself.

**In the scene.** A flat scene with no field, stepped every 0.01 s. The **honest pair**, a 2 kg and a 1 kg puck at (0, 2) and (1, 2) m, carries a pair of forces named *spring*: (6, 0) N on the light puck and (−6, 0) N on the heavy one, set together and scheduled to end together at 1 s (A2.15). The **one-sided pair**, the same pucks at (0, −2) and (1, −2) m, carries a force *spring* of (6, 0) N on the light puck alone, scheduled to end at 1 s. The scene stops at 3 s.

**Look.**

*t = 0.01.* After the first step the system's momentum reads (0.06, 0) kg m/s, all of it the one-sided pair's. The Environment panel's Laws table reads momentum *changes, as the environment allows*, from 0.01 s, because named forces act besides the fields: the scene promises no conservation law while forces are given from outside, and the run shows the law failing at its first step.

*t = 1.* The pushes end. The honest light puck is at (3.97 ± 0.03, 2) m moving at 6 m/s, the honest heavy one at (−1.485 ± 0.015, 2) m moving at −3 m/s (the calculator: 4 and −1.5 m; the ranges are forward Euler's lag, ½ a t dt). The one-sided light puck is at (3.97 ± 0.03, −2) m at 6 m/s; its partner has not moved. The system's momentum is (6 ± 5.1e-14, 0) kg m/s, its kinetic energy 45 J: 27 J in the honest pair, 18 J in the other.

*t = 3.* The honest pucks are at −7.485 ± 0.015 m and 15.97 ± 0.03 m: their centre of mass, (2 × (−7.485) + 1 × 15.97)/3, is 1/3 m, where it began, to the last digit, since Euler's lags on the two pucks are in the ratio of their accelerations and cancel in the weighted sum. The one-sided pair's centre is at (2 × 0 + 15.97)/3 = 5.32 ± 0.01 m, holding the calculator's 5⅓ m, and moving at 2 m/s.

**What it shows.** Newton's third law is what forbids a self-propelled pair. A force between two bodies changes their momenta by equal and opposite amounts in every instant, so their total, and the motion of their centre of mass, cannot change from inside; a pair can only rearrange itself about a centre that stays put. Switch the law off and a closed box with a spring inside could push itself to any speed: the cartoon of a cart pulled along by a magnet held out on a stick in front of it. In this engine the third law is not registered as a law of its own. It is made by construction: `set_force_pair` builds the force on one body and exactly its negative on the other (A2.15), Tier 4's collisions give the two bodies equal and opposite impulses, and Tier 5's gravitation pulls each pair with equal and opposite forces. The momentum check catches a breach: the scene reads the system's momentum after every step against its value when the stretch began (A5.16), and the Laws table marks the first step it differs, here 0.01 s. While named forces act, the environment promises no conservation law, so the table shows the breach as a change the environment allows; under fields alone, which promise momentum, the same breach would read BROKEN, in red.

**Try.** Remove the two one-sided pucks (the Objects panel's **Remove**) and run: the Laws table reads momentum *kept* and angular momentum *kept*, and only energy *changes*, by the 27 J the spring gives the honest pair. End the light puck's one-sided push at 0.5 s in place of 1 s: the pair's momentum stops at (3, 0) kg m/s, the light puck coasts at 3 m/s, and the pair's centre of mass at 1 m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
push = Vector2(decimal("6", NEWTON), 0.0 * NEWTON)
heavy = scene.add_body(
    "Heavy puck, honest pair",
    x=Vector2(0.0 * METRE, decimal("2", METRE)),
    v=at_rest,
    mass=decimal("2", KILOGRAM),
)
light = scene.add_body(
    "Light puck, honest pair",
    x=Vector2(decimal("1", METRE), decimal("2", METRE)),
    v=at_rest,
    mass=decimal("1", KILOGRAM),
)
scene.add_body(
    "Heavy puck, one-sided pair",
    x=Vector2(0.0 * METRE, decimal("-2", METRE)),
    v=at_rest,
    mass=decimal("2", KILOGRAM),
)
pushed = scene.add_body(
    "Light puck, one-sided pair",
    x=Vector2(decimal("1", METRE), decimal("-2", METRE)),
    v=at_rest,
    mass=decimal("1", KILOGRAM),
)
scene.set_force_pair(light.id, heavy.id, "spring", push)
scene.schedule_force_pair(light.id, heavy.id, decimal("1", SECOND), "spring", None)
scene.set_force(pushed.id, "spring", push)
scene.schedule_force(pushed.id, decimal("1", SECOND), "spring", None)
scene.stop_at_time(decimal("3", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6 (Newton's third law: contact forces as pairs, the recoil of a gun); Newton, *Principia* (1687), Law III, and Corollary IV (the common centre of gravity of bodies acting on one another does not change its state of motion).
