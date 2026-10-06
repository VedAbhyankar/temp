**The question.** A 0.1 kg ball and a 10 kg ball are launched together at 20 m/s and 45° in Earth's field, with no air. The heavy one weighs a hundred times as much. Does it follow a lower path?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Their weights are (0, −0.98) N and (0, −98) N; their accelerations are each weight over its mass, (0, −9.8) m/s², the same. So each flies Tier 1's launch at 45°: y = x − 0.0245x², up 10.204 m at 1.443075 s, and down **40.816 m** away at **t = 2.886150 s**.

**In the scene.** A flat scene, x along and y up, stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock), in Earth's field, (0, −9.8) m/s². The **0.1 kg ball** and the **10 kg ball** both start at (0, 0) m with `polar(20 m/s, 45°)`, and no named forces; each is a body with a mass, whose acceleration is the net force over its mass. A watch, a question the scene asks as it runs, asks when each reaches y = 0; the scene stops at the 10 kg ball's. They are drawn one over the other the whole way.

**Look.**

*t = 0.* The weights read (0, −0.98) N and (0, −98) N, and both accelerations (0, −9.8) m/s².

*t = 1.* Both are at (14.1421, 9.2470 ± 0.0049) m, where ± 0.0049 m is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included, against the calculator's (14.1421, 9.2421) m, moving at (14.1421, 4.3421) m/s: the same numbers Tier 1's launched ball shows at 1 s. Their positions are the same binary64 numbers at every step; only the ranges of their heights differ, a little, by the rounding of each m g/m.

*t = 2.888.* Both landings are events, noticed in the same step. The window of each, the stretch of time it surely lies in, runs from 2.886 s to 2.889 s and holds the calculator's 2.886150 s, so both events are **validated**: a window holds the calculator's moment for its event. Over it each ball is between 40.8142 and 40.8566 m along, which holds 40.816 m. The scene stops.

**What it shows.** Galileo's result in two axes: the path of a thrown body does not depend on its mass, because the field's pull grows with the mass exactly as the resistance to it does (T2.6). This is Tier 1's launched ball, its 9.8 m/s² now caused by a weight in place of being given.

**Try.** Launch both at 60°: they land together, 35.348 m away, at 3.534798 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
for name, mass in (("0.1 kg ball", "0.1"), ("10 kg ball", "10")):
    ball = scene.add_body(
        name,
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
        mass=decimal(mass, KILOGRAM),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (the gravitational force m g) and Lecture 4, "The Motion of Projectiles"; Shiffman, *The Nature of Code*, Chapter 2, "Forces" (gravity scaled by mass).
