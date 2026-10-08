**The question.** A 20 kg disc and a 2.5 kg dumbbell each take a torque of 1 N m for 2 s. Which turns faster? And if the dumbbell's rod is halved?

**The calculator's answer.** What resists a torque is the moment of inertia, I = Σ m r², each lump's mass times the square of its distance from the axis. The disc, 20 kg of radius 0.5 m, has I = ½ m r² = ½ × 20 × 0.25 = 2.5 kg m². The dumbbell 2 m long has its 2.5 kg in two lumps of 1.25 kg, each 1 m from its centre: I = 2 × 1.25 × 1² = 2.5 kg m², the disc's, with an eighth of its mass. So each turns at α = τ / I = 0.4 rad/s², and after 2 s at 0.8 rad/s, through ½ × 0.4 × 2² = 0.8 rad. The dumbbell 1 m long has its lumps 0.5 m out: I = 2 × 1.25 × 0.25 = 0.625 kg m², a quarter, so it turns four times as fast, 1.6 rad/s², reaching 3.2 rad/s through 3.2 rad. Each gains the same angular momentum, τ t = 2 kg m²/s.

**In the scene.** A flat scene with no field, stepped every 0.01 s by velocity Verlet. The Disc of 20 kg sits at (−3, 0) m, the Dumbbell of 2.5 kg, 2 m long at (0, 0) m and the Dumbbell of 2.5 kg, 1 m long at (3, 0) m, all at rest. Each has a named torque "motor" of 1 N m. The scene stops at 2 s.

**Look.**

t = 1. The disc and the long dumbbell each read angle 0.2 rad and spin 0.4 rad/s; the short dumbbell reads 0.8 rad and 1.6 rad/s. All three read angular momentum 1 kg m²/s.

t = 2. The disc and the long dumbbell read angle 0.8 rad and spin 0.8 rad/s; the short dumbbell reads 3.2 rad and 3.2 rad/s. Each reads angular momentum 2 kg m²/s, and each agrees with its calculator. The kinetic energy reads 4.8 J: ½ × 2.5 × 0.8² = 0.8 J for each of the first two, and ½ × 0.625 × 3.2² = 3.2 J for the short dumbbell. Equal torques for equal times give equal angular momenta, and the body with the least I takes the most energy.

**What it shows.** The rotational mass of a body depends on where its matter lies: the same 2.5 kg resists a torque four times as much spread to 1 m as gathered at 0.5 m, since each lump counts by the square of its distance. A disc eight times as heavy, its mass near the axis, resists no more than the long dumbbell. A skater pulls her arms in to spin faster for the same reason: her angular momentum I ω is kept, and her I shrinks.

**Try.** Give the short dumbbell a mass of 10 kg: its I becomes 2.5 kg m², and it keeps step with the other two. Or set the disc's radius to 0.25 m: its I falls to 0.625 kg m², and it keeps step with the short dumbbell.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
for name, along, mass, shape in (
    ("Disc of 20 kg", "-3", "20", shapes.Disc(decimal("0.5", METRE))),
    ("Dumbbell of 2.5 kg, 2 m long", "0", "2.5", shapes.Dumbbell(decimal("2", METRE))),
    ("Dumbbell of 2.5 kg, 1 m long", "3", "2.5", shapes.Dumbbell(decimal("1", METRE))),
):
    body = scene.add_rigid_body(
        name,
        x=Vector2(decimal(along, METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal(mass, KILOGRAM),
        shape=shape,
    )
    scene.set_torque(body.id, "motor", decimal("1", NEWTON_METRE))
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 19, "Rotating Rigid Bodies - Moment of Inertia - Parallel Axis and Perpendicular Axis Theorem - Rotational Kinetic Energy - Fly Wheels - Neutron Stars - Pulsars".
