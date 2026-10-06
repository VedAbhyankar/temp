**The question.** A field is a property of the environment, and it acts on the bodies registered to it. Two balls are thrown level at 3 m/s; one is registered to the uniform field, the other is taken out of it. What does each do?

**The calculator's answer.** The ball in the field falls as Galileo's ball does: after t seconds it is 3t m along and ½ × 9.8 × t² m lower; at 2 s, **19.6 m** lower, at (6, 0.4) m. The ball out of the field has no force on it: it keeps its 3 m/s and its height, and at 2 s it is at **(6, 15) m**. Both are followed by the calculator, which starts a new stretch each time a field changes (A5.15).

**In the scene.** A flat scene, x along and y up, stepped every millisecond, with Earth's uniform field, 9.8 m/s² down. The **Ball in the field** starts at (0, 20) m and the **Ball out of it** at (0, 15) m, each 1 kg moving at (3, 0) m/s. The second is taken out of the field's set before the run. The scene stops at 2 s.

**Look.**

*t = 1.* The ball in the field is at (3, 15.1) m, moving at (3, −9.8) m/s; the ball out of it at (3, 15) m, still moving level.

*t = 2.* The ball in the field reads (6, 0.4098 ± 0.0098) m, the calculator's (6, 0.4) inside the range, forward Euler's ½ a t dt; the ball out of it reads (6, 15) m exactly. In the Environment panel the uniform field's group has one box ticked, *Ball in the field*. The Laws table: energy *kept*; momentum and angular momentum *change, as the environment allows*: the field pulls from outside the bodies.

**What it shows.** Each field acts on its own set of bodies, and a body's acceleration is the sum over the fields that hold it. Taking a body out of a set is the whole of turning a field off for it.

**Try.** Tick *Ball out of it* in the uniform field's group, mid-run: from that moment it falls too, and its calculator starts a new stretch.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
scene.add_body(
    "Ball in the field",
    x=Vector2(0.0 * METRE, decimal("20", METRE)),
    v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
floating = scene.add_body(
    "Ball out of it",
    x=Vector2(0.0 * METRE, decimal("15", METRE)),
    v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.unregister("uniform field", floating.id)
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 3 (projectile motion in a uniform field); J. R. Taylor, *Classical Mechanics* (University Science Books, 2005), §3.1 (momentum is kept only without outside forces) and §4.1 (work and potential energy).
