**The question.** A field is a property of the environment, and it acts on the bodies registered to it. Two balls are thrown level at 3 m/s; one is registered to the Earth's pull, the other is taken out of it. What does each do?

**The calculator's answer.** The ball in the pull falls as Galileo's ball does, at 9.82016 m/s², the Earth's pull 20 m up: after t seconds it is 3t m along and ½ × 9.82016 × t² m lower; at 2 s, **19.6403 m** lower, at (6, 0.3597) m. The calculator keeps the pull where the ball started; the pull's growth on the way down and its lean toward the Earth's centre are carried as a bounded error, 21 µm on the height at 2 s (A5.28). The ball out of the pull has no force on it: it keeps its 3 m/s and its height, and at 2 s it is at **(6, 15) m**. Both are followed by the calculator, which starts a new stretch each time a field changes (A5.15).

**In the scene.** A flat scene, x along and y up, stepped every millisecond, standing on the Earth (`set_planet("earth")`): its real pull, G M / r² toward its centre below the origin, 9.82022 m/s² at the ground. The **Ball in the field** starts at (0, 20) m and the **Ball out of it** at (0, 15) m, each 1 kg moving at (3, 0) m/s. The second is taken out of the planet's set before the run (`unregister("planet", ...)`). The scene stops at 2 s. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.37% of its pull, at 19.9 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 1.* The ball in the field is at (3, 15.0948 ± 0.0049) m, moving at (3, −9.82017) m/s; the ball out of it at (3, 15) m, still moving level.

*t = 2.* The ball in the field reads (6, 0.3695 ± 0.0098) m, the calculator's (6, 0.3597) m inside the range, forward Euler's ½ a t dt; 6 m along, the pull leans back toward the Earth's centre and has slowed it along by 9 µm/s. The ball out of it reads (6, 15) m, its range rounding alone, 2 × 10⁻¹³ m. In the Environment panel the *Planet's pull* group has one box ticked, *Ball in the field*. The Laws table: energy *kept*; momentum and angular momentum *change, as the environment allows*: the planet's pull pulls from outside the bodies.

**What it shows.** Each field acts on its own set of bodies, and a body's acceleration is the sum over the fields that hold it. Taking a body out of a set is the whole of turning a field off for it.

**Try.** Tick *Ball out of it* in the *Planet's pull* group, mid-run: from that moment it falls too, and its calculator starts a new stretch.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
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
scene.unregister("planet", floating.id)
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 3 (projectile motion in a uniform field); J. R. Taylor, *Classical Mechanics* (University Science Books, 2005), §3.1 (momentum is kept only without outside forces) and §4.1 (work and potential energy).
