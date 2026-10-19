### The question

A skydiver who leaves the aircraft and falls belly to earth, arms and legs spread, gains speed for some seconds and then falls steadily at about 55 m/s (200 km/h, 120 mph). The Physics Factbook gathered five printed figures for that speed: four lie between 53 and 56 m/s (P. Tipler, *College Physics*, 1987: "about 200 km/h"; N. Ardley, *Dictionary of Science*, 1994: "about 124 mph"; the Exploratorium: "about 120 miles per hour"), and one, 76 m/s, stands apart. How does the speed approach 55 m/s, and how far apart are the same jumper's falls with and without air?

### The calculator's answer

The air pushes on the jumper with F = −½ ρ C_d A |v| v (A9.27), a scalar times the velocity, against it. Along the fall, m dv/dt = m g − κ v² with κ = ½ ρ C_d A. The speed stops growing where the drag equals the weight, at v_t = √(2 m g/(ρ C_d A)); from rest it follows v = v_t tanh(g t/v_t), and the distance fallen is (v_t²/g) ln cosh(g t/v_t). The time scale is v_t/g = 5.6 s: after one of it the speed is tanh 1 = 76% of v_t, after two 96%, and 99% after artanh(0.99) = 2.65 of them, 14.9 s. Without air, v = g t: the same jumper passes 55 m/s at 5.6 s and keeps going.

A jumper's C_d and A are not measured one by one. The scene chooses an 80 kg jumper in air of 1.2 kg/m³, a body showing 0.7 m² to the flow, and sets C_d so that the terminal speed is 55 m/s in the pull at the ground: C_d = 2 m g/(ρ v_t² A) = 0.618, C_d A = 0.433 m². The preset therefore tests no figure: it shows how the speed approaches its limit, beside the fall without air.

### In the scene

A flat scene in the Earth's pull, stepped every 0.01 s. Two 80 kg bodies stand 4000 m up, 20 m apart, at rest: the skydiver with its quadratic drag, and the same jumper with none. A watch asks when the skydiver's downward speed reaches 54.45 m/s, 99% of 55. The arrows show both velocities and the skydiver's drag: the drag grows as the square of the speed until it meets the weight, while the other arrow grows without end.

### Look

| t | skydiver | in a vacuum |
|---|---|---|
| 5 s | 39.18 m/s, 108.97 m fallen | 49.04 m/s, 122.35 m |
| 10 s | 51.97 m/s, 344.57 m | 98.08 m/s, 489.92 m |
| 15 s | 54.455 m/s, 612.33 m | 147.14 m/s, 1102.72 m |
| 20 s | 54.885 m/s, 885.98 m | 196.20 m/s, 1960.80 m |

At t = 14.975 ± 0.035 s, the skydiver passes 54.45 m/s. At 20 s its speed reads 54.8854 ± 0.0013 m/s, beside the closed form's 54.8821 ± 0.0078 m/s and the terminal speed 54.973 m/s: 4000 m up the Earth's pull is 0.13% weaker than at the ground, and the terminal speed √(W/κ) 0.06% lower than 55 m/s.

The run flags the skydiver from 0.18 s to the end: its Reynolds number, ρ v L/μ with L = 1.7 m, passes 2 × 10⁵ at 1.8 m/s and reaches 6.2 × 10⁶. The span of 10³ to 2 × 10⁵ is a smooth sphere's, in which its C_d is near constant. A body with sharp edges and limbs separates the flow at its edges whatever the speed, and the constant C_d A here is set from the measured terminal speed itself; the flag says the sphere's range does not cover this body, and the run goes on.

### What it shows

Two regimes side by side: in a vacuum the speed grows as g t and the distance as ½ g t², with no end; in air the drag, small at first, grows as v² and halts the speed's growth within about three time scales. After 20 s the jumper in a vacuum has fallen 2.2 times as far and moves 3.6 times as fast.

The air's density is held at 1.2 kg/m³, the density near the ground at 15 to 20 °C, though the jumper starts 4000 m up, where the standard atmosphere gives about 0.82 kg/m³: one density for the whole fall is A9.27's idealization. A jumper leaving 4000 m up falls there at about 55 × √(1.2/0.82) ≈ 67 m/s and slows as the air thickens; an atmosphere whose density changes with height is a capability for the launch and the descent of the mission plan.

### Try

Set the skydiver's C_d to 0.31 (half its own) on the Springs page with density 1.2: the terminal speed rises by √2 to 78 m/s, near the head-down speed of the Factbook's 76 m/s. Set the density to 0.82 kg/m³: it rises to 66.5 m/s.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_planet("earth")
top = decimal("4000", M)
still = Vector2(0.0 * MS, 0.0 * MS)
jumper = scene.add_body("Skydiver, belly to earth", Vector2(decimal("0", M), top), still,
                        SKYDIVER_MASS)  # fmt: skip
scene.set_air_drag(jumper.id, skydiver_drag_coefficient(), SKY_AREA, SKY_LENGTH, SKY_AIR,
                   AIR_VISCOSITY)  # fmt: skip
scene.add_body("The same jumper in a vacuum", Vector2(decimal("20", M), top), still,
               SKYDIVER_MASS)  # fmt: skip
scene.watch_velocity(jumper.id, decimal("-54.45", MS), axis=1)  # 99% of v_t, downward
scene.stop_at_time(decimal("20", SECOND))
```

### Sources

J. Huang, "Speed of a Skydiver (Terminal Velocity)", in G. Elert (ed.), *The Physics Factbook* (1999), https://hypertextbook.com/facts/1998/JianHuang.shtml, read 2026-10-09: 53 to 56 m/s from four of five sources, each printed without an uncertainty and used with caution as a round figure. The jumper's mass, cross-section and the air's density are chosen.
