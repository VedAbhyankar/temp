**The question.** Tier 7 could not keep three boxes stacked; Tier 8's memory keeps them for a second. Does it keep ten?

**The calculator's answer.** Ten 1 kg boxes 0.2 m tall rest on a floor: the bottom contact carries 98.2022 N, each one above 9.82022 N less, the top 9.82022 N. With a memory each step starts from the step before's impulses, and the passes need only take up the change.

**In the scene.** A flat scene on the Earth, stepped every 1 ms, e = 0, warm starting on, 30 passes a step. The Floor, a static box whose top is y = 0; Box 1 to Box 10, 1 kg, 0.4 m by 0.2 m, at heights 0.1, 0.3, ... 1.9 m, at rest. The scene stops at 0.03 s.

**Look.**

*t = 0.001.* The first step has no memory, and the pull acts before any contact force is found: Box 10 moves at −0.0078 ± 0.0078 m/s, Box 1 at −0.00105 ± 0.001 m/s.

*t = 0.01.* Box 10 at 1.89998 ± 0.00036 m, Box 1 at 0.0999968 ± 4.6e-5 m: the boxes rest within a few micrometres, and the ranges have grown from the first steps.

*t = 0.02.* Box 10 at 1.89997 ± 0.00065 m, its velocity −0.00016 ± 0.012 m/s.

*t = 0.03.* Box 10 at 1.89997 ± 0.00089 m, its velocity ± 0.013 m/s. Later, at 0.052 s, the ranges have grown past any bound on the rows' turn within the step, and the step refuses (A8.8).

**What it shows.** The nominal stack rests: ten boxes sink 30 micrometres at the top. The declared ranges give out. In the first steps the passes, started from zero, leave a remainder each step, and the force each step carries is known only to that remainder of two steps (A8.10); through ten boxes the remainders feed one another, and the ranges grow with every step. Thirty passes put the refusal off from 0.014 s, with ten passes, to 0.052 s. A stack of ten needs the ranges proven by a bound on the whole island (the plan's question 5, the Mathias and Pang bound) before it can rest for a second with its ranges held.

**Try.** Set the passes to 10, the default: the step refuses at 0.014 s. Take away Box 4 to Box 10: the three-box stack of STACK_RESTS rests for a second.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
scene.set_solver("tier 8")
scene.set_warm_starting(True)
scene.set_iterations(30)
scene.add_static_body(
    "Floor",
    x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
)
for n in range(1, 11):
    scene.add_rigid_body(
        f"Box {n}",
        x=Vector2(0.0 * METRE, decimal(f"{2 * n - 1}", METRE) * decimal("0.1", DIMENSIONLESS)),
        v=STILL,
        mass=decimal("1", KILOGRAM),
        shape=shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
    )
scene.stop_at_time(decimal("0.03", SECOND))
```
