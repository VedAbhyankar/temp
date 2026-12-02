### The question

A ball falls from rest. How far does it fall in its first second, its second, its third and its fourth?

### The calculator's answer

By time t the ball has fallen ½gt², with g = 9.820 m/s²: 4.91, 19.64, 44.19 and 78.56 m at 1, 2, 3 and 4 s. In the successive seconds that is 4.91, 14.73, 24.55 and 34.37 m, as 1 : 3 : 5 : 7. The k-th second covers ½g(2k − 1): the odd numbers, Galileo's first corollary to the law of fall.

### In the scene

The Ball starts at 80 m, at rest, with the Earth's surface pull, −9.820 m/s². The strobe marks every second; the run stops at 4 s. The step is 1 ms.

### Look

At t = 1 s, the ball is at 75.09 m, 4.91 m down.

At t = 2 s, it is at 60.37 m: 14.73 m in the second second, three times the first.

At t = 3 s, it is at 35.82 m: 24.55 m in the third, five times.

At t = 4 s, it is 1.46 m above the ground, falling at 39.28 m/s: 34.37 m in the fourth, seven times. The run stops. The strobe marks spread down the screen in the odd numbers.

### What it shows

Equal times, odd-number distances: the signature of a speed that grows uniformly. Each second's distance is the speed at its middle times one second, and those speeds, 4.91, 14.73, 24.55 and 34.37 m/s, step up by g each second.

### Try

Set the strobe to 0.5 s: the half-second distances run 1.23, 3.68, 6.14 m, …, still 1 : 3 : 5. Throw the ball down at 5 m/s: the distances lose the odd ratios, and their differences stay 9.82 m.

### The measurement

Galileo's folio 107v gives distances in equal beats down a plane; fitted as d ∝ nᵇ they give b = 2.014 ± 0.004 against the 2 that the odd numbers sum to. The two are 3.9 standard uncertainties apart, in tension, and the tension rests on the folio's first row (GALILEOS_FOLIO_107V).

### Where the model stops

No air (A0.14): over 78 m a real ball's drag shortens the later seconds' distances below the odd numbers.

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

Galileo, *Two New Sciences* (1638), Third Day, Theorem II, Corollary I; Ms. Gal. 72, folio 107v (`simulation/datasets/galileo.py`); MIT 8.01 Fall 1999 (Lewin), Lec. 2.
