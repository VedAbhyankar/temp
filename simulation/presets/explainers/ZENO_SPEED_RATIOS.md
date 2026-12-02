### The question

Achilles runs at 10 m/s from the origin. Four tortoises start 100 m ahead of him, at 5, 2, 1 and 0.1 m/s. When does he reach each, and what do the four times say about Zeno's race?

### The calculator's answer

He meets a tortoise of speed v when 10t = 100 + vt: t = 100 / (10 − v) s, at 20, 12.5, 11.111 and 10.101 s. Zeno's stages form a geometric series of ratio r = v / 10 summing to the same 10 s / (1 − r). As r falls toward 0 the meeting falls toward 10 s, Achilles's time for the first 100 m; as r rises toward 1 it recedes without end.

### In the scene

Achilles at the origin at 10 m/s; four tortoises at 100 m at 5, 2, 1 and 0.1 m/s, each pair with a meeting watch. The run stops at 21 s. The step is 1 ms.

### Look

At t = 10 s, Achilles is at 100 m, and the tortoises at 150, 120, 110 and 101 m.

At t = 10.101 s, he passes the 0.1 m/s tortoise, at 101.01 m.

At t = 11.111 s, the 1 m/s tortoise, at 111.11 m.

At t = 12.5 s, the 2 m/s tortoise, at 125 m.

At t = 20 s, the 5 m/s tortoise, at 200 m; the run stops at 21 s.

### What it shows

Every one of Zeno's races ends, and the ratio r sets when: the series has infinitely many stages and a finite sum, 10 s / (1 − r).

### Try

Set a tortoise to 10 m/s, r = 1: the meeting equation has no root and the watch fires nothing (CHASE_AT_EQUAL_SPEEDS).

### Where the model stops

The runners are points at steady speeds (A0.13).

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
