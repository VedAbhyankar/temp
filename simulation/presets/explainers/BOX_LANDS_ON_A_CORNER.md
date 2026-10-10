**The question.** A 2 kg box, 0.4 m by 0.2 m, tilted 30°, is dropped onto a floor on the Earth with e = 0.5. It lands on its lowest corner. A blow through the centre of mass would only stop it; this blow lands 0.123 m to the left of the centre. What does it do?

**The calculator's answer.** The lowest corner sits at (−0.1232, −0.1866) m from the centre, 0.3134 m above the floor, which the box falls in 0.2526 s, reaching 2.481 m/s. At the corner the floor pushes up along n = (0, 1). The lever arm of that push is r × n = r_x n_y − r_y n_x = −0.1232 m. The box's moment of inertia is I = m (w² + h²)/12 = 0.0333 kg m², so the push turns the closing speed at the corner by K = 1/m + (r × n)² / I = 0.5 + 0.4554 = 0.9554 per N s, and the impulse that turns the closing speed u into −e u is j = −(1 + e) u / K. It moves the box by j/m upward and turns it by j (r × n)/I: a negative spin, **clockwise**, since the push acts left of the centre.

**In the scene.** A flat scene on the Earth, stepped every 0.2 ms, with e = 0.5. The **Floor**, a static box 4 m wide with its top at y = 0; the **Box**, 2 kg, 0.4 m by 0.2 m, its centre at (0, 0.5) m, tilted 30° counterclockwise, at rest. The scene stops at 0.3 s, before the box's other corner strikes. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0342 m/s² to a body's acceleration, 0.35% of its pull, at 2.48 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.25.* The box falls flat out, its angle 0.523599 rad, its spin 0: a uniform pull acts at the centre of mass and turns nothing.

*t = 0.2528.* The contact: one point, at (−0.123205, −0.0000744) m, the corner. The box meets the floor at 2.48255 m/s; the impulse is **3.89773 N s**, by hand 1.5 × 2.48255 / 0.95538 = 3.8977 N s. The box's velocity becomes (0, −0.533689 ± 0.0015) m/s, by hand −2.48255 + 3.8977/2 = −0.5337 m/s, and its spin **−14.4066 ± 0.011 rad/s**, by hand 3.8977 × (−0.1232)/0.0333 = −14.41 rad/s. The corner's closing speed, −2.48255 m/s before, is +1.24127 m/s after: −e u.

*t = 0.3.* The box tumbles clockwise at −14.4066 rad/s, its angle −0.156392 ± 0.0034 rad; of the 4.45358 J of kinetic energy it carries, 3.45916 J is in its turning, ½ I ω², and 0.99442 J in its fall. The ±0.0034 rad on its angle is the contact's lag: it began up to a step before it was found, and the spin it set would have turned the box by up to 14.4 × 0.0002 = 0.0029 rad in that step.

**What it shows.** Where a body is struck decides what the blow does. The same impulse through the centre would move the box and leave it level; at a corner 0.123 m off the centre it also spins the box at 14.4 rad/s. Tier 4's closed form, which acts along the line between two centres, has no place for this: it needs the point of contact.

**Try.** Set the angle to 0 before running: the box lands flat at 0.2856 s on two corners at once, each takes an impulse of 4.20698 N s, and it leaves at 1.40 m/s without turning, its spin at 0.3 s 7.1 × 10⁻⁷ ± 7.3 × 10⁻⁷ rad/s, zero within its range. Run past 0.3 s: at 0.3058 s the other corner strikes. Each strike is found a step late, which widens the angle by the spin times the step, and the next corner strike magnifies that. Seven contacts are logged, the last at 0.6192 s; at 0.6216 s the box's angle reads 0.0024 ± 8.1 rad, its ranges have outgrown the box, and the step refuses, naming A7.19.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0002", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0.5", DIMENSIONLESS))
scene.add_static_body(
    "Floor",
    x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
)
scene.add_rigid_body(
    "Box",
    x=Vector2(0.0 * METRE, decimal("0.5", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
    shape=shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
    orientation=angles.degrees(decimal("30", DIMENSIONLESS)),
)
scene.stop_at_time(decimal("0.3", SECOND))
```

**Sources.** Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006), the impulse at a contact point; box2d-lite, src/Arbiter.cpp, Arbiter::PreStep (the effective mass at a point); MIT 8.01 Fall 1999 (Lewin), Lecture 20 (angular momentum, torques).
