### The question

A 1 m bar of mild steel, 1 kg, is pushed at one end with 1000 N. Tiers 6 to 8 move a rigid body as one, so its far end would start to move in the step the push begins. How long does the far end wait, and how far does the real bar stray from the rigid one?

### The calculator's answer

Along a thin bar sound travels at the bar speed √(E/ρ), 5200 m/s for mild steel (CRC Handbook). The push takes τ = L/c = 1/5200 s = 192.31 µs to reach the far end. After that the bar moves within a proven band of the rigid motion: for a uniform bar pushed steadily from rest, every point stays within (2/3) a τ² = 24.65 µm of ½ a t², with a = F/M = 1000 m/s², and its velocity within a τ = 0.192 m/s (A9.14). The centre of mass moves exactly as the rigid body does.

### In the scene

A flat scene with no planet, stepped by velocity Verlet at dt = 0.2 a/c = 2.024 µs, a the spacing. The bar is 20 bodies of 50 g, 1/19 m apart, joined by springs whose stiffness times the spacing is E A: k = m c²/a² = 4.88 × 10⁸ N/m, so the chain's long-wave speed is 5200 m/s. The push of 1000 N acts on the first body. Beside it, "Rigid bar", a single 1 kg body pushed with the same 1000 N. A watch asks when the far end has moved 1 µm. The scene stops at 600 µs, about three crossings.

### Look


At t = 0.000197 s. The far end moves its first micrometre in the window 197.4 ± 1 µs, just after τ = 192.31 µs.

At t = 0.0002 s. The pushed end has moved 39.5 µm and moves at 0.202 m/s; the rigid bar moves at 0.200 m/s. The far end moves at 0.126 m/s: the front has reached it and is reflecting.

At t = 0.0006 s. The rigid bar has moved 181 µm. The pushed end has moved 200 µm and the far end 160 µm: each within about 20 µm of the rigid motion, inside the proven 24.65 µm. The pushed end moves at 0.626 m/s and the far end at 0.505 m/s, around the rigid 0.601 m/s, the ringing of the reflections.

### What it shows

A rigid body is the limit of an elastic one as its speed of sound grows without bound, and the error of the limit is proven: (2/3) a τ² for a steady push, Δv τ after a blow. At dt = 1 ms a steel body shorter than 0.87 c dt = 4.5 m is rigid within forward Euler's own truncation; a slinky is never rigid at any usable step.

### Try

Push with 10 000 N: every deviation grows tenfold and the band with it. Give a rigid body a material in the Inspector: its contacts record its crossing time and the blow's band, Δv τ (A7.21).

### Build it yourself


```python
scene.set_axes(2)
scene.set_integrator("velocity verlet")
bar = decimal("1", METRE)
speed = decimal("5200", METRE_PER_SECOND)
spacing = bar * (1.0 / 20)  # each of the 20 masses stands for one 5 cm segment of the bar
scene.set_step_size(spacing / speed * 0.2)
# EA = c^2 M / L: E = rho c^2 and A = M / (rho L), so the density cancels
axial = speed * speed * decimal("1", KILOGRAM) / bar
ids = scene.add_chain(
    "Bar",
    20,
    Vector2(spacing * 0.5, 0.0 * METRE),  # each mass at the centre of its segment
    Vector2(bar - spacing * 0.5, 0.0 * METRE),
    decimal("1", KILOGRAM) * (1.0 / 20),
    axial / spacing,  # k = EA / a
    ends="free",
)
scene.set_force(ids[0], "Push", Vector2(decimal("1000", NEWTON), 0.0 * NEWTON))
rigid = scene.add_body(
    "Rigid bar",
    x=Vector2(decimal("0.5", METRE), decimal("0.2", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.set_force(rigid.id, "Push", Vector2(decimal("1000", NEWTON), 0.0 * NEWTON))
scene.watch_arrival(ids[-1], decimal("0.000001", METRE), axis=0)
scene.stop_at_time(decimal("0.0006", SECOND))
```

### Sources

CRC Handbook of Chemistry and Physics, "Speed of Sound in Various Media" (mild steel, extensional wave in a thin rod, 5200 m/s); H. Kolsky, Stress Waves in Solids (Dover, 1963), ch. 3; MIT 8.03 (Walter Lewin), Lecture 7.
