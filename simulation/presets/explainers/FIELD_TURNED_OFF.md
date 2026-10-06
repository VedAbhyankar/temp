**The question.** A ball is thrown at (5, 9.8) m/s on the Earth, and the Earth's pull is turned off half a second in. Where does the ball go, and which laws hold?

**The calculator's answer.** For the first 0.5 s the ball is a projectile in the Earth's pull, 9.82022 m/s² at the ground: at 0.5 s it is at (2.5, 9.8 × 0.5 − ½ × 9.82022 × 0.25) = **(2.5, 3.67247) m**, moving at **(5, 4.88989) m/s**. Then nothing acts on it, and it goes straight on at that velocity: at 2 s, 1.5 s later, it is at (2.5 + 7.5, 3.67247 + 7.33484) = **(10, 11.00731) m**. While the pull is on it pulls from outside, so momentum is not kept; once it is off, nothing acts, and from that moment energy, momentum and angular momentum are all kept. The laws are checked over each stretch in which the environment is the same (A5.16).

**In the scene.** A flat scene, stepped every millisecond, standing on the Earth (`set_planet("earth")`): its real pull, G M / r² toward its centre below the origin. The **Ball**, 1 kg, at the origin moving at (5, 9.8) m/s. The pull is scheduled to turn off at 0.5 s (`schedule_field("planet", ...)`, A5.15). The scene stops at 2 s. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0355 m/s² to a body's acceleration, 0.36% of its pull, at 11 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.5.* The pull turns off. The ball is at (2.5, 3.6749 ± 0.0025) m moving at (5, 4.88989) m/s, and its calculator starts a second stretch, a straight line. The Environment panel's line above the Laws table reads *Checked from t = 0.5 s, when the environment changed*.

*t = 2.* The ball reads (10, 11.0098 ± 0.0025) m, still moving at (5, 4.88989) m/s; the calculator's (10, 11.0073) m lies in the range, which is forward Euler's ½ a t dt from the half second in the pull, 0.0025 m, carried along since. The Laws table: all three *kept*, since 0.5 s.

**What it shows.** A field is a switch in the environment: turning it off takes its share out of every member's acceleration at that moment, and the laws are judged afresh from there. Reset turns the field back on, as it began.

**Try.** Untick the *Planet's pull* group's *on* box by hand at any moment of a run, or schedule it to turn on again at 1 s: the ball curves down again from there.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("5", METRE_PER_SECOND), decimal("9.8", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.schedule_field("planet", decimal("0.5", SECOND), False)
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 3 (projectile motion in a uniform field); J. R. Taylor, *Classical Mechanics* (University Science Books, 2005), §3.1 (momentum is kept only without outside forces) and §4.1 (work and potential energy).
