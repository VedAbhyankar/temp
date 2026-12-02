### The question

Each operation of this engine rounds the ends of its result outward, so the float's rounding never puts the truth outside a range (A0.8). This world switches that off. Does a range then still hold the answer?

### The calculator's answer

A body at 1 m/s stepped by 0.1 s stands at exactly 1.3 m after 13 steps. The float nearest 0.1 is 0.1000000000000000055…, and each addition rounds. With outward rounding the range after 13 steps is [1.2999999999999994, 1.300000000000001], which holds 1.3. Without it the ends are wherever the float arithmetic lands, here [1.3, 1.3000000000000003]; the float 1.3 is 4.4 × 10⁻¹⁷ above the exact 1.3, so the exact answer lies just below the range.

### In the scene

One body at 0 m moving at 1 m/s, stepped every 0.1 s, with A0.8 bent off. The run stops at 1.3 s.

### Look

At t = 1.3 s, the body's range is [1.3, 1.3000000000000003] m, and the exact 1.3 m lies outside it by 4.4 × 10⁻¹⁷ m. In our universe the same run reads [1.2999999999999994, 1.300000000000001], which holds it.

At t = 1.8 s, if the run is carried on, it is refused: the stepped range and the calculator's each miss the truth on their own sides and no longer overlap (A0.9), on a motion that is correct.

### What it shows

A range is a claim that the exact value lies inside it. Without outward rounding the ranges look tidier, 3.9 times narrower than ours, and are wrong; every check that compares ranges then gives wrong verdicts with no sign of it, until two ranges that must overlap fail to.

### Try

Switch A0.8 back on: the run holds 1.3 m and passes 1.8 s. Take a step of 0.01 s: the misses add up faster, and the run is refused at 0.28 s.

### Where the model stops

An alternate universe (A0.8 bent); our arithmetic rounds outward at the cost of a few units in the last place.

### Build it yourself

```python
scene.bend("A0.8", False)  # ranges not rounded outward
scene.set_step_size(decimal("0.1", SECOND))
scene.add_object("Body", x=decimal("0", METRE), v=decimal("1", METRE_PER_SECOND),
                 a=0.0 * METRE_PER_SECOND_SQUARED)
scene.stop_at_time(decimal("1.3", SECOND))
```

### Sources

IEEE 754-2019, section 4.3.1 (rounding to nearest, ties to even; the error of an operation under half an ulp); the proof that each end is rounded outward, `docs/notes/tier_notes/tier0.md`, "Methods and proofs"; this bend, entry 40.
