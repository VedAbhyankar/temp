### The question

A ball falls from rest. How far does it fall in its first second, its second, its third and its fourth?

### The calculator's answer

The ball has fallen ½gt² by time t, with g = 9.820223 m/s²: 4.91, 19.64, 44.19 and 78.56 m at 1, 2, 3 and 4 s. In the successive seconds that is 4.91, 14.73, 24.55 and 34.37 m, in the ratio 1 : 3 : 5 : 7. In general the k-th second covers ½g(2k − 1): the odd numbers, Galileo's first corollary to his law of fall.

### In the scene

The Ball starts at x = 80 m, at rest, with the Earth's pull at its surface, a = −9.820223 m/s² (one object; the uniform field's model error is carried), stepped every 1 ms; the scene stops at t = 4 s. The strobe leaves a mark every second, and the spacing of the marks is the answer.

### Look

At t = 1 s, x = 75.0948 m ± 0.005 m, its range (calculator: 75.09 m). The ball has fallen 4.9052 m.

At t = 2 s, x = 60.3694 m ± 0.0099 m (calculator: 60.36 m): 14.7254 m in the second second, three times the first.

At t = 3 s, x = 35.8237 m ± 0.015 m (calculator: 35.81 m): 24.5457 m in the third, five times.

At t = 4 s, x = 1.4579 m ± 0.02 m (calculator: 1.44 m): 34.3659 m in the fourth, seven times. The scene stops.

### What it shows

Equal times, odd-number distances: the signature of motion whose speed grows uniformly. Each second's distance is its average speed times one second, and the average speeds, 4.91, 14.73, 24.55 and 34.37 m/s, are the speeds at the half seconds. Forward Euler covers each second 0.0049 m short, ½·g·dt × 1 s, the same shortfall every second, so its ratios are 1 : 3.002 : 5.005 : 7.006, the odd numbers to within a tenth of a percent.

### Try

Change the strobe to 0.5 s: the half-second distances run 1.23, 3.68, 6.14... m, still as 1 : 3 : 5 : 7 : 9 : .... Set the ball's starting velocity to −5 m/s, thrown down: the distances are no longer odd numbers, but their differences are all still 9.82 m.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, uniform_field_model_error

scene.set_step_size(decimal("0.001", SECOND))
fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.20)
scene.add_object(
    "Ball",
    x=decimal("80", METRE),
    v=0.0 * METRE_PER_SECOND,
    a=fall,
)
scene.carry_model_error(
    "the uniform field over the fall",
    uniform_field_model_error(decimal("80", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.stop_at_time(decimal("4", SECOND))
```

### Sources

Galileo, *Two New Sciences* (1638), Third Day, "Naturally Accelerated Motion", Theorem II, Corollary I; tr. H. Crew and A. de Salvio (1914). MIT 8.01 Fall 1999 (Lewin), Lec. 2.
