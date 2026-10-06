**The question.** A 0.5 kg ball and a 5 kg ball are let go together from 20 m up while a steady wind pushes each sideways with 1 N. Which lands first, and where?

**The calculator's answer.** Down, each is pulled by its weight, m g, in the Earth's real pull, 9.82016 m/s² 20 m up, and falls at that acceleration: both land at **t = 2.01823 s**, as any dropped ball from 20 m does. Along, the same 1 N gives the light ball 1/0.5 = **2 m/s²** and the heavy one 1/5 = **0.2 m/s²**. In 2.01823 s the light ball drifts ½ × 2 × t² = **4.0733 m** and the heavy one **0.40733 m**: ten times less, for ten times the mass.

**In the scene.** A flat scene, x along and y up, stepped every 1 ms, standing on the Earth: its real pull, G M / r² toward its centre below the origin. The **0.5 kg ball** and the **5 kg ball** both start at rest at (0, 20) m, each with a force "wind" of (1, 0) N that lasts through the whole run. A watch asks when each reaches y = 0; the scene stops at the 5 kg ball's. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.38% of its pull, at 20.2 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.* The light ball's net force is (1, −4.91008) N and its acceleration (2, −9.82016) m/s²; the heavy ball's are (1, −49.1008) N and (0.2, −9.82016) m/s².

*t = 1.* The light ball is at (0.999 ± 0.001, 15.0948 ± 0.0049) m, where each ± is its range, against the calculator's (1, 15.0899) m; the heavy one at (0.0999 ± 0.0001, 15.0948 ± 0.0049) m against (0.1, 15.0899) m. Their heights agree to 10⁻¹² m at every step: the light ball, blown farther along, feels the pull leaning a little more toward the Earth's centre, and a little less of it downward.

*t = 2.019.* Both landings are events, noticed in the same step. The window of each runs from 2.018 s to 2.020 s and holds the calculator's 2.01823 s, so both events are **validated**. Over it the light ball is between 4.06829 and 4.0804 m along, which holds 4.07325 m, and the heavy one between 0.406829 and 0.40804 m, which holds 0.407325 m. The scene stops.

**What it shows.** Two forces on one body, on two axes, each doing its own work: the wind changes nothing in the fall (A1.5, A2.4). And the difference between a planet's pull and a push: the pull is in proportion to the mass, so every body falls alike, while the wind pushes every body alike, so the light one is blown ten times as far. A real wind's push depends on the body's speed through the air, its shape and its size; here the wind is the spec's constant force, given from outside (A2.9), and drag waits for a later tier.

**Try.** Blow 10 N on the 5 kg ball instead: ten times the force on ten times the mass, and it drifts 4.0733 m, landing beside the light ball.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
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

**Sources.** Shiffman, *The Nature of Code*, Chapter 2, "Forces" (a wind and gravity applied to bodies of different mass; gravity scaled by the mass, so its effect cancels); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws"; G. Petit and B. Luzum (eds.), IERS Conventions (2010), table 1.1 (the Earth's G M).
