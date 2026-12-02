### The question

A speeder doing 30 m/s passes a parked police car, which sets off at that moment with a steady 3 m/s². When and where does it draw level, and how fast is it going then?

### The calculator's answer

The speeder is at 30t, the police car at 1.5t² (metres, seconds). They are level when 1.5t² = 30t: at t = 0, the passing, and at t = 20 s, at 600 m. The police car is then doing 60 m/s, twice the speeder's speed, since from rest its average speed is half its final one and must equal the speeder's 30 m/s. The gap 30t − 1.5t² is widest when its rate 30 − 3t is zero: at 10 s, 150 m, when the two speeds are equal.

### In the scene

The Police car stands at 0 m with a = 3 m/s²; the Speeder passes it at 30 m/s. A watch stops the run when they meet; starting side by side is no meeting. The step is 0.01 s.

### Look

At t = 0 s, the cars are side by side, the police car at rest.

At t = 10 s, the speeder is at 300 m and the police car at 150 m, doing 30 m/s: the gap of 150 m is at its widest, and from here the police car gains.

At t = 20.01 s, the police car draws level at 600.3 m, doing 60.03 m/s, and the run stops. The watch places the meeting between 19.99 s and 20.03 s, around the calculator's 20 s.

### What it shows

A meeting is a root of x_P − x_S = 0, and the widest gap is where the two velocities are equal. Both cars run on one clock (A0.1).

### Try

Give the speeder a 100 m head start: the meeting moves to 22.91 s, at 787.3 m. Halve the police car's acceleration to 1.5 m/s²: 40 s and 1200 m, at the same 60 m/s.

### Where the model stops

The police car keeps 3 m/s² up to 216 km/h and beyond (A0.14).

### Build it yourself

```python
scene.set_step_size(decimal("0.01", SECOND))
police = scene.add_object(
    "Police car",
    x=0.0 * METRE,
    v=0.0 * METRE_PER_SECOND,
    a=decimal("3", METRE_PER_SECOND_SQUARED),
)
speeder = scene.add_object(
    "Speeder",
    x=0.0 * METRE,
    v=decimal("30", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
scene.stop_when(scene.watch_meeting(police.id, speeder.id))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2; MIT 18.01 Fall 2006 (Jerison), Lec. 1 (a maximum where the derivative is zero).
