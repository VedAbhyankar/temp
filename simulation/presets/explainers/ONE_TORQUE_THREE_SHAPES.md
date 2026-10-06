**The question.** The same torque, 1 N m, twists three bodies of the same mass, 6 kg: a disc of radius 0.5 m, a square 1 m on a side, and a rod 1 m long. Which turns fastest?

**The calculator's answer.** Their moments of inertia differ with how far the mass lies from the centre. The disc: ½ m r² = **0.75 kg m²**. The square: m (w² + h²)/12 = 6 × 2/12 = **1 kg m²**. The rod: m L²/12 = **0.5 kg m²**. So α = τ / I is **1.333, 1 and 2 rad/s²**, and after 2 s the spins are 2.667, 2 and 4 rad/s. Each has gained the same angular momentum, τ t = **2 kg m²/s**: the torque fixes the angular momentum, and the shape decides how fast that is.

**In the scene.** Seen from above, stepped every 1 ms. The **Disc** at (−2, 0) m, the **Square** at the origin and the **Rod** at (2, 0) m, each 6 kg, each with a torque "twist" of 1 N m. The scene stops at 2 s.

**Look.**

*t = 1.* The spins read 1.333, 1 and 2 rad/s; the angles 0.6660, 0.4995 and 0.999 rad, each a little behind the calculator's ½ α t² by Euler's ½ α t dt.

*t = 2.* The spins read 2.667, 2 and 4 rad/s, and the Inspector gives each the same angular momentum, 2 kg m²/s. The rod has turned 4 rad, the square 2 rad.

**What it shows.** The moment of inertia is the rotational mass, and it depends on the shape: the same mass farther from the axis resists turning more. The square's corners put mass farther out than the disc's rim, and the rod's mass lies along one line only.

**Try.** Make the disc's radius 0.2 m before running: I falls to 0.12 kg m² and it spins at 16.7 rad/s after 2 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
for name, x, shape in (
    ("Disc", "-2", shapes.Disc(decimal("0.5", METRE))),
    ("Square", "0", shapes.Box(decimal("1", METRE), decimal("1", METRE))),
    ("Rod", "2", shapes.Box(decimal("1", METRE), 0.0 * METRE)),
):
    body = scene.add_rigid_body(
        name,
        x=Vector2(decimal(x, METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("6", KILOGRAM),
        shape=shape,
    )
    scene.set_torque(body.id, "twist", decimal("1", NEWTON_METRE))
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 19 (rotating rigid bodies, moment of inertia, rotational kinetic energy); Lecture 20 (angular momentum, torques, conservation of angular momentum).
