### The question

Achilles runs at 10 m/s from the origin. Four tortoises start 100 m ahead of him, at 5, 2, 1 and 0.1 m/s. When does he reach each of them, and what do the four meeting times say about Zeno's race?

### The calculator's answer

Achilles meets a tortoise at speed v when 10 t = 100 + v t, so the meeting is at t = 100 / (10 − v) s. The four meetings fall at 20, 12.5, 11.111 and 10.101 s. As v falls toward 0 the meeting falls toward 10 s, the time Achilles needs for the first 100 m. With r = v / 10 the stages of Zeno's race leave gaps of 100 r^k m; those of at least 1 mm number 17, 8, 6 and 3 for r = 0.5, 0.2, 0.1 and 0.01 (worked by hand from the stage gaps).

### In the scene

Achilles stands at the origin at 10 m/s. Four tortoises stand 100 m ahead, at 5, 2, 1 and 0.1 m/s, and each pair has a meeting watch. The clock steps every 0.001 s and the scene stops at 21 s. No body accelerates.

### Look

At t = 10 s Achilles stands at 100 m, and the tortoises at 150, 120, 110 and 101 m: each is 100 m + v t, read from the run's traces to within 1e-10 m.

At t = 10.101 s the race with r = 0.01 is met, at 101.01 m. The windows of the four meetings are 20 ± 0.0011 s, 12.5 ± 0.0011 s, 11.1115 ± 0.00051 s and 10.1015 ± 0.00051 s.

At t = 11.111 s the race with r = 0.1 is met, at 111.11 m.

At t = 12.5 s the race with r = 0.2 is met, at 125 m.

At t = 20 s the race with r = 0.5 is met, at 200 m, and the run stops at 21 s.

### What it shows

The meeting times fall toward 10 s as r falls toward 0. Zeno's stages form a geometric series of ratio r, and their sum is the finite meeting time 100 / (10 − v) s: the series has infinitely many stages and a finite total. Each meeting is validated by the run within its window.

### Try

Set the tortoise to 10 m/s, so r = 1. The calculator's equation 10 t = 100 + 10 t has no root, and the watch refuses, as CHASE_AT_EQUAL_SPEEDS does.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
achilles = scene.add_object("Achilles", x=decimal("0.0", METRE), v=decimal("10.0", METRE_PER_SECOND), a=decimal("0.0", METRE_PER_SECOND_SQUARED))
for name, speed in (("Tortoise r=0.5", "5.0"), ("Tortoise r=0.2", "2.0"), ("Tortoise r=0.1", "1.0"), ("Tortoise r=0.01", "0.1")):
    tortoise = scene.add_object(name, x=decimal("100.0", METRE), v=decimal(speed, METRE_PER_SECOND), a=decimal("0.0", METRE_PER_SECOND_SQUARED))
    scene.watch_meeting(achilles.id, tortoise.id)
scene.stop_at_time(decimal("21", SECOND))
```

### Sources

Zeno's race of Achilles and the tortoise, as Aristotle reports it (*Physics* VI.9, 239b). The speeds are labelled assumptions chosen so that the ratios r span two decades; the millimetre cut for the stages is labelled too.
