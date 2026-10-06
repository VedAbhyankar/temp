**The question.** A 0.45 kg football is kicked at 20 m/s, 45° up, straight down the pitch, while a steady crosswind pushes it sideways with 1 N. Where does it land, compared with the same kick in still air?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The motion has three axes, each on its own. Up, the weight gives 9.8 m/s² down: the ball is back on the ground at **t = 2.886150 s**, as Tier 1's launch at 45°. Along, nothing acts: 14.1421 m/s for 2.886150 s, **40.816 m**. Across, the wind gives 1/0.45 = **2.2222 m/s²**: ½ × 2.2222 × 2.886150² = **9.2554 m** to the side, where it arrives moving sideways at 6.4137 m/s. The kick in still air lands at (40.816, 0, 0) m at the same moment.

**In the scene.** A solid scene of three axes, x along, y up and z across, stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock), in Earth's field, (0, −9.8, 0) m/s². The **Kick in still air** and the **Kick in a crosswind**, 0.45 kg each, each a body with a mass (its acceleration is the net force over its mass), both start at (0, 0, 0) m with `spherical(20 m/s, 45°, 0°)`: 45° up, turned 0° round. The second has a force "wind" of (0, 0, 1) N that never ends. A watch, a question the scene asks as it runs, asks when each reaches y = 0; the scene stops at the second's.

**Look.**

*t = 0.* The windblown ball's net force reads (0, −4.41, 1) N, its weight and the wind, and its acceleration (0, −9.8, 2.2222) m/s².

*t = 1.* Both balls are at (14.1421, 9.2470 ± 0.0049) m along and up, where ± 0.0049 m is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included; the windblown one is also 1.11 ± 0.0011 m across, against the calculator's 1.1111 m, moving across at 2.2222 m/s.

*t = 2.888.* Both landings are events, noticed in the same step. The window of each, the stretch of time it surely lies in, runs from 2.886 s to 2.889 s and holds the calculator's 2.886150 s, so both events are **validated**: a window holds the calculator's moment for its event. Over it both balls are between 40.8142 and 40.8566 m along; the still-air kick is at 0 across, and the windblown one between 9.2480 and 9.2737 m across, which holds 9.2554 m. The scene stops.

**What it shows.** Forces in three axes add and act axis by axis: a force across moves the ball across and touches neither its height nor its progress along the pitch. It lands at the same moment and the same distance along as the kick in still air, only displaced sideways.

**Try.** Make the windblown ball twice as heavy, 0.9 kg: the same wind gives it half the acceleration, and it lands 4.6277 m to the side.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector3(
        0.0 * METRE_PER_SECOND_SQUARED,
        decimal("-9.8", METRE_PER_SECOND_SQUARED),
        0.0 * METRE_PER_SECOND_SQUARED,
    )
)
for name in ("Kick in still air", "Kick in a crosswind"):
    ball = scene.add_body(
        name,
        x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
        v=spherical(
            decimal("20", METRE_PER_SECOND),
            degrees(decimal("45", DIMENSIONLESS)),
            degrees(decimal("0", DIMENSIONLESS)),
        ),
        mass=decimal("0.45", KILOGRAM),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.set_force(ball.id, "wind", Vector3(0.0 * NEWTON, 0.0 * NEWTON, decimal("1", NEWTON)))
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (F = ma as a vector relationship); Shiffman, *The Nature of Code*, Chapter 2, "Forces" (a wind as a force applied every frame).
