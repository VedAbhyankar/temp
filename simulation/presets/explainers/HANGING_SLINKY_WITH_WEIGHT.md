### The question

A slinky of 20 coils, 0.215 kg and 1 N/m (a model slinky, labelled so), hangs from a ceiling with a 0.1 kg weight at its end, stretched by its own weight and the weight's. Its top spring is taken away and the slinky is let go. A floor lies 1.0 m below the weight. When does the weight start to fall, and when does it land? Beside it, a rigid body of the same total mass, 0.315 kg, starts at the weight's height and falls at once. When does it land?

### The calculator's answer

The news of the release travels down the coils at the speed of the collapse front. Below the front the spring is still in balance and the weight is still. Momentum fixes the front. The whole system's momentum is the impulse of its weight, (m + M) g t, and the collapse that reaches the weight leaves the weight moving at g t_c. The closed form (falling_slinky, A9.29 to A9.31):

- collapse time: t_c = sqrt(m (m + 3M) / (3k (m + M))) = sqrt(0.215 × 0.515 / (3 × 0.315)) = 0.3423 s;
- weight lands: sqrt(t_c² + 2h/g) = sqrt(0.11716 + 0.20376) = 0.5664 s, with g = 9.8202 m/s², the Earth's pull from the planet record (G M / R²);
- rigid twin lands: sqrt(2h/g) = 0.4513 s.

For the zero end mass limit the same formula gives the falling slinky's sqrt(m / 3k).

### In the scene

The scene is stepped every 0.5 ms by velocity Verlet, in the Earth's pull. The slinky is 20 bodies of 10.75 g, joined by springs of 20 N/m (1 N/m end to end), hung from a ceiling at 3.5 m, placed in balance. The bottom body carries the weight, so it has 10.75 g + 0.1 kg. The top spring is removed at t = 0. The twin is one body of 0.315 kg at the bottom's height, 0.3 m to the side. Three watches read the run: the weight's first 1 mm, the weight 1.0 m below its start (the floor), the twin 1.0 m below its start. The floor is a watch and a line; the preset has no collision, so the weight is not stopped at it.

### Look

At t = 0.3375 s, with the 20-coil run. The weight starts to fall: the watch on its first 1 mm fires, its window 0.3370 to 0.3375 s, against the formula's 0.3423 s. The 0.0048 s gap is the chain's discreteness: the estimated model error at 20 coils is −0.0060 ± 0.0010 s (see Model error below), so the chain is not the continuum.

At t = 0.4515 s, with the 20-coil run. The rigid twin lands: its window 0.4510 to 0.4515 s holds the formula's 0.4513 s.

At t = 0.5635 s, with the 20-coil run. The weight lands on the floor: its window 0.5630 to 0.5635 s, against the formula's 0.5664 s.

The same three times from both runs, each with the window the scene proves for it:

| quantity | formula | run, 20 coils | run, 40 coils |
| --- | --- | --- | --- |
| the weight starts to fall (t_c) | 0.3423 s | 0.3375 s (window 0.3370 to 0.3375 s) | 0.3405 s (window 0.3400 to 0.3405 s) |
| the weight lands | 0.5664 s | 0.5635 s (window 0.5630 to 0.5635 s) | 0.5650 s (window 0.5645 to 0.5650 s) |
| the rigid twin lands | 0.4513 s | 0.4515 s (window 0.4510 to 0.4515 s) | 0.4515 s (window 0.4510 to 0.4515 s) |

At 0.7 s, after the landing, the whole slinky has collapsed to one lump: its top and its bottom read the same height, y = -0.4385 m (20 coils), the lump moving down with the weight.

### What it shows

The weight is still for 0.34 s, while the news of the release runs down the coils: a rigid body beside it would already have fallen 0.56 m in that time. Once the front reaches the weight, the weight falls with the lump, and by the formula it lands 0.115 s after the twin.

### Model error (derived)

The chain of 20 masses is not the continuum, so its weight starts to fall at 0.3375 s, earlier than the formula's 0.3423 s. The same centre-of-mass argument, applied to the chain the scene builds (20 bodies of m/20 at the lower ends of 20 segments of stiffness 20 k, the last carrying M), gives its collapse time in closed form (A9.29):

t_N² = t_c² − (m / (k (m + M))) (M/N + m/(3N²)),

0.33710 s at 20 coils and 0.33975 s at 40. The chain's error is −5.20 ms at 20 coils and −2.55 ms at 40: of order 1/N, because the end mass sits at the last body, half a segment below where the continuum spreads the turns' mass; with no end mass it would be of order 1/N². On the landing the chain's error is −3.13 ms at 20 coils.

The runs agree with the chain's times. The collapse watch fires when the weight has fallen 1 mm, about 0.30 ms after it starts at the lump's speed g t_c = 3.36 m/s (an estimate: the chain's weight starts smoothly). With that lag the chain's times are 0.33739 s and 0.34005 s, inside the runs' windows, 0.33725 ± 0.00025 s and 0.34025 ± 0.00025 s; the landings, 0.56329 s and 0.56488 s, lie inside theirs, 0.56325 ± 0.00025 s and 0.56475 ± 0.00025 s. A straight 1/N extrapolation of the two runs, 2 t_40 − t_20 = 0.3433 s, misses the formula by 1 ms because it treats the watch's lag and the 1/N² term as part of the 1/N law.

### Try

Set the weight to 0 kg: the formula's collapse time falls to 0.2677 s, the falling slinky's value for the same spring. Set it to 0.5 kg: by the formula the front reaches the weight at 0.4146 s and the weight lands at 0.6125 s, 0.16 s after the twin's 0.4513 s.

### Build it yourself

```python
mass = decimal("0.215", KILOGRAM)
weight = decimal("0.1", KILOGRAM)
stiffness = decimal("1", STIFFNESS)
top = Vector2(0.0 * METRE, decimal("3.5", METRE))
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("earth")
ids = scene.add_slinky("Slinky", mass, stiffness, 20, top)
scene.set_mass(ids[-1], mass * (1.0 / 20) + weight)
_hang(scene, ids, top, stiffness * 20.0)
scene.remove_spring("Slinky top")
twin = scene.add_body("Rigid bottom", x=Vector2(decimal("0.3", METRE), scene.reading(ids[-1]).x[1]),
                      v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND), mass=mass + weight)
scene.watch_arrival(ids[-1], decimal("-0.001", METRE), axis=1)
scene.watch_arrival(ids[-1], decimal("-1", METRE), axis=1)
scene.watch_arrival(twin.id, decimal("-1", METRE), axis=1)
scene.stop_at_time(decimal("0.7", SECOND))
```

### Sources

The formula is derived in engine/tier9_oscillation/falling_slinky.py. The model slinky's values are labelled model values: the 0.215 kg and 1 N/m are chosen for this preset. The M = 0 limit is the ideal slinky of FALLING_SLINKY, whose explainer gives its sources.
