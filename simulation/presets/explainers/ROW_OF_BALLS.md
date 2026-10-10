**The question.** A ball at 1 m/s strikes the first of four identical balls at rest in a row, each 0.1 m from the next. What happens down the row?

**The calculator's answer.** Each collision is the stop shot: equal masses exchange velocities, so the striker stops and the struck ball takes the full 1 m/s on to the next. Each ball has radius 0.0125 m, so each gap closes after 0.1 − 0.025 = 0.075 m, in 0.075 s. The four collisions come at **0.075, 0.15, 0.225 and 0.3 s**, and the last ball leaves at 1 m/s. It started at 0.4 m and was struck at 0.3 s, so it reaches 0.5 m at **0.4 s**.

**In the scene.** A row seen from above, stepped every 0.1 ms, collisions elastic. **Ball 1** at (0, 0) m moving at (1, 0) m/s, and **Ball 2** to **Ball 5** at rest at 0.1, 0.2, 0.3 and 0.4 m; each 0.1 kg with radius 0.0125 m. A watch asks when Ball 5 reaches 0.5 m. The scene stops at 0.5 s.

**Look.**

*t = 0.075, 0.1501, 0.2252, 0.3003.* The Collisions tab fills row by row: Ball 1 and Ball 2, then 2 and 3, 3 and 4, 4 and 5, each **elastic**, each handing on (1, 0) m/s and 0.1 kg m/s, each keeping momentum and kinetic energy. Each is found up to a step late, and the delays add: 0.3003 s for the last.

*t = 0.4004.* Ball 5 reaches 0.5 m: **validated**.

*t = 0.5.* Balls 1 to 4 sit still, each 0.075 m beyond where it started; Ball 5 runs on at 1 m/s.

**What it shows.** A row of equal balls passes momentum along unchanged, one collision at a time: Newton's cradle, with gaps so that each collision stands alone. The ranges of the velocities grow with each collision handed on, from 10⁻¹³ to 10⁻⁹ m/s: each collision's rounding is counted and carried.

**Try.** Give Ball 1 a mass of 0.2 kg before running: it no longer stops, and more than one ball leaves the end of the row.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("elastic")
for name, along, speed in (
    ("Ball 1", "0", "1"),
    ("Ball 2", "0.1", "0"),
    ("Ball 3", "0.2", "0"),
    ("Ball 4", "0.3", "0"),
    ("Ball 5", "0.4", "0"),
):
    ball = scene.add_body(
        name,
        x=Vector2(decimal(along, METRE), 0.0 * METRE),
        v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.1", KILOGRAM),
        radius=decimal("0.0125", METRE),
    )
scene.watch_position(ball.id, decimal("0.5", METRE), axis=0)
scene.stop_at_time(decimal("0.5", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
