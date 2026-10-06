**The question.** Three 1 kg boxes, 0.4 m by 0.2 m, stand one on another on a floor on the Earth, with e = 0. They should rest there for good. Do they?

**The calculator's answer.** At rest, each contact carries the weight above it: the floor 3 m g, the first box's top 2 m g, the second's m g, with m g = 9.82022 N. In one step of 1 ms each contact must give the impulse that cancels the pull's for the step: 0.02946, 0.01964 and 0.00982 N s, shared equally between its two corners, and every box stays where it is with no spin.

**In the scene.** A flat scene on the Earth, stepped every 1 ms, e = 0. The **Floor**, a static box 4 m wide, its top at y = 0; **Box 1**, **Box 2** and **Box 3** at heights 0.1, 0.3 and 0.5 m, each touching the one below. The scene stops at 0.2 s. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0339 m/s² to a body's acceleration, 0.34% of its pull, at 0.0314 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.001.* The first contact holds the whole stack, six points in one island, *estimated*: several points, solved one after another. The floor's two corners take 0.01151 and 0.01297 N s, the first box's top 0.00726 and 0.00844, the second's 0.00355 and 0.00419: the second corner of each pair takes more, since the passes solve the first corner first and the second one closes what is left. The impulses fall short of the weight's: each box keeps a downward velocity, Box 3 −0.00208 m/s, and each starts to turn, Box 3 at 0.00765 rad/s. Ten passes over a chain of three boxes do not converge, and the next step starts again from nothing.

*t = 0.1.* Box 3 has sunk to 0.4997511 m and tilted 0.71 mrad.

*t = 0.2.* Box 3 has sunk **0.506 mm**, to 0.4994937 m, and tilted **1.207 mrad**; Box 2 has sunk 0.437 mm and Box 1 0.241 mm, each into the one below. The ranges have grown each step, Box 3's height to ±9.8 mm and its angle to ±0.024 rad. A resting contact is solved at every step as a new impact, found a step late, and each step's declared error is added to the last.

**What it shows.** Tier 7's limit, measured. Sequential impulses with no memory between steps let a stack sink 2.5 mm/s and turn, where the true stack rests: the trigger to leave, which `tests/test_tier7_stacking.py` records. Tier 8 keeps each contact's impulse from the step before and starts the next step's passes from it (warm starting, Catto's "Remember the past"), so the passes converge over the steps, and adds friction, which stops the boxes sliding off one another.

**Try.** Run on past 0.2 s: the ranges feed one another, a box's angle range into the lever arms of the next contact and those into its spin, and at step 232, t = 0.232 s, they can no longer place Box 2's outline: the step refuses, naming A7.19. Set the step to 0.5 ms: Box 3 sinks 0.252 mm by 0.2 s, half as far, and the refusal comes at step 889, t = 0.4445 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
scene.add_static_body(
    "Floor",
    x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
)
for name, height in (("Box 1", "0.1"), ("Box 2", "0.3"), ("Box 3", "0.5")):
    scene.add_rigid_body(
        name,
        x=Vector2(0.0 * METRE, decimal(height, METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
    )
scene.stop_at_time(decimal("0.2", SECOND))
```

**Sources.** Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006): "Remember the past" (warm starting) and "Pursue the true impulse"; box2d-lite, src/Arbiter.cpp, Arbiter::Update (the impulses carried between steps).
