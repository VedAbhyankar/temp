**The question.** The spec's Tier 4 scenario: a 2 kg glider at 3 m/s runs into a 1 kg glider at rest and they stick together. How fast does the pair move, and where did the kinetic energy go?

**The calculator's answer.** Stuck together they share one velocity, the total momentum over the total mass: (2 × 3 + 1 × 0)/3 = **2 m/s**. The momentum is 6 kg m/s before and after. The kinetic energy is ½ × 2 × 9 = **9 J** before and ½ × 3 × 4 = **6 J** after: 3 J is lost, into the latch that holds them, as heat and sound the scene does not model. The gliders (radius 0.05 m each) touch when the 0.7 m gap has closed to 0.1 m, at **t = 0.2 s**. The light glider, then at 0.7 m, reaches 1 m after 0.15 s, at **0.35 s**.

**In the scene.** An air track, stepped every 0.1 ms, with *Collide and stick* chosen (`set_collisions("stick")`). The **Heavy glider**, 2 kg, at (0, 0) m at (3, 0) m/s; the **Light glider**, 1 kg, at (0.7, 0) m at rest. A watch asks when the light glider reaches x = 1 m. The scene stops at 0.6 s.

**Look.**

*t = 0.2.* The collision: **stick**, (3, 0) and (0, 0) m/s before, (2, 0) and (2, 0) m/s after. Momentum 6 kg m/s: **kept**. Kinetic energy 9 J before, 6 J after: **lost**, as a sticking collision must, and the row says so.

*t = 0.3501.* The light glider reaches 1 m: **validated**.

*t = 0.6.* The pair at 1.4 m and 1.5 m, moving together at 2 m/s.

**What it shows.** Momentum is kept in every collision, elastic or not (A4.3). Kinetic energy is kept only in an elastic one; when bodies stick, as much of it is lost as the momentum allows (A4.7). Tier 3's energy diagnostic finds the loss: the energy now and the energy before do not overlap.

**Try.** Choose *Collide elastically* before running: the heavy glider goes on at 1 m/s, the light one leaves at 4 m/s, and the kinetic energy stays 9 J.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("stick")
scene.add_body(
    "Heavy glider",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
    radius=decimal("0.05", METRE),
)
light = scene.add_body(
    "Light glider",
    x=Vector2(decimal("0.7", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
    radius=decimal("0.05", METRE),
)
scene.watch_position(light.id, decimal("1", METRE), axis=0)
scene.stop_at_time(decimal("0.6", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
