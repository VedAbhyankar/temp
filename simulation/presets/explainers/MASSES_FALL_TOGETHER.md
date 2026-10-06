**The question.** A 10 g marble, a 2 kg ball and a 10 kg ball are let go together from 20 m up, on the Earth, with no air. The heavy ball is pulled down a thousand times harder than the marble. Which lands first?

**The calculator's answer.** The pull is the Earth's real one, G M / r² toward its centre, r the distance from that centre: G M / R² = **9.82022 m/s²** at the ground, and 20 m up smaller by 2h/R of itself, 6 parts in a million, **9.82016 m/s²**. Each body's weight is its mass times the pull, W = m g: **0.0982016 N**, **19.6403 N** and **98.2016 N**, all toward the centre. Each acceleration is its weight over its mass, W/m = m g/m = g: **9.82016 m/s²** for all three, since the mass cancels. So all three fall as Tier 0's dropped ball, with the pull where they start: down at t = √(2 × 20/9.82016) = **2.01823 s**, at 19.8193 m/s, 2 ms sooner than Tier 0's ball, given 9.8 m/s². On the way down the pull grows by 6 parts in a million; the calculator keeps the pull where the fall began and carries what that leaves out as a bounded error, 22 µm on the height at the landing and 2 µs on its moment (A5.28).

**In the scene.** A flat scene, x along and y up, stepped every 1 ms. The scene stands on the Earth (`set_planet("earth")`): its centre lies 6371 km straight below the origin, so y is the height above the ground, and every body with a mass weighs m g where it is. The **10 g marble**, the **2 kg ball** and the **10 kg ball** start at rest at (0, 20), (1, 20) and (2, 20) m, with no named forces: their weight is all that acts. A watch asks when each reaches y = 0; the scene stops at the 10 kg ball's. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.37% of its pull, at 19.8 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.* The readings show three weights, (0, −0.0982016), (−3.08 × 10⁻⁶, −19.6403) and (−3.08 × 10⁻⁵, −98.2016) N, and three accelerations of −9.82016 m/s² down. The scene never gave any body 9.82016 m/s²: each worked it out from its weight and its mass. The pull on the balls 1 and 2 m along leans back toward the Earth's centre, below the origin, by x/R of itself: 1.54 µm/s² along for each metre.

*t = 1.* All three are at 15.0948 ± 0.0049 m, against the calculator's 15.0899 m, falling at 9.82017 m/s; the pull on them has grown to 9.82018 m/s². The three heights agree to 3 × 10⁻¹² m at every step: the pull's tilt toward the centre, 1 and 2 m along, takes parts in 10¹³ from its downward part.

*t = 2.019.* All three landings are events, noticed in the same step. The window of each runs from 2.018 s to 2.020 s and holds the calculator's 2.01823 s, so all three events are **validated**. Over it each body is between −0.0351 and 0.0244 m up, falling between 19.8171 and 19.8368 m/s, which holds 19.8193 m/s. The scene stops.

**What it shows.** Galileo's result, derived. At Tier 0 every falling body was given the same 9.8 m/s², so they could not fall differently (A0.14). Here each is pulled by its own weight, G M m / r², and resists by its own mass, and the two are one mass (A2.7): the Earth pulls ten times harder on ten times the mass, which is ten times harder to speed up. Nothing else in Tier 2 behaves this way: a push or a wind is no larger on a heavier body (see the wind on a light and a heavy ball).

**Try.** Compare at 10 ms (the Compare panel): all three landings are noticed at 2.03 s, their windows widen to 2.01 s to 2.03 s, and every one still holds 2.01823 s. Give the 10 kg ball 1000 kg instead: it still lands in the same step, at 2.019 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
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

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (the gravitational force on a mass is m g; ten times the mass, ten times the force); Newton, *Principia* (1687), Definition I (mass "is known by the weight of each body, for it is proportional to the weight, as I have found by experiments on pendulums"); Shiffman, *The Nature of Code*, Chapter 2, "Forces" (the force of gravity, scaled by the mass, is cancelled when the mass is divided out); G. Petit and B. Luzum (eds.), IERS Conventions (2010), table 1.1 (the Earth's G M, 3.986004418 × 10¹⁴ m³/s²).
