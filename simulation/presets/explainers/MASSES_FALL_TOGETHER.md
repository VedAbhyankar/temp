**The question.** A 10 g marble, a 2 kg ball and a 10 kg ball are let go together from 20 m up, in Earth's field, with no air. The heavy ball is pulled down a thousand times harder than the marble. Which lands first?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Each body's weight is its mass times the field, W = m g: **0.098 N**, **19.6 N** and **98 N**, all straight down. Each acceleration is its weight over its mass, W/m = m g/m = g: **9.8 m/s²** for all three, since the mass cancels. So all three fall as Tier 0's dropped ball: down at t = √(2 × 20/9.8) = **2.020305 s**, at 19.799 m/s.

**In the scene.** A flat scene, x along and y up, stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). The scene's field is set to (0, −9.8) m/s² (`set_gravity`), so every body with a mass (a body whose acceleration is the net force over its mass) weighs m g in it. The **10 g marble**, the **2 kg ball** and the **10 kg ball** start at rest at (0, 20), (1, 20) and (2, 20) m, with no named forces: their weight is all that acts. A watch, a question the scene asks as it runs, asks when each reaches y = 0; the scene stops at the 10 kg ball's.

**Look.**

*t = 0.* The readings show three weights, (0, −0.098), (0, −19.6) and (0, −98) N, and three accelerations, each (0, −9.8) m/s². The scene never gave any body 9.8 m/s²: each worked it out from its weight and its mass.

*t = 1.* All three are at 15.1049 ± 0.0049 m, a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), against the calculator's 15.1 m, falling at 9.8 m/s. At every step the three heights are one and the same binary64 number: only their declared ranges differ, a little, by the rounding of each m g/m.

*t = 2.021.* All three landings are events, noticed in the same step. The window of each, the stretch of time it surely lies in, runs from 2.020 s to 2.022 s and holds the calculator's 2.020305 s, so all three events are **validated**: a window holds the calculator's moment for its event. Over it each body is between −0.0336 and 0.0258 m up, falling between 19.7960 and 19.8156 m/s, which holds 19.799 m/s. The scene stops.

**What it shows.** Galileo's result, derived. At Tier 0 every falling body was given the same 9.8 m/s², so they could not fall differently (T0.10). Here each is pulled by its own weight and resists by its own mass, and the two are one mass (T2.6): the field pulls ten times harder on ten times the mass, which is ten times harder to speed up. Nothing else in Tier 2 behaves this way: a push or a wind is no larger on a heavier body (see the wind on a light and a heavy ball).

**Try.** Compare at 10 ms (the Compare panel): all three landings are noticed at 2.03 s, their windows widen to 2.02 s to 2.04 s, and every one still holds 2.020305 s. Give the 10 kg ball 1000 kg instead: it still lands in the same step, at 2.021 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
for name, along, mass in (
    ("10 g marble", "0", "0.01"),
    ("2 kg ball", "1", "2"),
    ("10 kg ball", "2", "10"),
):
    ball = scene.add_body(
        name,
        x=Vector2(decimal(along, METRE), decimal("20", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal(mass, KILOGRAM),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (the gravitational force on a mass is m g; ten times the mass, ten times the force); Newton, *Principia* (1687), Definition I (mass "is known by the weight of each body, for it is proportional to the weight, as I have found by experiments on pendulums"); Shiffman, *The Nature of Code*, Chapter 2, "Forces" (the force of gravity, scaled by the mass, is cancelled when the mass is divided out).
