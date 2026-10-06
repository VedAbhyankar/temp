**The question.** A 0.5 kg ball and a 5 kg ball are let go together from 20 m up while a steady wind pushes each sideways with 1 N. Which lands first, and where?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Down, each is pulled by its weight, m g, and falls at 9.8 m/s²: both land at **t = 2.020305 s**, as any dropped ball does. Along, the same 1 N gives the light ball 1/0.5 = **2 m/s²** and the heavy one 1/5 = **0.2 m/s²**. In 2.020305 s the light ball drifts ½ × 2 × t² = **4.0816 m** and the heavy one **0.40816 m**: ten times less, for ten times the mass.

**In the scene.** A flat scene, x along and y up, stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock), in Earth's field, (0, −9.8) m/s². The **0.5 kg ball** and the **5 kg ball** (each a body with a mass, whose acceleration is the net force over its mass) both start at rest at (0, 20) m, each with a force "wind" of (1, 0) N that lasts through the whole run. A watch, a question the scene asks as it runs, asks when each reaches y = 0; the scene stops at the 5 kg ball's.

**Look.**

*t = 0.* The light ball's net force is (1, −4.9) N and its acceleration (2, −9.8) m/s²; the heavy ball's are (1, −49) N and (0.2, −9.8) m/s².

*t = 1.* The light ball is at (0.999 ± 0.001, 15.1049 ± 0.0049) m, where each ± is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included, against the calculator's (1, 15.1) m; the heavy one at (0.0999 ± 0.0001, 15.1049 ± 0.0049) m against (0.1, 15.1) m. Their heights are the same binary64 number at every step.

*t = 2.021.* Both landings are events, noticed in the same step. The window of each, the stretch of time it surely lies in, runs from 2.020 s to 2.022 s and holds the calculator's 2.020305 s, so both events are **validated**: a window holds the calculator's moment for its event. Over it the light ball is between 4.0764 and 4.0885 m along, which holds 4.0816 m, and the heavy one between 0.4076 and 0.4088 m, which holds 0.40816 m. The scene stops.

**What it shows.** Two forces on one body, on two axes, each doing its own work: the wind changes nothing in the fall (T1.2, T2.3). And the difference between a field and a push: the field pulls in proportion to the mass, so every body falls alike, while the wind pushes every body alike, so the light one is blown ten times as far. A real wind's push depends on the body's speed through the air, its shape and its size; here the wind is the spec's constant force, given from outside (T2.8), and drag waits for a later tier.

**Try.** Blow 10 N on the 5 kg ball instead: ten times the force on ten times the mass, and it drifts 4.0816 m, landing beside the light ball.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
for name, mass in (("0.5 kg ball", "0.5"), ("5 kg ball", "5")):
    ball = scene.add_body(
        name,
        x=Vector2(0.0 * METRE, decimal("20", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal(mass, KILOGRAM),
    )
    scene.set_force(ball.id, "wind", Vector2(decimal("1", NEWTON), 0.0 * NEWTON))
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

**Sources.** Shiffman, *The Nature of Code*, Chapter 2, "Forces" (a wind and gravity applied to bodies of different mass; gravity scaled by the mass, so its effect cancels); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws".
