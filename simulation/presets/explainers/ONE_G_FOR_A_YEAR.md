### The question

A ship's accelerometer reads 9.82022 m/s², the Earth's pull at the ground, for a year of the Earth's clock. How fast and how far does it go, and how much does its crew age?

### The calculator's answer

A steady proper acceleration α grows the proper velocity in a straight line, u = α t; Newton reads this u as the speed, 1.03372 c after a year. The speed is v = u/√(1 + u²/c²) = 0.718733 c. The distance is (c²/α)(√(1 + (α t/c)²) − 1) = 0.423960 light-years, and the crew's clock reads τ = (c/α) asinh(α t/c) = 0.875495 years.

### In the scene

A relativistic scene in a plane, stepped every quarter of a day. The ship is a body without a mass; in a relativistic scene its given acceleration is its proper acceleration, what its accelerometer shows (A13.27). The Earth is a body at rest. A watch asks when the ship's clock reads half a year. The scene stops at one Julian year, 31 557 600 s.

### Look

At t = 0.5225 years s, the watch fires, validated: the crew's clock reads half a year when the Earth's reads 0.52252 years.

At t = 1 year s, the ship moves at β = 0.718733, γ = 1.43826, at 4.01097 × 10¹⁵ m, 0.42396 light-years. Its clock reads 2.76285 × 10⁷ s, 0.875495 years, 45.5 days behind the Earth's.

### What it shows

A steady push never reaches c. Its closed form is a hyperbola in spacetime, and the step moves along it exactly.

### Try

Raise the stop to 10 years: the ship reaches 0.995 c, 9.08 light-years away, and the crew ages 2.93 years.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(0.25 * DAY)
scene.set_relativity(True)
g = Vector2(decimal("9.82022", METRE_PER_SECOND_SQUARED), 0.0 * METRE_PER_SECOND_SQUARED)
ship = scene.add_object("Ship", Vector2(ZERO, ZERO), STILL, g)
scene.add_object("Earth", Vector2(ZERO, decimal("1e14", METRE)), STILL, NO_ACCELERATION)
scene.watch_proper_time(ship.id, 0.5 * YEAR)
scene.stop_at_time(YEAR)
```

### Sources

W. Rindler, Relativity: Special, General and Cosmological, section 3.8; MIT 8.20, accelerated motion.
