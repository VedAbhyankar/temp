### The question

Two cars drive at 3 m/s, the one ahead 5 m in front. Each speed is known only to ±0.05 m/s, the speedometer's half-unit. Do they meet, and when?

### The calculator's answer

With exact speeds the gap stays 5 m and they never meet. With each speed known to ±0.05 m/s, the relative speed is 0 ± 0.1 m/s and the gap is 5 ± 0.1t m: from t = 50 s the gap's range reaches zero, and the speedometers can no longer say whether the cars have met.

### In the scene

Car ahead at 5 m and Car behind at 0 m, each at 3.0 ± 0.05 m/s. A watch asks for their meeting; the run stops at 80 s. The step is 0.01 s.

### Look

At t = 0 s, the cars are 5 m apart.

At t = 25 s, they are at 80 ± 1.3 m and 75 ± 1.3 m: the ranges are apart, and the cars surely have not met.

At t = 50 s, they are at 155 ± 2.6 m and 150 ± 2.6 m: the ranges touch, and the cars may have met.

At t = 80 s, they are at 245 ± 4.1 m and 240 ± 4.1 m: the ranges overlap by 3.2 m, and their order is undecided. The meeting watch refuses from the start: the relative velocity, 0 ± 0.1 m/s, may be zero (A0.11, A0.19).

### What it shows

Here the ranges are the result. Two cars whose speeds are known to the speedometer's least count may or may not have met, and from 50 s on no reading of these instruments can say which.

### Try

Narrow each speed's range to ±0.01 m/s: the ranges first touch at 250 s. Widen the gap to 20 m: at 200 s.

### Where the model stops

Each speed is one fixed value inside its range (A0.13); the cars are points with no length.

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
