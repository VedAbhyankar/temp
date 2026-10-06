**The question.** How fast must a probe leave the Earth's surface never to come back? And how high does a slower one rise?

**The calculator's answer.** A probe escapes if its kinetic energy is at least the depth of the Earth's potential well: ½ v² ≥ GM/R, so v_esc = √(2GM/R) = √(2 × 3.986 × 10¹⁴ / 6.371 × 10⁶) = **11 186 m/s**. Thrown at exactly that speed it slows forever, its speed reaching zero only at infinity: at every distance r its speed is the escape speed there, √(2GM/r). A probe at 10 000 m/s has ½v² − GM/R = −GM/r_max: it rises to r_max = GM / (GM/R − ½v²) = **31 726 km** from the centre and falls back. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from a run at half the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

**In the scene.** A flat scene, stepped every 10 s, under *Velocity Verlet*, with gravitation. The **Earth** at the origin, drawn at its radius of 6371 km; the **Fast probe**, 1000 kg, at (0, 6371 km) moving straight up at 11 185.978 m/s; the **Slow probe**, 1000 kg, at (0, −6371 km) moving straight down, away from the Earth on its side, at 10 000 m/s. A watch on the slow probe's velocity stops the scene when it is at rest.

**Look.**

*t = 9540.* The slow probe stops, 31 720 km from the Earth's centre: the top of its climb, which the watch answers within a step. The fast probe is then 56 088 km out, moving at 3769 m/s; the escape speed at that distance is √(2GM/r) = 3770 m/s. It has exactly enough to keep going.

*Throughout.* The system's energy is kept to 5 parts in 10⁴, the error coming from the first steps near the surface, where the pull changes fastest.

**What it shows.** Escape is a matter of energy: a body escapes when its total energy, kinetic plus potential, is zero or more. The escape speed falls with distance as 1/√r, and a body launched at it rides that curve down forever.

**Try.** Give the slow probe 11 000 m/s: it rises to about 193 000 km from the Earth's centre before it turns back.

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
scene.add_body(
    "Fast probe",
    x=Vector2(0.0 * METRE, decimal("6371000", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("11185.978", METRE_PER_SECOND)),
    mass=decimal("1000", KILOGRAM),
)
slow = scene.add_body(
    "Slow probe",
    x=Vector2(0.0 * METRE, decimal("-6371000", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("-10000", METRE_PER_SECOND)),
    mass=decimal("1000", KILOGRAM),
)
scene.stop_when(scene.watch_velocity(slow.id, 0.0 * METRE_PER_SECOND, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation); Lecture 14 (escape velocities, bound and unbound orbits, circular orbits); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
