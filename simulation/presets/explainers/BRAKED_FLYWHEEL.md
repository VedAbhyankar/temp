**The question.** A flywheel of 20 kg and radius 0.3 m turns at 50 rad/s. A brake presses on it with a torque of 9 N m against the spin. When does it stop, and how far does it turn first?

**The calculator's answer.** I = ½ × 20 × 0.09 = **0.9 kg m²**, so the brake gives α = −9 / 0.9 = **−10 rad/s²**. The spin falls as ω = 50 − 10t and is zero at **5 s**. Through those 5 s the flywheel turns ½ × 50 × 5 = 125 rad, nearly 20 turns. At 4.5 s, where the scene stops, ω = **5 rad/s** and θ = 50 × 4.5 − 5 × 4.5² = **123.75 rad**. Its rotational energy falls from ½ × 0.9 × 2500 = 1125 J to 11.25 J: the brake's work, −9 × 123.75 = −1113.75 J.

**In the scene.** Seen from above, stepped every 1 ms. The **Flywheel**, spinning at 50 rad/s, with a named torque "brake" of −9 N m. The scene stops at 4.5 s.

**Look.**

*t = 2.* The spin reads 30 rad/s; the angle 80.01 rad against the calculator's 80 rad, Euler's lead of ½ |α| t dt = 0.01 rad declared in its range.

*t = 4.5.* The spin reads 5 rad/s, the angle 123.773 ± 0.023 rad against 123.75 rad, the angular momentum 4.5 kg m²/s and the rotational energy 11.25 J.

**What it shows.** A torque against the spin slows it at a steady rate; the time to stop is I ω / τ, the angular momentum over the torque, as a braking car's is p / F.

**Try.** Make the brake −18 N m: the flywheel stops in 2.5 s, after 62.5 rad.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
flywheel = scene.add_rigid_body(
    "Flywheel",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("20", KILOGRAM),
    shape=shapes.Disc(decimal("0.3", METRE)),
    omega=decimal("50", RADIAN_PER_SECOND),
)
scene.set_torque(flywheel.id, "brake", decimal("-9", NEWTON_METRE))
scene.stop_at_time(decimal("4.5", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 19 (rotating rigid bodies, moment of inertia, rotational kinetic energy); Lecture 20 (angular momentum, torques, conservation of angular momentum).
