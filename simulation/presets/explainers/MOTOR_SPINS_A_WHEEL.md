**The question.** A motor turns a wheel with a steady torque of 5 N m. The wheel is a disc of 4 kg and radius 0.5 m, at rest. How fast is it turning after 2 s, and through how much has it turned?

**The calculator's answer.** The disc's moment of inertia is ½ m r² = ½ × 4 × 0.25 = **0.5 kg m²**. The torque gives it α = τ / I = 5 / 0.5 = **10 rad/s²**, the rotational twin of a = F / m. After 2 s, ω = α t = **20 rad/s** and θ = ½ α t² = **20 rad**, 3.18 turns. The angular momentum gained is τ t = 10 kg m²/s, the rotational twin of the impulse; the rotational energy, ½ I ω² = **100 J**, is the motor's work, τ θ = 5 × 20.

**In the scene.** Seen from above, stepped every 1 ms. The **Wheel**, at rest at the origin, with a named torque "motor" of 5 N m (`set_torque`). The scene stops at 2 s.

**Look.**

*t = 1.* The spin reads 10 rad/s and the angle 4.995 ± 0.005 rad against the calculator's ½ α t² = 5 rad. Forward Euler turns the wheel each step at the spin the step began with, so it lags the true angle by ½ α t dt = ½ × 10 × 1 × 0.001 = 0.005 rad, and declares exactly that in the range.

*t = 2.* The spin reads 20 rad/s, the angle 19.99 ± 0.01 rad against 20 rad. The angular momentum is 10 kg m²/s, the rotational energy 100 J.

**What it shows.** Torque is to turning what force is to moving: α = τ / I as a = F / m, and the moment of inertia plays the mass. Forward Euler's error in the angle is the same ½ α t dt it makes in a position, and is declared the same way.

**Try.** Choose *Velocity Verlet* in the toolbar before running: the angle at 2 s reads 20 rad, its range rounding alone.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
wheel = scene.add_rigid_body(
    "Wheel",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("4", KILOGRAM),
    shape=shapes.Disc(decimal("0.5", METRE)),
)
scene.set_torque(wheel.id, "motor", decimal("5", NEWTON_METRE))
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 19 (rotating rigid bodies, moment of inertia, rotational kinetic energy); Lecture 20 (angular momentum, torques, conservation of angular momentum).
