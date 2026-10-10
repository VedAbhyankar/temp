**The question.** Run Tier 8's solver on the same three boxes with warm starting off. Is it Tier 7's failure again?

**The calculator's answer.** With no memory, no friction and ten passes, Tier 8's contact makes Tier 7's operations in Tier 7's order (A7.5 is its limit μ = 0). Each step's passes from zero meet about four fifths of each weight, the rest is made up by sinking, and the first corner of each pair, solved first, takes less than the second, so the boxes turn.

**In the scene.** A flat scene on the Earth, stepped every 1 ms, e = 0, no friction. A static **Floor**, 4 m by 1 m, its top at 0; **Box 1**, **Box 2** and **Box 3**, each 1 kg, 0.4 m by 0.2 m, at heights 0.1, 0.3 and 0.5 m, each resting on the one below. Tier 8's solver, ten passes a step, warm starting off. The scene stops at 0.2 s.

**Look.**

*t = 0.001.* Box 3 at (0, 0.5 ± 2.4e-5) m, velocity (0, −0.00208264 ± 0.011) m/s.

*t = 0.1.* Box 3 at (−1.3e-5 ± 0.00028, 0.499751 ± 0.0046) m, sinking at 0.0025742 m/s.

*t = 0.2.* Box 3 at (−9.4e-5 ± 0.0024, 0.499494 ± 0.0098) m: 0.506 mm down, Tier 7's figure, its range ±9.8 mm.

**What it shows.** The memory is what rests the stack (STACK_RESTS): the same solver, the same passes, the same boxes, and without the impulses of the step before the stack sinks half a millimetre in 0.2 s.

**Try.** Set the passes to 100 and read the sinking at 0.2 s: Gauss–Seidel gains a fixed share of the remainder a pass, so more passes close more of each weight and cost a pass each.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
scene.set_solver("tier 8")
scene.set_warm_starting(False)
scene.add_static_body(
    "Floor",
    x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
)
for name, height in (("Box 1", "0.1"), ("Box 2", "0.3"), ("Box 3", "0.5")):
    scene.add_rigid_body(
        name,
        x=Vector2(0.0 * METRE, decimal(height, METRE)),
        v=STILL,
        mass=decimal("1", KILOGRAM),
        shape=shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
    )
scene.stop_at_time(decimal("0.2", SECOND))
```
