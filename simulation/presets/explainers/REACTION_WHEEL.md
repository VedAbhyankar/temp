**The question.** A satellite floats in space with nothing to push against, and its camera points the wrong way. It carries no fuel for turning. Can it turn itself a quarter turn, and stop there?

**The calculator's answer.** It can, by spinning a wheel inside it. A motor between the satellite and the wheel pushes on both: whatever torque it gives the wheel, it gives the satellite the opposite one, since the motor's pushes on the two come in equal and opposite pairs. The satellite is a 750 kg box 2 m by 2 m, with I = m (w² + h²)/12 = 750 × 8 / 12 = 500 kg m². The wheel is a 16 kg disc of radius 0.25 m, with I = ½ m r² = ½ × 16 × 0.0625 = 0.5 kg m². The motor gives the wheel +0.5 N m, an angular acceleration of 0.5 / 0.5 = 1 rad/s², and the satellite −0.5 N m, −0.5 / 500 = −0.001 rad/s². After 56 s the wheel turns at 56 rad/s, and the satellite at −0.056 rad/s, having turned ½ × 0.001 × 56² = 1.568 rad, 89.84°. The angular momenta, 0.5 × 56 = +28 kg m²/s and 500 × (−0.056) = −28 kg m²/s, sum to zero, as they did at rest.

**In the scene.** A flat scene with no field, stepped every 0.01 s by velocity Verlet. The Satellite and the Wheel share the centre (0, 0) m and start at rest; neither moves its centre. The motor is two named torques, +0.5 N m on the Wheel and −0.5 N m on the Satellite, set as a pair by hand: the scene holds torques by name, and a torque between two bodies is the two named torques of its pair. The scene stops at 56 s.

**Look.**

t = 0. The Inspector reads both bodies at rest; the system's angular momentum is 0 kg m²/s.

t = 56. The Wheel reads angle 1568 rad and spin 56 rad/s, its angular momentum 28 kg m²/s. The Satellite reads angle −1.568 rad and spin −0.056 rad/s, its angular momentum −28 kg m²/s; each beside its calculator's angle and spin, in agreement. The system's angular momentum reads −4.5 × 10⁻¹² ± 8.1 × 10⁻¹² kg m²/s: zero within its range, and the Laws table reads angular momentum kept. The kinetic energy reads 784.784 J, ½ × 0.5 × 56² = 784 J in the wheel and ½ × 500 × 0.056² = 0.784 J in the satellite: the motor's work, and the Laws table reads energy changes, as the environment allows.

**What it shows.** A body left alone keeps its angular momentum; two parts of it can still turn opposite ways, their total held at zero. The heavy part turns slowly and the light part fast, in the ratio of their moments of inertia, 1000 to 1: the rotational twin of two skaters who push apart (Tier 2). At 56 s the satellite has turned 89.84° but is still turning, at −0.056 rad/s: the run ends there with it still moving. To stop it the motor brakes the wheel, the same 0.5 N m reversed, and that pushes the satellite the other way, slowing it as the wheel slows. Their total angular momentum stays zero, so the satellite stops only when the wheel does, after another 56 s, and keeps turning all the while: run on with the two torques reversed at 56 s and stopped at 112 s, the scene reads the satellite at −3.136 rad, 179.68°, and both spins zero within their ranges, ± 1.7 × 10⁻¹⁴ and ± 1.5 × 10⁻¹¹ rad/s. Braking doubles the turn. To stop at a quarter turn the motor spins up for t and brakes for t, the satellite turning ½ × 0.001 × t² in each: 2 × ½ × 0.001 t² = π/2 gives t = √(1570.8) = 39.63 s. Real satellites point their telescopes this way.

**Try.** End the satellite's torque before the run: set its motor to None. The wheel spins up the same, the satellite stays still, and the system's angular momentum climbs to 28 kg m²/s: a torque with no reaction, which no motor makes. Or give the wheel twice the mass: it turns half as fast, and the satellite turns as far. Or, at 56 s, set the Wheel's motor to −0.5 N m and the Satellite's to +0.5 N m and run to 112 s: the braking above.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
centre = Vector2(0.0 * METRE, 0.0 * METRE)
at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
satellite = scene.add_rigid_body(
    "Satellite",
    x=centre,
    v=at_rest,
    mass=decimal("750", KILOGRAM),
    shape=shapes.Box(decimal("2", METRE), decimal("2", METRE)),
)
wheel = scene.add_rigid_body(
    "Wheel",
    x=centre,
    v=at_rest,
    mass=decimal("16", KILOGRAM),
    shape=shapes.Disc(decimal("0.25", METRE)),
)
scene.set_torque(wheel.id, "motor", decimal("0.5", NEWTON_METRE))
scene.set_torque(satellite.id, "motor", decimal("-0.5", NEWTON_METRE))
scene.stop_at_time(decimal("56", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 20, "Angular Momentum - Torques - Conservation of Angular Momentum - Spinning Neutron Stars - Stellar Collapse".
