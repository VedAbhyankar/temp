**The question.** Tier 7's three boxes sank 0.506 mm in 0.2 s and refused at 0.232 s. Each step solved their contacts from zero, and ten passes fell short of the weights. Start each step from the impulses of the step before. Do they rest?

**The calculator's answer.** At rest, each corner of the floor carries half of three weights, 3 m g dt / 2 = 0.0147303 N s a step, each of Box 1's top corners 0.0098202 N s and each of Box 2's 0.0049101 N s, with g = 9.82022 m/s² and dt = 1 ms. Those impulses are the same every step. Once found, a memory keeps them, and the boxes rest.

**In the scene.** A flat scene on the Earth, stepped every 1 ms, e = 0, no friction. A static **Floor**, 4 m by 1 m, its top at 0; **Box 1**, **Box 2** and **Box 3**, each 1 kg, 0.4 m by 0.2 m, at heights 0.1, 0.3 and 0.5 m, each resting on the one below. Tier 8's solver, ten passes a step, warm starting on. The scene stops at 1 s.

**Look.**

*t = 0.001.* Box 3 stands at (0 ± 2.5e-11, 0.5 ± 4.9e-6) m with velocity (0 ± 5.1e-8, −0.00208264 ± 0.0021) m/s. In the first step nothing is remembered: the pull acts alone through the step and the passes from zero leave part of each weight unmet.

*t = 0.2.* Box 3 at (−2.0e-6 ± 1.7e-5, 0.499994 ± 2.6e-5) m, its upward speed −6.2e-9 m/s: at rest, 6 micrometres down, all of it from the first steps.

*t = 1.* Box 3 at (−4.6e-5 ± 0.00049, 0.499994 ± 2.9e-5) m, moving sideways at −8.8e-5 m/s. The height holds. The sideways creep is the frictionless world's: the first step tilted the boxes by micro-radians, each push is then a hair off the vertical, and with nothing to grip, the top box slides on the one below.

**What it shows.** A resting contact's force persists, and warm starting uses the fact (A8.6): `tests/test_tier7_stacking.py` passes, the top box within a hundredth of a millimetre of its place for a second. The declared range, 2.876e-5 m, comes from the first ten steps and two settlings, while the passes have not yet converged and each carried force is known to the residual of two steps (A8.8, A8.10). It lies within the range derived from its terms step by step, 2.875989e-5 m.

**Try.** Give the boxes and the floor a surface with friction, 0.5 and 0.4, and read Box 3's sideways speed at 1 s beside the frictionless −8.8e-5 m/s. Set the passes to 2 and read how many steps the memory takes to bring the stack to rest.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
scene.set_solver("tier 8")
scene.set_warm_starting(True)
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
scene.stop_at_time(decimal("1", SECOND))
```
