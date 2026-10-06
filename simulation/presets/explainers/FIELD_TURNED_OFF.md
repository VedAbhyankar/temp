**The question.** A ball is thrown at (5, 9.8) m/s in Earth's field, and the field is turned off half a second in. Where does the ball go, and which laws hold?

**The calculator's answer.** For the first 0.5 s the ball is a projectile: at 0.5 s it is at (2.5, 9.8 × 0.5 − 4.9 × 0.25) = **(2.5, 3.675) m**, moving at **(5, 4.9) m/s**. Then nothing acts on it, and it goes straight on at that velocity: at 2 s, 1.5 s later, it is at (2.5 + 7.5, 3.675 + 7.35) = **(10, 11.025) m**. While the field is on it pulls from outside, so momentum is not kept; once it is off, nothing acts, and from that moment energy, momentum and angular momentum are all kept. The laws are checked over each stretch in which the environment is the same (A5.16).

**In the scene.** A flat scene, stepped every millisecond, with Earth's uniform field, 9.8 m/s² down. The **Ball**, 1 kg, at the origin moving at (5, 9.8) m/s. The field is scheduled to turn off at 0.5 s (A5.15). The scene stops at 2 s.

**Look.**

*t = 0.5.* The field turns off. The ball is at (2.5, 3.675) m moving at (5, 4.9) m/s, and its calculator starts a second stretch, a straight line. The Environment panel's line above the Laws table reads *Checked from t = 0.5 s, when the environment changed*.

*t = 2.* The ball reads (10, 11.0274 ± 0.0025) m, still moving at (5, 4.9) m/s; the calculator's (10, 11.025) m lies in the range, which is forward Euler's ½ a t dt from the half second under the field, 0.00245 m, carried along since. The Laws table: all three *kept*, since 0.5 s.

**What it shows.** A field is a switch in the environment: turning it off takes its share out of every member's acceleration at that moment, and the laws are judged afresh from there. Reset turns the field back on, as it began.

**Try.** Untick the field's *on* box by hand at any moment of a run instead, or schedule it to turn on again at 1 s: the ball curves down again from there.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("5", METRE_PER_SECOND), decimal("9.8", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.schedule_field("uniform field", decimal("0.5", SECOND), False)
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 3 (projectile motion in a uniform field); J. R. Taylor, *Classical Mechanics* (University Science Books, 2005), §3.1 (momentum is kept only without outside forces) and §4.1 (work and potential energy).
