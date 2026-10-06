### The question

A 1 kg block hangs from a spring of 100 N/m in the Earth's pull. It is pulled 0.1 m below the place where it would hang at rest and let go. Tier 8's joint held a block at a fixed distance and could only swing it; here the distance itself gives. How does the block move?

### The calculator's answer

The spring pulls with k times its stretch (Hooke's law, A9.1). At rest the stretch carries the weight: m g / k = 9.82022 / 100 = 0.0982022 m, so the balance sits 0.0982022 m below the spring's unstretched end. About that balance the weight and the spring's extra pull add to −k times the displacement, and Newton's second law gives m x'' = −k x: x(t) = −0.1 cos(10 t) m, with ω₀ = √(k/m) = 10 rad/s and the period 2π/ω₀ = 0.62832 s. The Earth's pull weakens upward by 2 g/R per metre, 3.1 × 10⁻⁶ s⁻², which lengthens the period by 1.5 × 10⁻⁸ of itself; the scene's calculator takes that gradient in (A9.25).

### In the scene

A flat scene, x along and y up, on the Earth, stepped every 1 ms by symplectic Euler, the spec's integrator. The spring's top is fixed at (0, 1) m and its rest length is 1 m, so its unstretched end is at y = 0 and the balance at y = −0.0982022 m. The block starts at rest at y = −0.1982022 m. A watch asks when its upward speed is zero, at each end of a swing. The scene stops at 0.7 s.

### Look

At t = 0.1 s, the block rises through y = −0.151811 ± 0.0005 m at 0.841483 ± 0.005 m/s. The calculator puts it at −0.152232 m and 0.841471 m/s: the run's range holds both. The range is symplectic Euler's declared error, estimated from a run at half the step; the run's distance from the closed form, 0.42 mm, sits inside its half-millimetre range.

At t = 0.289 s, Near the top of the swing: y = −0.00122579 ± 0.0014 m, the block 0.097 m above its balance and slowing.

At t = 0.7 s, a little over one period: y = −0.173262 ± 0.0035 m and v = 0.657016 ± 0.035 m/s, beside the calculator's −0.173592 m and 0.656987 m/s. The two watch events, the tops and bottoms of the swing, land at the closed form's half periods; their windows are proven. Their moments have no closed form in the scene yet; the block's state at every step is held to the oscillator's closed form (A9.25).

### What it shows

A spring makes a clock. Its period, 2π√(m/k), owes nothing to the amplitude and nothing to gravity: the weight moves the balance down by m g / k and changes nothing else. That is why the harmonic oscillator is everywhere: any smooth potential near its minimum is a parabola, ½ k x², and its first correction is a cubic term that this run, along the spring's own line, does not have.

### Try

Switch the integrator to velocity Verlet: the range at 0.7 s shrinks from 3.5 mm to about ten micrometres. Switch it to explicit Euler: the swing grows by (1 + ω² dt²)^(n/2), 5% a second at this step, and the declared range grows with it. Take away the planet: the block swings about y = 0 with the same period.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_integrator("symplectic euler")
scene.set_planet("earth")
block = scene.add_body(
    "Block",
    x=Vector2(0.0 * METRE, decimal("-0.1982022", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.add_spring(
    "Spring",
    block.id,
    decimal("100", STIFFNESS),
    anchor=Vector2(0.0 * METRE, decimal("1", METRE)),
    rest_length=decimal("1", METRE),
)
scene.watch_velocity(block.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_at_time(decimal("0.7", SECOND))
```

### Sources

Robert Hooke, "De Potentia Restitutiva" (1678), "ut tensio, sic vis"; MIT 8.03 (Walter Lewin), Lecture 1 (simple harmonic motion); Kleppner and Kolenkow, "An Introduction to Mechanics", ch. 6.
