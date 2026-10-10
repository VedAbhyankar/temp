**The question.** A 100 kg runner at 3 m/s and a 75 kg tackler at 4 m/s meet head on and hold on to each other. Where do they go?

**The calculator's answer.** The total momentum is 100 × 3 + 75 × (−4) = 300 − 300 = **0**. Stuck together they move at 0/175 = **0 m/s**: they stop where they meet. All the kinetic energy, ½ × 100 × 9 + ½ × 75 × 16 = 450 + 600 = **1050 J**, is lost. Each player is a disc of radius 0.3 m; they start 2.7 m apart and close at 7 m/s, so they meet when the gap is 0.6 m, at **t = 0.3 s**, the runner at 0.9 m and the tackler at 1.5 m.

**In the scene.** A field seen from above, stepped every 0.1 ms, *Collide and stick*. The **Runner**, 100 kg, at (0, 0) m at (3, 0) m/s; the **Tackler**, 75 kg, at (2.7, 0) m at (−4, 0) m/s. The scene stops at 0.6 s.

**Look.**

*t = 0.3001.* The collision: stick, (3, 0) and (−4, 0) m/s before, (0, 0) m/s each after. Momentum 0 before and after, **kept**; kinetic energy 1050 J before, 0 after, **lost**.

*t = 0.6.* Both stand where they met, at 0.9003 m and 1.4996 m.

**What it shows.** Kinetic energy is lost entirely when the bodies stick and their total momentum is zero: there is no motion left to carry any. The lighter, faster tackler stops the heavier runner because their momenta are equal and opposite.

**Try.** Make the tackler 70 kg before running: the pair now moves on at 20/170 = 0.12 m/s in the runner's direction.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("stick")
scene.add_body(
    "Runner",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("100", KILOGRAM),
    radius=decimal("0.3", METRE),
)
scene.add_body(
    "Tackler",
    x=Vector2(decimal("2.7", METRE), 0.0 * METRE),
    v=Vector2(decimal("-4", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("75", KILOGRAM),
    radius=decimal("0.3", METRE),
)
scene.stop_at_time(decimal("0.6", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
