### The question

A cart starts 0 m from the origin at 3 m/s and accelerates at 2 m/s². Each of its three inputs is known only to its least count. How far is it from the origin at 5 s, and how sure can we be?

### The calculator's answer

x = x0 + v0 t + a t² / 2 is monotone in each input over the range, so its range is exact at the ends: from 2.95 × 5 + 0.5 × 1.9 × 25 − 0.01 = 38.49 m to 3.05 × 5 + 0.5 × 2.1 × 25 + 0.01 = 41.51 m, radius 1.51 m. The speed v0 + a t runs from 12.45 to 13.55 m/s, radius 0.55 m.

### In the scene

One cart, "Cart": x = 0.0 ± 0.01 m, v = 3.0 ± 0.05 m/s, a = 2.0 ± 0.1 m/s². A clock steps every 0.001 s, and the scene stops at 5 s. No watch: a crossing inside the range has no surely bracketed event.

### Look

At t = 0 s the cart's box is 0.01 m wide, from −0.01 to 0.01 m.

At t = 1 s the place is 3.999 ± 0.12 m and the speed 5 ± 0.16 m/s. The radius is 0.11 m by hand (0.01 + 0.05 + 0.05); the run writes 0.12 m, the outward rounding of the binary64 ends.

At t = 5 s the place is 39.995 ± 1.6 m and the speed 13 ± 0.56 m/s. The hand's radius is 1.51 m for the place and 0.55 m for the speed; the run's 1.6 holds it.

### What it shows

After one second the acceleration's range, 0.1 m/s² wide, dominates the band, and the band widens as t². A range carried through a formula is the set of values the formula takes, and for a monotone formula its ends are the ends of the inputs.

### Try

Set the acceleration's range to ±0.01 m/s², and the radius at 5 s falls from 1.6 m to about 0.4 m (0.01 + 0.25 + 0.01 × 25 / 2).

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
cart = scene.add_object("Cart", x=between(decimal("-0.01", METRE), decimal("0.01", METRE)),
                        v=between(decimal("2.95", METRE_PER_SECOND), decimal("3.05", METRE_PER_SECOND)),
                        a=between(decimal("1.9", METRE_PER_SECOND_SQUARED), decimal("2.1", METRE_PER_SECOND_SQUARED)))
scene.stop_at_time(decimal("5.0", SECOND))
```

### Sources

The kinematic formula of Galileo's *Two New Sciences*, Third Day; the ranges are the least counts (A0.8, A0.10), labelled.
