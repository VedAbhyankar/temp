### The question

Two runners start together. A runs at 10.00 m/s and B at 10.03 m/s, each speed known to ±0.005 m/s. Who reaches 100 m first, and can the clock's step decide it?

### The calculator's answer

t = L / v over each speed's range: A finishes between 9.995 and 10.005 s, B between 9.965 and 9.975 s. The ranges do not overlap, so B wins by 0.020 to 0.040 s. A watch can only report that verdict if its window, widened by the step, stays apart from the other's.

### In the scene

A at 10.00 ± 0.005 m/s and B at 10.03 ± 0.005 m/s start at the origin, each with a watch at 100 m; the run stops when A finishes. The step is 0.01 s.

### Look

At t = 9.97 s, B crosses 100 m, the watch placing it at 9.970 ± 0.011 s.

At t = 10.00 s, A crosses, at 10.000 ± 0.011 s. B's window ends before A's begins, by 0.008 s: B wins.

### What it shows

Here the ranges decide the verdict. Each finish is a stretch of time, set by the speeds' least counts and the step, and a winner exists only while the two stretches stay apart. At a step of 0.001 s the windows are 9.9705 ± 0.0056 s and 10.0005 ± 0.0056 s, still apart; at 0.05 s they are 9.975 ± 0.026 s and 10.000 ± 0.051 s, which overlap, and the run cannot name a winner.

### Try

Set the step to 0.05 s and read the two windows; set it back to 0.001 s and compare.

### Where the model stops

The runners keep steady speeds from the gun (A0.13); a real sprint's start and its timing at the line add their own hundredths.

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

The speeds 10.00 and 10.03 m/s and their ranges are labelled assumptions: the range is the half-unit of the last digit of the speed. The 0.03 s gap between the two finishes is a chosen margin of a close race, set by hand.
