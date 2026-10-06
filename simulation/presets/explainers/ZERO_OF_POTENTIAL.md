**The question.** Two 2 kg balls each fall 20 m: one from 20 m above the scene's origin down to the origin, the other from the origin to 20 m below it. Their potential energies are different numbers. Does it matter?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. No: only differences of potential energy are physical. Measured from the origin, the upper ball starts with m g y = **392 J** and ends with 0. The lower one starts with 0 and ends with **−392 J**. Each loses 392 J, the weight's work on it, and each arrives 2.020305 s later at 19.799 m/s with 392 J of kinetic energy. Where potential energy is zero is a choice, made once for the whole scene: here, the origin (S3.1).

**In the scene.** A flat scene with Earth's field. The **Ball above the origin**, 2 kg, starts at (0, 20) m, and the **Ball below the origin**, 2 kg, at (5, 0) m, both at rest; each is a body with a mass, whose acceleration is the net force over its mass. Two watches, questions the scene asks as it runs, ask when the first reaches y = 0 and when the second reaches y = −20 m, and the scene stops at the second. It is stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock).

**Look.**

*t = 1.* Both balls fall at 9.8 m/s, each with 96.04 J of kinetic energy. The upper ball's potential energy is 296.056 ± 0.096 J (the ± is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included) and the lower one's −95.944 ± 0.096 J: still 392 J apart, as they started. Their mechanical energies are 392.096 ± 0.096 J and 0.096 ± 0.096 J; each range holds its own start.

*t = 2.021.* Both arrivals are events, noticed together, and the window of each, the stretch of time it surely lies in, runs from 2.020 s to 2.022 s. The window holds 2.020305 s for each, so both events are **validated**: a window holds the calculator's moment for its event. Each ball has 392.270 J of kinetic energy. Their potential energies are −0.076 ± 0.194 J and −392.076 ± 0.194 J. The weight has done 392.076 ± 0.194 J of work on each. The scene stops.

**What it shows.** Potential energy is the weight's work counted from a reference: −m g · (x − x_ref). Moving the reference shifts every potential energy by one constant, and changes no difference, no work and no motion. Below the reference, potential energy is negative, and nothing is wrong with that.

**Try.** Start the second ball at 50 m and watch it reach 30 m. Its potential energy runs from 980 J down to 587.92 ± 0.19 J: the same 392 J lost. It arrives at 2.020305 s, falling at 19.799 m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
for name, along, top, bottom in (
    ("Ball above the origin", "0", "20", "0"),
    ("Ball below the origin", "5", "0", "-20"),
):
    ball = scene.add_body(
        name,
        x=Vector2(decimal(along, METRE), decimal(top, METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
    )
    landing = scene.watch_position(ball.id, decimal(bottom, METRE), axis=1)
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (potential energy is defined up to a constant; only its differences are physical).
