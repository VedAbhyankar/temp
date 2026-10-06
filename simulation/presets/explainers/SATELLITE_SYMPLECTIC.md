### The question

The satellite of the Verlet preset, stepped every 60 s by symplectic Euler: velocity first, then position. Does it keep its orbit?

### The calculator's answer

The circle is the same: 7136.57 km, 7473.4 m/s, a period of 6000 s and an energy of −27.926 GJ. Symplectic Euler is first order, so its orbit is distorted by an amount in proportion to the step; it is also symplectic, so the distortion does not grow: the energy oscillates within each turn and comes back. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from a run at half the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

### In the scene

As "A satellite under velocity Verlet", under symplectic Euler: the Earth at the origin, the Satellite, 1000 kg, at (7136.57 km, 0) moving at (0, 7473.4) m/s, stepped every 60 s, stopping at 18 000 s.

### Look

From t = 0 to 6000 s, the orbit is an oval, its distance from the Earth swinging between 6926 km and 7375 km, 3% either way. The system's energy rises by up to 0.40% within the turn and comes back.

At t = 6000, 12 000 and 18 000 s, the energy at the end of each orbit reads −27.926 GJ, as at the start: no drift. The satellite is then 7139 km, 7142 km and 7144 km from the Earth.

At t = 18 000 s, the system's energy, −27.926 GJ ± 1.6 GJ, agrees with its start.

### What it shows

The difference between symplectic Euler and forward Euler is the order of two lines of code, and it is the difference between an orbit kept and an orbit lost. Symplectic Euler's energy error is bounded however long it runs; its size is set by the step.

### Try

Halve the step to 30 s: the oval's swing halves, to between 7028 km and 7252 km.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("60", SECOND))
scene.set_integrator("symplectic euler")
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

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
