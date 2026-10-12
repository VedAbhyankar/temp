### The question

The skaters of the preset before this one, 50 kg and 100 kg, push apart with 200 N for half a second. This time Newton's third law is switched off: the light skater pushes the heavy one, and nothing pushes back. Where does each go, and what becomes of their total momentum?

### The calculator's answer

With the law on, the push has two ends: (200, 0) N on the heavy skater and (−200, 0) N on the light one, and the pair's momentum stays at zero. With the law off, the push acts on its first body alone. The heavy skater's acceleration is a = F / m = 200 / 100 = 2 m/s², so after 0.5 s it moves at v = a t = 1 m/s and has gone ½ a t² = 0.25 m. The light skater feels nothing and stays at the origin. The pair's momentum, p = m₁ v₁ + m₂ v₂, starts at zero and ends at 100 × 1 = 100 kg m/s: the push's impulse, F Δt = 200 × 0.5 = 100 N s, on one body with no reaction to cancel it. From 0.5 s the heavy skater glides on at 1 m/s and reaches 1.25 + 1 × 1.5 = 2.75 m at 2 s.

### In the scene

A flat scene seen from above, stepped every 0.25 ms, with no field. The Light skater, 50 kg, starts at rest at (0, 0) m and the Heavy skater, 100 kg, at rest at (1, 0) m. The scene turns the third law off before the run (`set_third_law(False)`, A2.19). The push is set as a pair, as in the preset before, and its end is scheduled at 0.5 s; the bent law makes no reaction, so the light skater's "push" is never set. A watch asks when the heavy skater reaches v_x = 0.5 m/s. The scene stops at 2 s.

### Look

At t = 0 s, the heavy skater's push reads (200, 0) N. The light skater has no force at all. The Laws table already says why it promises no momentum: the third law is off, a push between two bodies acts on the first alone, and the two bodies' total momentum changes by its impulse.

At t = 0.25 s, the watch answers: the heavy skater reaches 0.5 m/s, validated. The momentum's verdict turned from "kept" to "changes, as the environment allows" in the first step, at 0.25 ms.

At t = 0.5 s, the push ends. The heavy skater is at (1.24987 ± 0.00013, 0) m against the calculator's 1.25 m, moving at (1, 0) m/s. The light skater has not moved. The system's momentum reads (100 ± 5.6 × 10⁻¹², 0) kg m/s and its kinetic energy 50 J, ½ × 100 × 1².

At t = 2 s, the heavy skater is at (2.74987 ± 0.00013, 0) m against 2.75 m; the momentum still reads 100 kg m/s. The scene stops.

### What it shows

Take the reaction away and two bodies alone on the ice can give themselves momentum from nothing. In our universe the 100 kg m/s the heavy skater carries off is matched by −100 kg m/s on the light one, and the pair's total stays at zero; that cancellation is the whole of momentum's conservation for two bodies (Tier 4). The step's check holds the bent law to its own word: a reaction found on the second body fails the step (A2.19).

### Try

Untick "third law" in the toolbar of the preset before this one, Skaters push apart, and run it: it becomes this scene. Tick it again after a Reset and the light skater leaves at −2 m/s once more.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.00025", SECOND))
light = scene.add_body(
    "Light skater",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("50", KILOGRAM),
)
heavy = scene.add_body(
    "Heavy skater",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("100", KILOGRAM),
)
scene.set_third_law(False)
scene.set_force_pair(heavy.id, light.id, "push", Vector2(decimal("200", NEWTON), 0.0 * NEWTON))
scene.schedule_force_pair(heavy.id, light.id, decimal("0.5", SECOND), "push", None)
scene.watch_velocity(heavy.id, decimal("0.5", METRE_PER_SECOND), axis=0)
scene.stop_at_time(decimal("2", SECOND))
```

### Sources

Newton, Principia (1687), Law III ("To every Action there is always opposed an equal Reaction", Motte's translation, 1729), and Corollary III, the quantity of motion kept by bodies acting on one another; MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws".
