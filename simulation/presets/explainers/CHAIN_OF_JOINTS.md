### The question

Five 0.2 kg discs hang one below another from a pin, each held to the one above by a rigid joint 0.2 m long. What does each joint carry?

### The calculator's answer

Each joint holds up every link below it. The top joint carries all five, 5 × 0.2 kg × 9.82022 m/s² = 9.82022 N; the next 7.85618 N, then 5.89213, 3.92809 and 1.96404 N. The pull grows by 2 dh / R ≈ 2e-7 of itself over the chain's 1 m, so the figures hold to the sixth digit.

### In the scene

A flat scene on the Earth, stepped every 1 ms. Link 1 to Link 5, discs of radius 0.04 m, at (0, −0.2), (0, −0.4), down to (0, −1) m, at rest. Joint 1 holds Link 1 0.2 m below the fixed point (0, 0); Joint n holds Link n 0.2 m below Link n − 1, anchor to anchor at their centres. Projection moves the links back onto their joints after each step (A8.7). The scene stops at 0.5 s.

### Look

At t = 0.25 s, the Constraints page reads each joint's force on its lower link: 9.82023, 7.85618, 5.89214, 3.92809 and 1.96405 N, each joint's violation 0. Link 5 stands at (0, −1 ± 5.2e-5) m, its calculator held at rest (A8.19).

At t = 0.5 s, the same forces, to the last digit shown: a joint's force is its impulse over the step, carried into the next step and taken back out before the solve (A8.10), so a chain at rest reads its tensions from the second step on.

### What it shows

A rigid joint carries whatever force keeps its length, here the weight below it. The tension's ladder of values, n m g down the chain, is the hanging chain's statics read from a dynamics solver. The links pass through one another where their joints hold them, as a rigid chain's links would (A8.15).

### Try

Give Link 5 a sideways shove of 0.5 m/s: the chain swings, each joint's force rising above its weight share by the centripetal pull, and the ranges grow as the links turn (docs/notes/tier_notes/tier8.md, "Why the joints' ranges grew").

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
above, above_place = None, None
for n in range(1, 6):
    place = Vector2(0.0 * METRE, decimal(f"-{2 * n}", METRE) * decimal("0.1", DIMENSIONLESS))
    link = scene.add_rigid_body(
        f"Link {n}",
        x=place,
        v=STILL,
        mass=decimal("0.2", KILOGRAM),
        shape=shapes.Disc(decimal("0.04", METRE)),
    )
    if above is None:
        scene.add_distance_joint(
            "Joint 1", link.id, place, anchor_second=Vector2(0.0 * METRE, 0.0 * METRE)
        )
    else:
        scene.add_distance_joint(f"Joint {n}", link.id, place, above.id, above_place)
    above, above_place = link, place
scene.set_position_correction("projection")
scene.stop_at_time(decimal("0.5", SECOND))
```
