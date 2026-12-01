### The question

Every range of this engine holds the exact value of what it stands for (A0.8): each operation rounds the ends of its result outward, so the float's rounding can never put the truth outside. What if the arithmetic did not? This world bends A0.8 off, and asks how a range that is as narrow as ours reads, and whether it still holds the answer.

### The calculator's answer

A body at 1 m/s stepped by 0.1 s moves 0.1 m a step, and after 13 steps stands at exactly 1.3 m (the decimals 1 and 0.1, in exact arithmetic). The floats that stand for 0.1 and for the sums are not exact: 0.1 is 0.1000000000000000055511..., and each addition rounds. In our universe the range of x after 13 steps is [1.2999999999999994, 1.300000000000001], radius 8.9e-16 m, and it holds 1.3. Without outward rounding the ends are where the float arithmetic put them: 1.3 ± 2.3e-16 m, its radius as the run prints it. The float 1.3 is 1.3000000000000000444, 4.4e-17 above the exact 1.3, so the exact answer lies below the lower end.

### In the scene

One axis, one body at 0 m moving at 1 m/s, stepped every 0.1 s, stopped at 1.3 s, with A0.8 bent off (`scene.bend("A0.8", False)`): the scene steps in its universe's arithmetic, on the line of `Scene.step`. The scene stops after 13 steps. The calculator's range, from the closed form in the same arithmetic, and the stepped range overlap here, so the run is validated.

### Look

At t = 1.3 s the stepped x is 1.3 m with the range [1.3, 1.3000000000000003]; the exact 1.3 is outside it, by 4.4e-17 m. In our universe the same run reads [1.2999999999999994, 1.300000000000001], which holds it.

At t = 1.8 s (step 18) the run is refused: the stepped range and the calculator's, each now missing the truth on its own side, no longer overlap, and the validation by overlapping ranges (A0.9) fails on a motion that is correct.

### What it shows

A range is a claim, "the exact value is here", and the claim is only as good as the rounding of its ends. The bent world's ranges look as narrow and as tidy as ours, narrower in fact by a factor of 3.9, and are wrong: the narrowness bought by leaving out the arithmetic's own error is the narrowness of a claim that cannot be trusted. Because every later check of this engine (a watch's window, the validation of a step, an agreement of a measured value with a prediction) compares ranges, a world that bends A0.8 gives wrong verdicts without a sign of it until two ranges that must overlap do not. Outward rounding costs a few units in the last place of every end, and gives a range that holds.

### Try

Set A0.8 on (ours): the run holds 1.3 and passes step 18 and every later step. Take the step 0.01 s: the run is refused at t = 0.28 s, much earlier, since the misses add up with the steps. Compare the radii: ours 8.9e-16 m, the bent world's 2.3e-16 m, a factor of 3.9 apart.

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
