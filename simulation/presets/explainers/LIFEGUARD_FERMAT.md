### The question

A lifeguard stands 20 m from the waterline on sand. A swimmer is 10 m out in the water and 30 m along the shore. The lifeguard runs at 7 m/s and swims at 2 m/s. Running straight at the swimmer is the shortest way, but the lifeguard is slow in water. Where should the lifeguard enter the water to arrive soonest, and what law fixes the place?

### The calculator's answer

Let the lifeguard enter at a distance x along the shore. The time is

  t(x) = √(x² + 20²)/7 + √((30 − x)² + 10²)/2,

with the speeds in m/s. The least time is where dt/dx = 0:

  x/(7 √(x² + 20²)) = (30 − x)/(2 √((30 − x)² + 10²)).

Each side is the sine of the angle between the path and the normal to the waterline, over the speed, so the condition reads sin θ₁/v₁ = sin θ₂/v₂, that is sin θ₁/sin θ₂ = v₁/v₂ = 3.5. This is Snell's law, n₁ sin θ₁ = n₂ sin θ₂, with the slowness 1/v for the index. Fermat's principle says light takes the path of least time; the lifeguard's problem is the same problem with other speeds. By hand: entering at x = 20 m, the straight line, takes 11.112 s; at 25 m, 10.164 s; at 30 m, 10.151 s; at 27.6212 m, 10.011 s.

### In the scene

One optical table, "Beach", 60 m across, in vacuum, with one path of least time, "Lifeguard to swimmer": the lifeguard at (0, 20) m, the swimmer at (30, −10) m, the waterline the x axis, the speeds 7 and 2 m/s typed and labelled chosen (A11.86). The engine finds the crossing by bisection on the stationary optical length, with a proven range. The clock of 2 ms gives the scene its stop. The table draws the waterline and the straight line dashed, and the path in ink with its time.

### Look

At t = 0 s, the path leaves the lifeguard steeply, runs most of the way along the shore side, and crosses the waterline near the swimmer, then turns toward the swimmer almost straight down.

At t = 0.002 s, the scene stops. The path crosses at (27.6212, 0) m. Its time is 10.0112 s ± 5 × 10⁻¹⁵, and the straight line's 11.11168 s ± 7 × 10⁻¹⁵: the straight line loses 1.100476 s. sin θ₁ is 0.8099643 ± 5 × 10⁻¹⁶ and sin θ₂ 0.2314184 ± 4 × 10⁻¹⁶; their ratio is 3.5 ± 9 × 10⁻¹⁵, the speeds' ratio 3.5. No evidence row stands here: the problem is a thought experiment with no measurement beside it.

### What it shows

The bent path is longer than the straight line and quicker. A ray of light finds its path the same way at a boundary where it changes speed, because waves along other paths arrive out of phase and cancel, while those near the quickest path arrive together. The sand and the water give the lifeguard a refractive index ratio of 3.5, far above glass's 1.5.

### Try

Drag the lifeguard or the swimmer on the table: the path bends again and the ratio of the sines stays at 3.5. The call refuses an end moved to the same side of the waterline as the other: the path would no longer cross it.

### Build it yourself

```python
from mathematics.geometry.vector import Vector2
from simulation.presets.tier11d_bench import at, d, m

scene.set_step_size(decimal("1e-3", SECOND))
scene.stop_at_time(decimal("2e-3", SECOND))
scene.add_optical_table("Beach", ambient="vacuum", size=m("60"))
scene.add_fermat_path("Beach", "Lifeguard to swimmer", at("0", "20"), at("30", "-10"),
                      at("0", "0"), Vector2(d("1"), d("0")), decimal("7", METRE / SECOND),
                      decimal("2", METRE / SECOND))
```

### Sources

P. de Fermat (1662), the principle of least time. R. P. Feynman, *Lectures on Physics*, Vol. I, ch. 26 (the lifeguard's problem, chapter number to confirm). MIT 8.02 (Lewin), Spring 2002, Lecture 29.
