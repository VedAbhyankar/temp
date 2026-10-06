**The question.** A 2 kg ball and a 10 kg ball are dropped together from 20 m. The heavy one weighs five times as much. Does it land faster?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. No, though the weight does five times the work on it: m g h = **392 J** on the light ball and **1960 J** on the heavy one. Kinetic energy is ½ m v², so five times the mass takes five times the energy to reach the same speed. For both the speed is √(2 g h) = 19.799 m/s, at 2.020305 s. This is Galileo's result, Tier 2's a = F/m, seen through energy.

**In the scene.** A flat scene with Earth's field. The **2 kg ball** starts at (0, 20) m and the **10 kg ball** at (2, 20) m, both at rest; each is a body with a mass, whose acceleration is the net force over its mass. Each has a watch, a question the scene asks as it runs, for y = 0, and the scene stops at the second. They are stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock).

**Look.**

*t = 1.* Both balls are 15.1049 ± 0.0049 m up, a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), falling at 9.8 m/s. Their kinetic energies are 96.04 J and 480.2 J, and the weight works on them at 192.08 W and 960.4 W.

*t = 2.021.* Both landings are events, noticed together, and the window of each, the stretch of time it surely lies in, runs from 2.020 s to 2.022 s. The window holds 2.020305 s for each, so both events are **validated**: a window holds the calculator's moment for its event. The weight has done 392.076 ± 0.194 J on the light ball and 1960.378 ± 0.970 J on the heavy one, holding 392 J and 1960 J. The calculator has both arriving at 19.799 m/s: 392 J and 1960 J of kinetic energy. The scene stops.

**What it shows.** Mass cancels from the speed and stays in the energy. The weight's work and the kinetic energy are both proportional to the mass, so the mass cancels from the speed they fix together. The heavy ball carries five times the energy of the light one at every moment, kinetic and potential alike.

**Try.** Make the heavy ball 50 kg. The weight then does 9801.89 ± 4.85 J of work on it, which holds 9800 J, and it lands with the light ball, at 2.020305 s and 19.799 m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
for name, along, mass in (("2 kg ball", "0", "2"), ("10 kg ball", "2", "10")):
    ball = scene.add_body(
        name,
        x=Vector2(decimal(along, METRE), decimal("20", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal(mass, KILOGRAM),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (kinetic energy, the work of gravity).
