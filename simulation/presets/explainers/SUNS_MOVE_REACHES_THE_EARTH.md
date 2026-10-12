### The question

Push the Sun sideways. Newton's pull acts at once, so the Earth's pull would turn in the same instant: a signal across 1.496 × 10¹¹ m at infinite speed, which relativity forbids. If the pull's change travels at c instead, when does the Earth learn that the Sun has moved, and by how much does its motion change?

### The calculator's answer

News at c crosses one astronomical unit, 149 597 870 700 m (exact, IAU 2012 resolution B2), in d/c = 499.004784 s. The Sun is pushed along y at 10⁴ m/s² for 50 s and back for 50 s: it moves 2.5 × 10⁷ m and stops, its speed at most 5 × 10⁵ m/s, 1.67 × 10⁻³ c. The Earth, at rest at one astronomical unit along x, falls toward the Sun at g = G M/d² = 5.93008 × 10⁻³ m/s² (G M = 1.32712440041 × 10²⁰ m³/s², DE440). Until 499.005 s the pull points at the Sun's old place, and the Earth's sideways velocity stays exactly zero. Once the news of the whole move has passed, after 599 s, the pull leans toward the new place by 2.5 × 10⁷/1.496 × 10¹¹ = 1.6711 × 10⁻⁴ rad, a sideways pull of g × 1.6711 × 10⁻⁴ = 9.910 × 10⁻⁷ m/s². The Earth then gains sideways speed at that rate, 499 s behind Newton's Earth, and lags it by 9.910 × 10⁻⁷ m/s² × 499 s = 4.95 × 10⁻⁴ m/s.

### In the scene

A relativistic scene in a plane, stepped every 5 s, with gravity at light's speed (`scene.set_gravity_at_light_speed(True)`, A13.30): before each step every body with a mass is pulled by every other toward its retarded place, the moment t_r with c (t − t_r) = |x − x_s(t_r)|, found by bisection as a proven range, and the step carries the pull along its exact closed form (A13.7). Newton's gravitation at once is refused in this scene (A13.16). Before the start each body is taken to have stood where it starts. The Sun's push is a named force, "hand", a what if; the Earth's mass is G M⊕/G. The scene stops at 1500 s. Its twin, [The Sun moved: Newton's Earth hears it at once](preset:SUNS_MOVE_FELT_AT_ONCE), runs the same bodies with Newton's pull.

### Look

At t = 100 s. The Sun stands at y = 2.5 × 10⁷ m, at rest again. The Earth moves at −0.593008 m/s along x and 0 along y, exactly: its pull still points at the origin.

At t = 495 s. The Earth's sideways velocity is still 0, its range holding zero alone; Newton's Earth already moves sideways at 4.36 × 10⁻⁴ m/s.

At t = 505 s. The first news has arrived: the Earth's sideways velocity is 9.8 × 10⁻¹⁰ m/s, from the Sun's first second of motion.

At t = 600 s. 4.806 × 10⁻⁵ m/s sideways: the news of the whole move has passed, and from here the sideways pull is the constant 9.91 × 10⁻⁷ m/s².

At t = 1500 s. The Earth moves sideways at 9.400 × 10⁻⁴ m/s (range 9.352 to 9.448 × 10⁻⁴), 0.446 m off the x axis; Newton's Earth at 1.432 × 10⁻³ m/s, 1.031 m off. The difference, 4.92 × 10⁻⁴ m/s, is 499 s of the sideways pull, 499 × 9.910 × 10⁻⁷ = 4.945 × 10⁻⁴ m/s, within the two runs' ranges (± 9 × 10⁻⁶ m/s): the news of the move arrives 499 s after the Sun's place changed, so the two pulls differ by that interval's worth of lean. By 1500 s the Earth has fallen about 6.7 km toward the Sun (½ g t²), and the light time from the Sun has fallen by 6.7 km ÷ c = 2.2 × 10⁻⁵ s.

### What it shows

A pull whose change travels at c makes the Earth's motion depend on where the Sun was 499 s ago. For a Sun at rest before and after its move, the pull before the news and the pull after it are both Newton's, toward the old and the new place; general relativity's weak field agrees with both once the news has passed. During the passage of the news, and for a source in steady motion, the two differ: this pull aims at the retarded place and keeps an aberration of order v/c, while general relativity aims a steadily moving source's pull at its present place, extrapolated from the retarded one (Carlip, 2000). In an orbit the aberration leans each body's pull forward along its motion, and the orbit spirals outward; the planets' steady orbits exclude it (the lesson's section on the refusals). While the news travels the two pulls are unequal: the Earth still feels the Sun at its old place while the Sun feels the Earth where it is, so the bodies' momentum goes on changing after 100 s, when the push, whose impulse sums to zero, has ended. This scene holds no field to carry the difference; in Maxwell's and Einstein's theories the field carries it, and the total is kept. Gravity's speed is measured: the waves of GW170817 arrived with its gamma rays to within 3 × 10⁻¹⁵ of c (the evidence rows). Laplace's bound of 1805, c_g ≥ 7 × 10⁶ c for gravitation carried by a streaming fluid, is the other evidence row; his model drags a moving body where this one pulls it forward, by the same F v/c_g.

### Try

Move the Earth to 10 astronomical units and raise the stop to 6000 s: the silence lasts 10 × 499.005 s = 4990 s, and the Earth's sideways velocity stays 0 until then.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("5", SECOND))
scene.set_relativity(True)
scene.set_gravity_at_light_speed(True)
sun = scene.add_body("Sun", Vector2(ZERO, ZERO), STILL, GM_SUN / G)
scene.add_body("Earth", Vector2(ASTRONOMICAL_UNIT, ZERO), STILL, EARTH_GM / G)
push = Vector2(0.0 * NEWTON, sun.mass * decimal("1e4", METRE_PER_SECOND_SQUARED))
scene.set_force(sun.id, "hand", push)
scene.schedule_force(sun.id, decimal("50", SECOND), "hand", -1.0 * push)
scene.schedule_force(sun.id, decimal("100", SECOND), "hand", None)
scene.stop_at_time(decimal("1500", SECOND))
```

### Sources

The astronomical unit: IAU 2012 resolution B2. G M of the Sun: JPL DE440 (the third-law dataset). The speed of gravity: S. Carlip, "Aberration and the speed of gravity", Phys. Lett. A 267, 81 (2000); B. P. Abbott et al., Astrophys. J. Lett. 848, L13 (2017), section 4.1; P.-S. Laplace, Traité de mécanique céleste IV (1805), Livre X, no. 22 (the GRAVITY_SPEED dataset). L. Susskind, Special Relativity and Classical Field Theory, Lecture 1, on signals and causality.
