**The question.** Two thrusters of 1 N each sit at the two ends of a 6 kg plank 2 m long. Fired opposite ways, what does the plank do? Fired the same way?

**The calculator's answer.** A rigid body's motion splits in two: its centre moves under the net force, and it turns about its centre under the net torque about it. Fired opposite ways, the two forces sum to zero, so the centre stays put; their torques about the centre are each r × F = 1 m × 1 N = 1 N m, the same way, so the net torque is 2 N m. A pair of equal and opposite forces on different lines, a couple, turns a body and moves it nowhere. The plank, a thin rod, has I = m L²/12 = 6 × 4 / 12 = 2 kg m², so α = 2 / 2 = 1 rad/s²: after 3 s it turns at 3 rad/s, through ½ × 1 × 3² = 4.5 rad. Fired the same way, the forces sum to 2 N and their torques cancel: the centre speeds up at 2 / 6 = 1/3 m/s², reaching 1 m/s after 3 s, 1.5 m on, and the plank does not turn.

**In the scene.** A flat scene with no field, stepped every 0.01 s by velocity Verlet. Two planks, each a 6 kg box 2 m long with no height, start at rest, one at (0, 2) m and one at (0, −2) m. The scene sets torques and forces by name at a body's centre: the couple enters as its sum, the torque "thrusters" of 2 N m on the upper plank; the thrusters fired the same way enter as their sum, the force "thrusters" of (0, 2) N on the lower plank. The scene stops at 3 s.

**Look.**

t = 1. The plank turned by a couple reads angle 0.5 rad and spin 1 rad/s, its centre at (0, 2) m and at rest. The plank pushed through its centre reads (0, −1.83333) m, moving at (0, 0.333333) m/s, its angle 0.

t = 3. The first plank reads angle 4.5 rad and spin 3 rad/s, its angular momentum 6 kg m²/s, its centre still at (0, 2) m. The second reads (0, −0.5) m, moving at (0, 1) m/s, its angle still 0. The system's momentum reads (0, 6) kg m/s, all of it the second plank's, and its angular momentum 6 kg m²/s, all of it the first plank's spin; the kinetic energy reads 12 J, ½ × 2 × 3² = 9 J of turning and ½ × 6 × 1² = 3 J of moving. Each reading agrees with its calculator.

**What it shows.** Force and torque are separate causes: the net force fixes how the centre moves, and the net torque about the centre fixes how the body turns. A couple has no net force, so the same 2 N m turns the plank about any point; the same two thrusters, turned to push one way, give a net force and no torque. A steering wheel turned with both hands, and a spacecraft's paired attitude jets, are couples.

**Try.** Give the upper plank the force as well as the torque: it turns and moves at once, each part as before, and neither changes the other. Or make the plank twice as long: its I grows fourfold, to 8 kg m², and the couple of 1 N thrusters at its ends, now 4 N m, turns it at half the rate.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
spun = scene.add_rigid_body(
    "Plank turned by a couple",
    x=Vector2(0.0 * METRE, decimal("2", METRE)),
    v=at_rest,
    mass=decimal("6", KILOGRAM),
    shape=shapes.Box(decimal("2", METRE), 0.0 * METRE),
)
pushed = scene.add_rigid_body(
    "Plank pushed through its centre",
    x=Vector2(0.0 * METRE, decimal("-2", METRE)),
    v=at_rest,
    mass=decimal("6", KILOGRAM),
    shape=shapes.Box(decimal("2", METRE), 0.0 * METRE),
)
scene.set_torque(spun.id, "thrusters", decimal("2", NEWTON_METRE))
scene.set_force(pushed.id, "thrusters", Vector2(0.0 * NEWTON, decimal("2", NEWTON)))
scene.stop_at_time(decimal("3", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 19, "Rotating Rigid Bodies - Moment of Inertia - Parallel Axis and Perpendicular Axis Theorem - Rotational Kinetic Energy - Fly Wheels - Neutron Stars - Pulsars", and Lecture 20, "Angular Momentum - Torques - Conservation of Angular Momentum".
