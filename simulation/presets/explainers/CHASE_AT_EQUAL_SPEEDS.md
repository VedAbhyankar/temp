### The question

Achilles and the tortoise both run at 10 m/s, the tortoise 100 m ahead. Does Achilles ever catch it?

### The calculator's answer

Achilles is at x_A = 10t, the tortoise at x_T = 100 + 10t (x in metres, t in seconds). The gap between them is

x_T − x_A = 100 + 10t − 10t = 100 m

at every moment. The meeting equation 10t = 100 + 10t reduces to 0 = 100, which no t satisfies. In Zeno's terms, each stage takes as long as the one before, 10 s, and covers 100 m: the series of stage times has ratio 1, its terms never shrink, and its sum grows without bound.

For the chase at different speeds the meeting time is t = 100 m / (v_A − v_T). As v_T approaches v_A, the denominator approaches zero and the meeting recedes without end; at v_T = v_A it is gone.

### In the scene

Achilles at 0 m and the Tortoise at 100 m, both moving at 10 m/s, neither speeding up. A watch asks when they meet; the run stops at 30 s. The step is 0.01 s.

### Look

At t = 0 s, Achilles is at 0 m and the tortoise at 100 m.

At t = 10 s, Achilles is at 100 m, where the tortoise started, and the tortoise at 200 m: the gap is still 100 m.

At t = 30 s, Achilles is at 300 m and the tortoise at 400 m. The watch has fired no event.

### What it shows

Two bodies moving as one have no moment of meeting (A0.19): the gap's rate of change is zero, and the gap is the same 100 m at every moment. A chase closes only when the chaser is faster, and it closes at the difference of the speeds.

### Try

Set the tortoise to 9 m/s: the gap closes at 1 m/s and the meeting comes at 100 s, past the stop at 30 s; set the stop to 120 s to see it. Set the tortoise to 9.99 m/s: the meeting is 10 000 s away. Set it to 11 m/s: the gap grows by 1 m every second, and no stop time will show a meeting.

### Where the model stops

The two speeds are exactly equal and stay so forever (A0.13); two real runners at "the same" speed drift apart or together by small differences, and the gap does not stay fixed.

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
