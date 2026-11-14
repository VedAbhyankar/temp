### The question

A 1 m bar of mild steel, 1 kg, is pushed at one end with 1000 N. Tiers 6 to 8 move a rigid body as one, so its far end would start to move in the step the push begins. How long does the far end wait, and how far does the real bar stray from the rigid one?

### The calculator's answer

Along a thin bar sound travels at the bar speed √(E/ρ), 5200 m/s for mild steel (CRC Handbook). The push takes τ = L/c = 1/5200 s = 192.31 µs to reach the far end. After that the bar moves within a proven band of the rigid motion: for a uniform bar pushed steadily from rest, every point stays within (2/3) a τ² = 24.65 µm of ½ a t², with a = F/M = 1000 m/s², and its velocity within a τ = 0.192 m/s (A9.14). The centre of mass moves exactly as the rigid body does.

### In the scene

A flat scene with no planet, stepped by velocity Verlet at dt = 0.2 a/c = 1.923 µs, a the spacing. The bar is cut into 20 cells of 5 cm, and each cell is a body of 50 g at its centre, from 0.025 m to 0.975 m, so a = L/N = 0.05 m and the chain's mass per length m/a is the bar's, 1 kg/m. Neighbours are joined by springs of k = E A/a exactly: E A = (M/L) c² = 2.704 × 10⁷ N, so k = m c²/a² = 5.408 × 10⁸ N/m and the chain's long-wave speed a √(k/m) is 5200 m/s. Twenty equal masses spaced L/(N − 1) = 1/19 m would stand for a bar of twenty spacings, 1.053 m, with only 0.95 kg/m. The push of 1000 N acts on the first body. Beside it, "Rigid bar", a single 1 kg body pushed with the same 1000 N. A watch asks when the far mass has moved 1 µm. The scene stops at 600 µs, about three crossings.

### Look


At t = 0.000188 s. The far mass, at the centre of the last cell, 2.5 cm short of the end, moves its first micrometre in the window 188.5 ± 1.9 µs; sound reaches that point of the bar at 0.975 m / c = 187.5 µs, and the far end at τ = 192.31 µs.

At t = 0.0002 s. The pushed mass has moved 37.5 µm and moves at 0.193 m/s; the rigid bar has moved 20.0 µm and moves at 0.200 m/s. The far mass has moved 2.9 µm and moves at 0.232 m/s: the front has reached it and is reflecting.

At t = 0.0006 s. The rigid bar has moved 180.0 µm. The pushed mass has moved 197.2 µm and the far mass 164.2 µm. Read at every step, no mass strays more than 17.68 µm from the rigid motion, the pushed mass at 578.8 µs, inside the sharper ½ a τ² = 18.49 µm and the declared (2/3) a τ² = 24.65 µm. The pushed mass moves at 0.580 m/s and the far mass at 0.734 m/s, around the rigid 0.600 m/s, the ringing of the reflections.

### What it shows

A rigid body is the limit of an elastic one as its speed of sound grows without bound, and the error of the limit is proven: (2/3) a τ² for a steady push, Δv τ after a blow. At dt = 1 ms a steel body shorter than 0.87 c dt = 4.5 m is rigid within forward Euler's own truncation; a slinky is never rigid at any usable step.

### Try

Push with 10 000 N: every deviation grows tenfold and the band with it. Give a rigid body a material in the Inspector: its contacts record its crossing time and the blow's band, Δv τ (A7.21).

### Build it yourself


```python
scene.set_axes(2)
scene.set_integrator("velocity verlet")
# each of the 20 masses stands for a 5 cm cell of the 1 m bar, at the cell's centre, so
# the spacing is L/N and k = E A / spacing = m c^2 / spacing^2 (A9.13)
spacing = decimal("0.05", METRE)
scene.set_step_size(spacing / decimal("5200", METRE_PER_SECOND) * 0.2)
ids = scene.add_chain(
    "Bar",
    20,
    Vector2(decimal("0.025", METRE), 0.0 * METRE),
    Vector2(decimal("0.975", METRE), 0.0 * METRE),
    decimal("0.05", KILOGRAM),
    decimal("0.05", KILOGRAM) * decimal("5200", METRE_PER_SECOND) ** 2 / (spacing * spacing),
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
