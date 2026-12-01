### The question

Achilles runs at 10 m/s from the start; a tortoise 100 m ahead walks at 1 m/s. Each speed and the tortoise's place carry a range, the least count of a speedometer or a tape. When do they meet, and how sure can the answer be?

### The calculator's answer

Achilles's place is 10 t, the tortoise's 100 + t, so they meet at t = 100 / 9 = 11.11 s with the ranges set aside. With the ranges, the earliest meeting is 99.5 / (10.1 − 0.95) = 10.874 s and the latest is 100.5 / (9.9 − 1.05) = 11.356 s. The centre is 11.115 s and the radius 0.241 s.

### In the scene

Achilles at 0 m, v = 10.0 ± 0.1 m/s. The tortoise at 100.0 ± 0.5 m, v = 1.0 ± 0.05 m/s. Both with a = 0. A clock steps every 0.001 s. A watch asks for the meeting of the two, and the scene stops when it is found.

### Look

At t = 0 s the gap is 100 ± 0.5 m.

At t = 10.874 s, the earliest the meeting can be, Achilles is at 108.74 ± 1.1 m: the bands of the two bodies first touch on the x-t graph.

At t = 11.112 s the scene stops: Achilles is at 111.12 ± 1.2 m and the tortoise at 111.112 ± 1.1 m, so both ranges hold the same place. The event window is 11.115 ± 0.25 s, and it is validated.

### What it shows

A meeting of two ranges is a quotient of their inputs, and its range is the quotient's. The window is the interval of times in which the bands cross, a stated width where a single moment would have claimed false precision. The run's ± 0.11 m/s on Achilles is wider than the 0.1 m/s written: the outward rounding of the binary64 ends adds about 0.01, and the explainer quotes the run.

### Try

Halve each speed's range, and the window's radius halves, to about 0.12 s.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
achilles = scene.add_object("Achilles", x=decimal("0.0", METRE),
                            v=between(decimal("9.9", METRE_PER_SECOND), decimal("10.1", METRE_PER_SECOND)),
                            a=decimal("0.0", METRE_PER_SECOND_SQUARED))
tortoise = scene.add_object("Tortoise", x=between(decimal("99.5", METRE), decimal("100.5", METRE)),
                            v=between(decimal("0.95", METRE_PER_SECOND), decimal("1.05", METRE_PER_SECOND)),
                            a=decimal("0.0", METRE_PER_SECOND_SQUARED))
meet = scene.watch_meeting(achilles.id, tortoise.id)
scene.stop_when(meet)
```

### Sources

Zeno's race as Aristotle's *Physics* VI.9 reports it, the calculator's arithmetic is the project's; the ranges are labelled assumptions with the speedometer's and the tape's least counts.
