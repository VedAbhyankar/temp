### The question

Two runners start together at the origin. A runs at 10.00 m/s and B at 10.03 m/s, each speed with a range of 0.005 m/s. Who reaches 100 m first, and does the clock's step decide it?

### The calculator's answer

A reaches 100 m between 9.995 and 10.005 s. B reaches it between 9.9651 and 9.9751 s (both worked by hand from t = L / v over the speed ranges). The two ranges do not overlap: B's latest time is 0.020 s before A's earliest. The calculator therefore says B finishes first, by between 0.020 and 0.040 s.

### In the scene

Two bodies at the origin with no acceleration, A at 10.00 m/s ± 0.005 and B at 10.03 m/s ± 0.005, each with a watch on reaching 100 m. The scene stops when A's watch fires. The clock's step is the sandbox control; the preset runs at 0.01 s.

### Look

At t = 9.97 s, B's window: B reaches 100 m at 9.970 ± 0.011 s.

At t = 10.00 s, A's window: A reaches 100 m at 10.000 ± 0.011 s.

The two windows are 0.008 s apart, so B's window ends before A's begins. B wins at this step.

At the step of 0.001 s the windows are 9.9705 ± 0.0056 s and 10.0005 ± 0.0056 s, still apart by 0.019 s. At the step of 0.05 s the windows are 9.975 ± 0.026 s for B and 10 ± 0.051 s for A, which overlap: the run cannot say which runner finished first.

### What it shows

The windows are the calculator's ranges widened by the clock's step, and the finish is decided only while the windows stay apart. As the step grows the windows grow, and the verdict passes from B to a tie.

### Try

Set the clock's step to 0.05 s and read the verdict; then set the step back to 0.001 s and compare the windows.

### Build it yourself

```python
scene.set_step_size(decimal("0.01", SECOND))
runner_a = scene.add_object("A", x=decimal("0.0", METRE), v=between(decimal("9.995", METRE_PER_SECOND), decimal("10.005", METRE_PER_SECOND)), a=decimal("0.0", METRE_PER_SECOND_SQUARED))
runner_b = scene.add_object("B", x=decimal("0.0", METRE), v=between(decimal("10.025", METRE_PER_SECOND), decimal("10.035", METRE_PER_SECOND)), a=decimal("0.0", METRE_PER_SECOND_SQUARED))
a_finishes = scene.watch_position(runner_a.id, decimal("100.0", METRE))
scene.watch_position(runner_b.id, decimal("100.0", METRE))
scene.stop_when(a_finishes)
```

### Sources

The speeds 10.00 and 10.03 m/s and their ranges are labelled assumptions: the range is the half-unit of the last digit of the speed. The 0.03 s gap between the two finishes is a chosen margin of a close race, not a measurement.
