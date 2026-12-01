### The question

Achilles and the tortoise both run at 10 m/s, the tortoise 100 m ahead. Does Achilles ever catch it?

### The calculator's answer

The gap is 100 + 10 t − 10 t = 100 m for every t. The two places differ by a constant, so the meeting equation 10 t = 100 + 10 t has no solution. Zeno's series of stages has ratio 1, and its terms never shrink, so its sum does not exist.

### In the scene

Achilles at 0 m, v = 10 m/s; the tortoise at 100 m, v = 10 m/s; a = 0 for both. A clock steps every 0.01 s, a watch asks for the meeting on x, and the scene stops at 30 s.

### Look

At t = 0 s, Achilles is at 0 m and the tortoise at 100 m.

At t = 10 s Achilles is at 100 m and the tortoise at 200 m: the gap is still 100 m.

At t = 30 s Achilles is at 300 m and the tortoise at 400 m, both at 10 m/s. The watch has no event, and the Evidence panel shows no moment.

### What it shows

A meeting needs the gap's rate to be nonzero (A0.19). Here the rate is zero, and the gap is the same 100 m at every moment. The chase at a speed below the tortoise's never closes either, and the chase at a speed above it closes in 100 / (v_A − v_T) seconds: this is the breakdown at the edge of that formula.

### Try

Set the tortoise to 9.99 m/s: the meeting comes at 100 / 0.01 = 10 000 s, beyond the stop. Set it to 9 m/s: the meeting is at 100 s.

### Build it yourself

```python
scene.set_step_size(decimal("0.01", SECOND))
achilles = scene.add_object("Achilles", x=decimal("0.0", METRE), v=decimal("10.0", METRE_PER_SECOND),
                            a=decimal("0.0", METRE_PER_SECOND_SQUARED))
tortoise = scene.add_object("Tortoise", x=decimal("100.0", METRE), v=decimal("10.0", METRE_PER_SECOND),
                            a=decimal("0.0", METRE_PER_SECOND_SQUARED))
scene.watch_meeting(achilles.id, tortoise.id)
scene.stop_at_time(decimal("30", SECOND))
```

### Sources

Zeno's race, Aristotle's *Physics* VI.9; the series' sum is the calculator's, the project's own arithmetic.
