### The question

Two chains of masses joined by springs, each 5 m long, with the same stiffness per length and the same mass per length: k a = 25 N and m/a = 1 kg/m. One has 10 masses, the other 25. The first mass of each is kicked along the chain at 0.1 m/s. How fast does the push travel?

### The calculator's answer

Newton's second law on mass j, m u_j'' = k (u_(j+1) − 2 u_j + u_(j−1)), tends as the spacing a shrinks to the wave equation u_tt = (k a / (m/a)) u_ss: a wave at the speed √(25 N / 1 kg/m) = 5 m/s, the chain's speed of sound. A chain carries a wave of wavenumber q at the group speed a√(k/m) cos(q a/2), which falls short of 5 m/s by at most (q a)²/8 of itself; short waves lag, and the front of a kick spreads (A9.16). The finer chain is nearer the continuum.

### In the scene

A flat scene with no planet, stepped every 4 ms by velocity Verlet. "Ten" lies along y = 0.5 m and "Twenty-five" along y = −0.5 m, each from x = 0 to 5 m, free at both ends. The first mass of each starts at 0.1 m/s along the chain. On each chain a watch asks when the mass a fifth of the way along, and the one four fifths along, has moved 1 mm.

### Look


At t = 0.194 s. Ten's third mass, at 1.11 m, has moved 1 mm (window 0.194 ± 0.002 s). Twenty-five's sixth, at 1.04 m, follows at 0.214 ± 0.002 s.

At t = 0.818 s. Ten's ninth mass, at 4.45 m, moves its millimetre: the front has crossed 3.33 m in 0.624 s, 5.34 m/s.

At t = 0.834 s. Twenty-five's 21st, at 4.17 m: 3.125 m in 0.620 s, 5.04 m/s. The finer chain's front travels nearer the continuum's 5 m/s. The coarse chain's front runs ahead: a millimetre of motion arrives early on the spread front's leading edge, carried by its longest waves, while its short waves lag behind.

### What it shows

Sound is a chain of pushes, each mass passing it to the next, at a speed set by stiffness over inertia. The same law, √(stiffness per length / mass per length), gives the speed along a steel bar (√(E/ρ)), a string (√(T/μ)) and the air (√(γp/ρ)). The discrete chain disperses: its highest frequency, 2√(k/m), is where waves stop travelling, and the continuum is the limit of many small masses.

### Try

Add a chain of 50 masses over the same 5 m (halve the step, since its highest frequency doubles): set its front's speed beside these two. Fix the far end and watch the pulse return inverted; leave it free and it returns upright.

### Build it yourself


```python
scene.set_axes(2)
scene.set_step_size(decimal("0.004", SECOND))
scene.set_integrator("velocity verlet")
for name, count, height, spacing in (
    ("Ten", 10, "0.5", decimal("5", METRE) * (1.0 / 9)),
    ("Twenty-five", 25, "-0.5", decimal("5", METRE) * (1.0 / 24)),
):
    ids = scene.add_chain(
        name,
        count,
        Vector2(0.0 * METRE, decimal(height, METRE)),
        Vector2(decimal("5", METRE), decimal(height, METRE)),
        spacing * decimal("1", KILOGRAM / METRE),
        decimal("25", NEWTON) / spacing,
        ends="free",
    )
    scene.set_velocity(ids[0], Vector2(decimal("0.1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND))
    scene.watch_arrival(ids[count // 5], decimal("0.001", METRE), axis=0)
    scene.watch_arrival(ids[(4 * count) // 5], decimal("0.001", METRE), axis=0)
scene.stop_at_time(decimal("1", SECOND))
```

### Sources

MIT 8.03 (Walter Lewin), Lectures 5 to 7 (coupled oscillators, normal modes, waves); L. Brillouin, Wave Propagation in Periodic Structures (Dover, 1953), ch. 1.
