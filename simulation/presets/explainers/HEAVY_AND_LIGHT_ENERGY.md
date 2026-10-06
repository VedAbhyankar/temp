**The question.** A 2 kg ball and a 10 kg ball are dropped together from 20 m. The heavy one weighs five times as much. Does it land faster?

**The calculator's answer.** No, though the weight does five times the work on it: in the Earth's real pull, **392.8077 J** on the light ball and **1964.0385 J** on the heavy one. Kinetic energy is ½ m v², so five times the mass takes five times the energy to reach the same speed. For both the speed is 19.8193 m/s, at 2.01823 s. This is Galileo's result, Tier 2's a = F/m, seen through energy.

**In the scene.** A flat scene standing on the Earth (`set_planet("earth")`). The **2 kg ball** starts at (0, 20) m and the **10 kg ball** at (2, 20) m, both at rest. Each has a watch for y = 0, and the scene stops at the second. They are stepped every 1 ms. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.37% of its pull, at 19.8 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 1.* Both balls are 15.0948 ± 0.0049 m up, falling at 9.82017 m/s. Their kinetic energies are 96.436 J and 482.178 J, and the weight works on them at 192.872 W and 964.358 W.

*t = 2.019.* Both landings are events, noticed together, and the window of each runs from 2.018 s to 2.020 s. The window holds 2.01823 s for each, so both events are **validated**. The weight has done 392.913 ± 0.39 J on the light ball and 1964.566 ± 1.9 J on the heavy one, holding 392.8077 J and 1964.0385 J. The calculator has both arriving at 19.8193 m/s: 392.806 J and 1964.03 J of kinetic energy. The scene stops.

**What it shows.** Mass cancels from the speed and stays in the energy. The weight's work and the kinetic energy are both proportional to the mass, so the mass cancels from the speed they fix together. The heavy ball carries five times the energy of the light one at every moment, kinetic and potential alike.

**Try.** Make the heavy ball 50 kg. The weight then does 9822.8 ± 9.7 J of work on it, which holds its 9820.19 J, and it lands with the light ball, at 2.01823 s and 19.8193 m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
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
