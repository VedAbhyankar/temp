**The question.** A satellite in a low circular orbit fires its engine forward for 100 s. Where does the new orbit take it?

**The calculator's answer.** 23 kN for 100 s on 1000 kg is an impulse of 2.3 × 10⁶ N s, a change of speed of **2300 m/s**: from the circular 7473 m/s to 9773 m/s. Treated as instant, the burn puts the satellite on an ellipse with its perigee at the burn, 7136.57 km, and the energy ½ v² − GM/r sets the semi-major axis: a = 1/(2/r − v²/GM) = 24 629 km. The apogee is 2a − r = **42 121 km**, about the geostationary radius, reached after half the ellipse's period, **19 233 s**. A Hohmann transfer to geostationary orbit begins with this burn. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from a run at half the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

**In the scene.** Stepped every 10 s, under *Velocity Verlet*, with gravitation. The **Earth** at the origin, drawn at its radius of 6371 km; the **Satellite**, 1000 kg, at (7136.57 km, 0) moving at (0, 7473.4) m/s, with an "engine" force of (0, 23 000) N that ends at 100 s. A watch asks when the satellite crosses y = 0 again; it stops the scene.

**Look.**

*t = 100.* The engine stops. The satellite moves at 9760 m/s, (−780.1, 9728.3) m/s, short of 7473.4 + 2300 m/s: the pull took some back as it climbed 13 km, and the engine pushed along a fixed direction while the satellite turned. The system's momentum has grown by 2.3 × 10⁶ kg m/s, the engine's impulse. The energy has grown by 19.8 GJ, the work the engine did; it is no longer kept, and the Readings say so.

*t = 18 580.* The satellite crosses y = 0 on the far side, at its apogee: 41 894 km out, moving at 1666 m/s. That is 0.5% short of the instant burn's 42 121 km: the real burn took 100 s, and the satellite turned about 7° while the engine pushed in a fixed direction.

**What it shows.** Thrust changes the orbit's energy and so its size: a forward burn at perigee raises the apogee on the far side. At apogee the satellite moves at 1666 m/s, slower than the 3085 m/s a circular orbit there needs; a second burn would circularise it.

**Try.** Make the engine 11 500 N for 100 s: half the change of speed, 1150 m/s, and an apogee near 14 200 km.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("10", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Earth",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("5.972e24", KILOGRAM),
    radius=decimal("6371000", METRE),
)
satellite = scene.add_body(
    "Satellite",
    x=Vector2(decimal("7136570", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("7473.4", METRE_PER_SECOND)),
    mass=decimal("1000", KILOGRAM),
)
scene.set_force(satellite.id, "engine", Vector2(0.0 * NEWTON, decimal("23000", NEWTON)))
scene.schedule_force(satellite.id, decimal("100", SECOND), "engine", None)
scene.stop_when(scene.watch_position(satellite.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation); Lecture 22 (Kepler's laws, elliptical orbits, change of orbits); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
