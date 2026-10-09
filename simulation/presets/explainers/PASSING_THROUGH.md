**The question.** Take the stop shot and let the bodies pass through each other, as every body did before Tier 4. When do the centres meet, and what happens then?

**The calculator's answer.** Nothing pushes either ball, so each keeps its velocity. The cue ball's centre reaches the object ball's, 0.5 m away at 2 m/s, at **t = 0.25 s**, and goes on to x = 1 m at 0.5 s. The object ball stays at 0.5 m.

**In the scene.** The stop shot's table, balls, step (0.1 ms) and watches, with *Bodies pass through* chosen in the toolbar (`set_collisions(None)`). The radii are still there, drawn as each ball's true size, and they say only whether two balls touch; a scene that does not collide never asks (A4.12).

**Look.**

*t = 0.2216.* The balls overlap in the view, and no Collisions row appears: the scene does not collide them.

*t = 0.2501.* The centres meet along x, noticed in the step ending here. The window holds the calculator's 0.25 s: **validated**.

*t = 0.5.* The cue ball is at 1 m moving at 2 m/s, the object ball at 0.5 m at rest. The system's momentum is 0.34 kg m/s throughout: nothing acted on either ball.

**What it shows.** A radius changes nothing by itself. Collisions are a choice the scene makes before a run, and the same two balls either pass or strike. Every tier before this one let bodies pass; this preset is that world, kept for comparison.

**Try.** Load *The stop shot*: the same scene with collisions on.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions(None)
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
