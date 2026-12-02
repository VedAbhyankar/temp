### The question

Achilles and the tortoise both run at 10 m/s, the tortoise 100 m ahead. Does Achilles ever catch it?

### The calculator's answer

The gap is (100 + 10t) − 10t = 100 m at every moment, so 10t = 100 + 10t has no root. In Zeno's terms every stage takes the same 10 s: the series has ratio 1 and no sum. The meeting time of the general chase, 100 m / (v_A − v_T), recedes without end as v_T reaches v_A.

### In the scene

Achilles at 0 m and the Tortoise at 100 m, both at 10 m/s. A watch asks for the meeting; the run stops at 30 s. The step is 0.01 s.

### Look

At t = 0 s, Achilles is at 0 m and the tortoise at 100 m.

At t = 10 s, Achilles is at 100 m, where the tortoise started, and the tortoise at 200 m.

At t = 30 s, Achilles is at 300 m and the tortoise at 400 m. The watch has fired no event.

### What it shows

Two bodies moving as one have no moment of meeting (A0.19): the gap's rate of change is zero, and the 100 m never shrinks.

### Try

Set the tortoise to 9 m/s and the stop to 120 s: the meeting comes at 100 s. At 9.99 m/s it is 10 000 s away.

### Where the model stops

The two speeds are exactly equal forever (A0.13).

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
