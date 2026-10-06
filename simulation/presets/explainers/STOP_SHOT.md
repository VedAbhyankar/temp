**The question.** A cue ball rolls at 2 m/s straight into an identical ball at rest. What does each do after they meet?

**The calculator's answer.** Two equal masses in an elastic collision along the line of their centres exchange velocities. With m₁ = m₂ = m, v₁ = 2 m/s and v₂ = 0, the closed form gives

v₁' = v₁ − 2m₂/(m₁ + m₂) · v₁ = 0,  v₂' = v₁ = 2 m/s.

The momentum, m v = 0.17 × 2 = **0.34 kg m/s**, and the kinetic energy, ½ m v² = **0.34 J**, are the same before and after. The balls, each of radius 0.0285 m, touch when their centres are 0.057 m apart: the cue ball has then rolled 0.5 − 0.057 = 0.443 m, at **t = 0.2215 s**. The object ball, at 0.5 m when struck, reaches x = 1 m 0.25 s later, at 0.4715 s.

**In the scene.** A flat table seen from above, stepped every 0.1 ms, with no field, and bodies that collide elastically (the toolbar's *Collide elastically*). The **Cue ball** and the **Object ball**, 0.17 kg and 0.0285 m in radius each, start at (0, 0) m moving at (2, 0) m/s and at (0.5, 0) m at rest. A watch asks when the centres meet along x; another when the object ball reaches x = 1 m. The scene stops at 0.5 s.

**Look.**

*t = 0.2216.* The step ending here finds the balls touching and closing, and the scene collides them there and then. The Collisions tab gains a row: **elastic**, velocities (2, 0) and (0, 0) m/s before, (0, 0) and (2, 0) m/s after, momentum 0.34 kg m/s before and after, kinetic energy 0.34 J before and after, both **kept**. The collision is found one step after the first touch at 0.2215 s: in that step the balls closed by 0.2 mm, which is the whole of Tier 4's error in the time of contact. Each ball's calculator starts a new stretch from its new velocity, and every later step is checked against it.

*t = 0.4717.* The object ball reaches x = 1 m; the window holds the calculator's moment, and the event is **validated**. The cue ball sits at 0.4432 m. The watch on the centres meeting never answers: with collisions on, the centres never come nearer than 0.057 m.

*t = 0.5.* The scene stops. The system's momentum reads 0.34 kg m/s, as at the start: **kept**.

**What it shows.** Momentum is mass times velocity, and a collision only moves it between bodies (A4.3). In an elastic collision the kinetic energy is kept too (A4.6), and for equal masses head on the only answer that keeps both is the exchange: the striker stops dead. A billiard player's stop shot is this collision with the cue ball sliding, before it starts to roll; rolling needs rotation, Tier 6's.

**Try.** Choose *Bodies pass through* in the toolbar before running, or load *Balls that pass through*: the watch on the meeting answers at 0.25 s and the cue ball runs on.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("elastic")
cue = scene.add_body(
    "Cue ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
    radius=decimal("0.0285", METRE),
)
target = scene.add_body(
    "Object ball",
    x=Vector2(decimal("0.5", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
    radius=decimal("0.0285", METRE),
)
scene.watch_meeting(cue.id, target.id, axis=0)
scene.watch_position(target.id, decimal("1", METRE), axis=0)
scene.stop_at_time(decimal("0.5", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
