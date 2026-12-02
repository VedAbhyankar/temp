### The question

Four carts start from the same place at the same speed with the same acceleration of 2 m/s², each acceleration known to a different least count: 0, 0.05, 0.1 and 0.2 m/s². How does the spread of the place at 5 s depend on the least count of the acceleration?

### The calculator's answer

x = x₀ + v₀t + ½at², so an uncertainty in each input spreads the place by r_x + r_v t + ½ r_a t². At 5 s that is 0.01 + 0.25 + 12.5 r_a m: 0.26, 0.885, 1.51 and 2.76 m for the four carts, a straight line in r_a of slope ½t² = 12.5 m per m/s².

### In the scene

Four carts at 0.0 ± 0.01 m, moving at 3.0 ± 0.05 m/s, with a = 2.0 m/s² and its own range. The run stops at 5 s. The step is 1 ms.

### Look

At t = 5 s, the four bands stand side by side around 40 m, with half-widths of 0.27, 0.9, 1.6 and 2.8 m; the speeds spread by 0.05, 0.31, 0.56 and 1.1 m/s.

### What it shows

The acceleration enters the place through ½t², so its least count is magnified by 12.5 m per m/s² at 5 s and by t² as time runs on: for a long run, the acceleration's precision sets the precision of the place.

### Try

Stop the run at 1 s: the slope falls to 0.5 m per m/s², and the speed's least count dominates the spread.

### Where the model stops

Each acceleration is one fixed value inside its range (A0.14); an acceleration that wanders within the range moves the place by less.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
for name, low, high in (("Cart, a +-0", "2.0", "2.0"), ("Cart, a +-0.05", "1.95", "2.05"),
                        ("Cart, a +-0.1", "1.9", "2.1"), ("Cart, a +-0.2", "1.8", "2.2")):
    scene.add_object(name, x=between(decimal("-0.01", METRE), decimal("0.01", METRE)),
                     v=between(decimal("2.95", METRE_PER_SECOND), decimal("3.05", METRE_PER_SECOND)),
                     a=between(decimal(low, METRE_PER_SECOND_SQUARED), decimal(high, METRE_PER_SECOND_SQUARED)))
scene.stop_at_time(decimal("5.0", SECOND))
```

### Sources

The kinematic formula of the Third Day; the ranges are the labelled least counts of the acceleration (A0.8, A0.10).
