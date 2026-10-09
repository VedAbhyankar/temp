**The question.** Two balls of a Newton's cradle swing in together at 1 m/s and strike three at rest. Two balls leave the far end at 1 m/s. Why two? One ball at 2 m/s would carry the same 0.2 kg m/s of momentum. So would four at 0.5 m/s.

**The calculator's answer.** Momentum alone leaves the answer open; momentum and kinetic energy together close it. The five balls are equal, 0.1 kg each. Before the blow they carry p = 2 × 0.1 × 1 = **0.2 kg m/s** and K = 2 × ½ × 0.1 × 1² = **0.1 J**. If n balls leave together at a speed u, momentum asks n × 0.1 × u = 0.2, so u = 2/n m/s, and their kinetic energy is n × ½ × 0.1 × (2/n)² = 0.2/n J. Only n = 2 gives 0.1 J: one ball at 2 m/s would carry 0.2 J, twice what came in, and four at 0.5 m/s only 0.05 J. In a row of separate elastic collisions between equal balls each pair exchanges velocities, and the two incoming velocities are handed down the row one after the other.

**In the scene.** A flat scene with elastic collisions, stepped every 0.1 ms. Five balls of 0.1 kg and radius 12.5 mm lie along the x axis: **Ball 1** at −0.126 m and **Ball 2** at −0.1 m, both moving at 1 m/s, a millimetre apart; **Ball 3**, **Ball 4** and **Ball 5** at rest at 0, 0.026 and 0.052 m, a millimetre apart. The scene watches Balls 4 and 5 reach x = 0.2 m and stops at 0.3 s.

**Look.**

*t = 0.075.* Ball 2 strikes Ball 3, 75 mm away when the run began: they exchange velocities, Ball 2 stopping and Ball 3 moving at 1 m/s. The Collisions tab lists the collision, momentum and kinetic energy *kept*.

*t = 0.0781.* Six collisions in 3 ms pass the two velocities down the row: 2 with 3 at 0.075 s, 1 with 2 and 3 with 4 at 0.076 s, 2 with 3 at 0.077 s, 4 with 5 at 0.0771 s, 3 with 4 at 0.0781 s. Each is an exchange between equal balls, and each keeps momentum and kinetic energy.

*t = 0.2251.* Ball 5 reaches x = 0.2 m, the window 0.2250 to 0.2252 s holding the calculator's moment, *validated*. Ball 4 follows it at 0.251 s, validated too.

*t = 0.3.* Balls 1, 2 and 3 are at rest within 10⁻¹¹ m/s; Balls 4 and 5 move at (1, 0) m/s, with ranges under 10⁻¹¹ m/s. The system line reads the momentum (0.2, 0) kg m/s, kept, and the kinetic energy 0.1 J, kept.

**What it shows.** Momentum fixes how much motion leaves the row, and kinetic energy fixes how it is shared: two balls at the speed that came in. A row of equal balls hands each velocity on by exchange, so the number of balls that leave equals the number that came in. A real cradle's steel balls touch and are springy; the blow then runs down the row as a wave, and the outcome drifts slightly from this one (Tier 9).

**Try.** Set Ball 2's velocity to (0, 0) m/s before the run, so that one ball comes in alone: one ball leaves, Ball 5, at 1 m/s, and Balls 1 to 4 end at rest, the momentum 0.1 kg m/s kept.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("elastic")
for name, along, speed in (
    ("Ball 1", "-0.126", "1"),
    ("Ball 2", "-0.1", "1"),
    ("Ball 3", "0", "0"),
    ("Ball 4", "0.026", "0"),
    ("Ball 5", "0.052", "0"),
):
    ball = scene.add_body(
        name,
        x=Vector2(decimal(along, METRE), 0.0 * METRE),
        v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.1", KILOGRAM),
        radius=decimal("0.0125", METRE),
    )
    if name in ("Ball 4", "Ball 5"):
        scene.watch_position(ball.id, decimal("0.2", METRE), axis=0)
scene.stop_at_time(decimal("0.3", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic and inelastic collisions); F. Herrmann and P. Schmälzle, "Simple explanation of a well-known collision experiment", *Am. J. Phys.* 49(8), 761–764 (1981) (why the number of balls out equals the number in, and when it does not).
