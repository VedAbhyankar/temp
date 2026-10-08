**The question.** A 1 kg ball is thrown straight up at 10 m/s with the Earth's pull switched off. One second later, when the ball is 10 m up, the pull comes on. The ball rises a little further, turns and falls back. How fast is it moving when it passes the place it was thrown from? If energy were kept come what may, it would pass at 10 m/s, as a ball thrown up in a steady pull does.

**The calculator's answer.** With no pull the ball climbs at a steady 10 m/s and is **10 m** up at 1 s, its kinetic energy 50 J throughout. When the pull comes on, the ball has, at 10 m, the potential energy m φ(10 m) = **98.2021 J** the planet's pull gives that place (zero at the ground, A3.8, A5.27). From then on the pull stays the same, so kinetic plus potential energy stays at 50 + 98.2021 = **148.202 J**. The ball rises 10²/(2 × 9.8202) = 5.0915 m more, to its top at **15.0915 m** at **2.018310 s**, and comes back to the ground at **3.771471 s** with ½ m v² = 148.202 J: **17.2164 m/s**. It returns with 98.2 J more than it was thrown with. The pull did that much more work on the way down than on the way up, because on the way up it was absent for the first 10 m.

**In the scene.** A flat scene, stepped every millisecond, with the Earth's real pull (`set_planet("earth")`) switched off at the start. The **Ball**, 1 kg, starts at the origin moving at (0, 10) m/s. The pull is scheduled to switch on at 1 s (A5.15). Watches: the ball's vertical velocity reaching 0, and the ball reaching y = 0, which stops the scene.

**Look.**

*t = 0.5.* The ball is at (0, 5) m moving at (0, 10) m/s. With no field acting the Readings give its kinetic energy alone, 50 J, and the Laws table reads energy, momentum and angular momentum *kept*.

*t = 1.* The pull comes on. The ball is at (0, 10) m, still at 10 m/s, and its mechanical energy reads 148.202 J: 50 J of kinetic energy and 98.2021 J of potential energy that the place 10 m up now has. The Environment panel's line above the Laws table reads *Checked from t = 1 s, when the environment changed*: the account of energy closes at the change and a new one opens, since the energy of the old law and the energy of the new one are two different sums. The Energy graph, which counts every recorded step by the law in force now, shows the mechanical energy climbing steadily from 50 J at 0 s to 148.2 J at 1 s, then level.

*t = 2.019.* The top, an event whose window, 2.018 to 2.019 s, holds the calculator's 2.018310 s: **validated**. The ball is at 15.0966 ± 0.005 m, the calculator's 15.0915 m inside its range.

*t = 3.773.* The landing, an event whose window, 3.771 to 3.774 s, holds the calculator's 3.771471 s: **validated**. The calculator's velocity there is −17.2164 m/s. The ball's kinetic energy is 148.46 J at the step just past the ground; the work account reads 98.33 ± 0.27 J done by the weight against a kinetic energy gained of 98.46 J, and the two **agree**. The Laws table reads energy *kept* since 1 s and momentum *changes, as the environment allows*, since the planet pulls from outside.

**What it shows.** The work–energy theorem holds through the switch: the weight did 98.2 J of work and the ball gained 98.2 J of kinetic energy. What fails is the conservation of energy, which needs more than the theorem. It needs a potential energy that depends on where the ball is and on nothing else. Here the potential energy of the place 10 m up was zero before 1 s and 98.2 J after: the law changed with time, and energy changed by the amount the potential energy jumped where the ball was, dE/dt = ∂U/∂t. Emmy Noether's theorem (1918) runs the other way too: a law the same at every moment keeps energy. A pull that switched on every time the ball was high and off every time it was low would lift it higher on each trip, a perpetual motion machine that nature does not allow because its laws do not change with the clock.

**Try.** Tick the pull's *on* box in the Environment panel before the run, so that it acts from the start: the ball tops out at 5.0915 m at 1.018307 s and lands at 2.036614 s at 10 m/s, with the 50 J it was thrown with; the scheduled turning at 1 s finds the pull already on and changes nothing but the start of the Laws table's account. Schedule the pull to turn on at 0.5 s as well: the ball tops out at 10.0915 m and lands at 2.951928 s at 14.0784 m/s, 49.1 J richer. Schedule it to turn off again at 2 s, just before the top, and stop at 4 s: the ball drifts on upward at 0.18 m/s for good, its 148.2 J become 0.016 J.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_field_on("planet", False)
ball = scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("10", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.schedule_field("planet", decimal("1", SECOND), True)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (work, potential energy and the conservation of mechanical energy); E. Noether, "Invariante Variationsprobleme", *Nachrichten von der Gesellschaft der Wissenschaften zu Göttingen, Mathematisch-Physikalische Klasse* (1918), 235–257 (a symmetry in time keeps energy).
