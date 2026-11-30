### The question

Two cars at 3 m/s, the one ahead five metres in front of the one behind. Do they meet, and when? Each speed is known only to 0.05 m/s, the speedometer's half-unit.

### The calculator's answer

The gap between the cars is 5 + (3 − 3) t = 5 m if the speeds are exact: they never meet. With speeds known to 0.05 m/s the gap is 5 ± 0.1 t m, so its range first reaches zero at t = 5 / 0.1 = 50 s. Before that the ranges cannot say whether the cars have met, and after it they may have met.

### In the scene

Two bodies on one line, "Car ahead" at 5.0 m and "Car behind" at 0.0 m, each at v = 3.0 m/s with a range of ±0.05 m/s and a = 0. A watch asks for the meeting of "Car behind" and "Car ahead" on x, and the scene stops at 80 s.

### Look

At t = 0 the gap is 5 m, and the ranges are far apart.

At t = 25 s the cars are at 80 ± 1.3 m and 75 ± 1.3 m: the gap is 5 m, and the ranges do not overlap, so they are surely apart.

At t = 50 s the cars are at 155 ± 2.6 m and 150 ± 2.6 m: the gap's range reaches zero, and they may have met.

At t = 80 s the cars are at 245 ± 4.1 m and 240 ± 4.1 m, with v = 3 ± 0.051 m/s. The order of the two is undecided.

The meeting watch refuses. The run's message: "the velocity Quantity(0.0, m/s, radius=0.10000000000000053) may be zero within its error range (A0.11): the ranges cannot decide whether it holds (A0.11)". The calculator gives no moment, and the event is not reported.

### What it shows

Two ranges that overlap cannot tell a meeting from a near miss. The relative velocity's range holds zero, and a meeting needs the relative velocity to be nonzero (A0.11, A0.19). The sandbox shows the refusal in the Evidence panel, and the explainer's numbers are read from the run.

### Try

Narrow the speeds' range to ±0.01 m/s, and the ranges first overlap at 250 s. Widen the gap to 20 m, and they overlap at 200 s.

### Build it yourself

```python
scene.set_step_size(decimal("0.01", SECOND))
ahead = scene.add_object("Car ahead", x=decimal("5.0", METRE),
                         v=between(decimal("2.95", METRE_PER_SECOND), decimal("3.05", METRE_PER_SECOND)),
                         a=decimal("0.0", METRE_PER_SECOND_SQUARED))
behind = scene.add_object("Car behind", x=decimal("0.0", METRE),
                          v=between(decimal("2.95", METRE_PER_SECOND), decimal("3.05", METRE_PER_SECOND)),
                          a=decimal("0.0", METRE_PER_SECOND_SQUARED))
scene.watch_meeting(behind.id, ahead.id)
scene.stop_at_time(decimal("80", SECOND))
```

### Sources

The speedometer's half-unit of 0.05 m/s is a labelled assumption; the refusal is A0.11 (a quantity that may be zero cannot be divided by).
