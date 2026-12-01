### The question

Achilles runs at 10 m/s from the origin. A tortoise starts 100 m ahead at 1 m/s and gains speed at 0.1 m/s². Where and when does Achilles meet it, and what happens after?

### The calculator's answer

The tortoise's place is x = 100 + t + 0.05 t² m. The gap between the tortoise and Achilles is 100 − 9 t + 0.05 t² m, zero where t² − 180 t + 2000 = 0, that is at t = 90 ± √6100 s: t = 11.8975 s and t = 168.1025 s (worked by hand from the quadratic). The gap is positive before the first root, negative between the roots, and positive after the second.

### In the scene

Achilles at the origin at 10 m/s with no acceleration. The tortoise at 100 m, at 1 m/s with a = 0.1 m/s². The clock steps every 0.001 s; one meeting watch; the scene stops at 200 s, so that the second meeting falls inside the run.

### Look

At t = 10 s Achilles stands at 100 m and the tortoise at 115 m (the run's trace reads 114.9995 m; the hand value is 115 m).

At t = 11.8975 s the first meeting: both stand at 118.975 m, and the tortoise moves at 2.19 m/s. The run's window is 11.8975 ± 0.00051 s.

At t = 100 s Achilles stands at 1000 m, and the tortoise at 700 m (hand: 100 + 100 + 500).

At t = 168.1025 s the second meeting: the tortoise moves at 17.81 m/s and passes Achilles. The run's window is 168.103 ± 0.0021 s, and the calculator gives 168.102 ± 0.0005 s.

At t = 200 s the run stops: Achilles at 2000 m, the tortoise at 2300 m moving at 21 m/s.

### What it shows

The gap is a parabola: the tortoise's acceleration bends its line of places, and the gap changes sign twice, so the tortoise is caught and then catches Achilles again. The quadratic's two roots are both events, and the run validates both.

### Try

Set the tortoise's acceleration to 0.2 m/s². The gap becomes 0.1 t² − 9 t + 100 = 0, with roots (9 ∓ √41) / 0.2, that is 12.98 s and 77.02 s (worked by hand; not run).

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
achilles = scene.add_object("Achilles", x=decimal("0.0", METRE), v=decimal("10.0", METRE_PER_SECOND), a=decimal("0.0", METRE_PER_SECOND_SQUARED))
tortoise = scene.add_object("Tortoise", x=decimal("100.0", METRE), v=decimal("1.0", METRE_PER_SECOND), a=decimal("0.1", METRE_PER_SECOND_SQUARED))
scene.watch_meeting(achilles.id, tortoise.id)
scene.stop_at_time(decimal("200", SECOND))
```

### Sources

Zeno's chase, as in ZENO_SPEED_RATIOS (Aristotle, *Physics* VI.9, 239b). The tortoise's acceleration of 0.1 m/s² is a labelled assumption, small enough that the first meeting stays near Zeno's 11 s.
