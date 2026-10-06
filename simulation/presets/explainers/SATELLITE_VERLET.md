**The question.** A 1000 kg satellite circles the Earth 765 km up. Stepped once a minute by velocity Verlet, does it stay on its circle for three orbits?

**The calculator's answer.** A circular orbit of radius r around a mass M has speed v = √(GM/r) and period T = 2π √(r³/GM) (Kepler's third law). With GM = 6.6743 × 10⁻¹¹ × 5.972 × 10²⁴ = 3.986 × 10¹⁴ m³/s² and r = 7136.57 km, v = **7473.4 m/s** and T = **6000 s**. The mechanical energy, ½ m v² − GMm/r = −½ GMm/r, is **−27.926 GJ**. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from a run at half the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

**In the scene.** A flat scene seen from above, stepped every 60 s, under *Velocity Verlet*, with *gravitation between bodies* ticked (`set_gravitation(True)`). The **Earth**, 5.972 × 10²⁴ kg, at rest at the origin, drawn at its radius of 6371 km (the bodies pass through one another, so the radius only draws the Earth's size); the **Satellite**, 1000 kg, at (7136.57 km, 0) moving at (0, 7473.4) m/s. The scene stops at 18 000 s, three periods.

**Look.**

*t = 1500.* A quarter turn: the satellite near (0, 7.137 Mm). Its pull reads 7.83 kN toward the Earth, drawn dashed in the view, and its net force is the pull.

*t = 6000, 12 000, 18 000.* At each full period the satellite is back on the x axis, 7136.57 km out, a little behind its start: Verlet's orbit runs slightly slow, about 1.4° by the third. Over the three orbits the distance from the Earth stays between 7136.6 km and 7150.7 km.

*t = 18 000.* The system's energy reads −27.926 GJ against −27.926 GJ at the start: **kept**, within 4 parts per million at its worst and back to its start each orbit. The momentum, the satellite's 7.47 × 10⁶ kg m/s, is kept.

**What it shows.** A second-order, symplectic integrator keeps an orbit: its energy oscillates slightly within each turn and does not drift from turn to turn. Its error shows as a small lag in phase, which grows with time, while the orbit's size and shape stay.

**Try.** Choose *Forward Euler* or *Symplectic Euler* before running, or load their presets: the same scene, the same step.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("60", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Earth",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("5.972e24", KILOGRAM),
    radius=decimal("6371000", METRE),
)
scene.add_body(
    "Satellite",
    x=Vector2(decimal("7136570", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("7473.4", METRE_PER_SECOND)),
    mass=decimal("1000", KILOGRAM),
)
scene.stop_at_time(decimal("18000", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation); Lecture 14 (escape velocities, bound and unbound orbits, circular orbits); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
