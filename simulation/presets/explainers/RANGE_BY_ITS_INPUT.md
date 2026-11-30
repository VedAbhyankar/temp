### The question

Four carts start from the same place with the same speed and the same acceleration of 2 m/s², but each acceleration is known to a different range: 0, 0.05, 0.1 and 0.2 m/s². How does the range of the place at 5 s depend on the range of the acceleration?

### The calculator's answer

The radius of the place is r_x + r_v t + r_a t² / 2: at 5 s, 0.01 + 0.25 + 12.5 r_a. For the four ranges that is 0.26, 0.885, 1.51 and 2.76 m: a straight line in r_a, of slope 12.5 m per m/s².

### In the scene

Four carts "Cart, a +-0", "Cart, a +-0.05", "Cart, a +-0.1" and "Cart, a +-0.2", each at x = 0.0 ± 0.01 m, v = 3.0 ± 0.05 m/s, and a = 2.0 m/s² with its own range. A clock steps every 0.001 s and the scene stops at 5 s.

### Look

At t = 5 s the four bands stand side by side. The place is 39.995 m in each, and the radii are 0.27, 0.9, 1.6 and 2.8 m. The run's radii are a little wider than the hand's, 0.26, 0.885, 1.51 and 2.76 m, as the outward rounding of the binary64 ends adds to each.

The speed's radius goes with the acceleration's too: 0.051, 0.31, 0.56 and 1.1 m/s.

### What it shows

The radius grows linearly with the acceleration's range, because the acceleration enters the place as a t² / 2. The steepness of the line, 12.5 m per m/s², is the square of the time over two: a measurement of acceleration at 5 s is worth twelve and a half metres of place for each unit of its least count.

### Try

Set the time to 1 s: the slope falls to 0.5 m per m/s², and the place's range is set by the speed's range instead.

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
