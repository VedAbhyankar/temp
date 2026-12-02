### The question

A speeder doing 30 m/s passes a parked police car, which sets off at that moment with a steady 3 m/s². When and where does it draw level, and how fast is it going then?

### The calculator's answer

Put both cars on one line, x = 0 at the place of the passing, t = 0 at its moment. The speeder moves steadily, x_S = 30t; the police car starts from rest, x_P = ½ × 3 t² = 1.5t² (x in metres, t in seconds). They are level where the two positions are equal:

1.5t² = 30t,  so  t (1.5t − 30) = 0.

One root, t = 0, is the passing itself. The other is t = 20 s, at 30 × 20 = 600 m. The police car is then doing 3 × 20 = 60 m/s, twice the speeder's speed. Twice is no accident: starting from rest under constant acceleration, its average speed is half its final speed, and to cover the speeder's 600 m in the speeder's 20 s it must average the speeder's 30 m/s.

The gap x_S − x_P = 30t − 1.5t² is widest where its rate of change is zero: 30 − 3t = 0, at t = 10 s, when the two cars have the same speed. The gap is then 300 − 150 = 150 m.

### In the scene

The Police car stands at x = 0 m with a = 3 m/s²; the Speeder passes x = 0 m at 30 m/s and keeps that speed. One clock steps both every 0.01 s. A watch asks when they meet, and the run stops there. Starting side by side is no meeting: a meeting is a crossing, one car passing from behind the other to ahead of it.

### Look

At t = 0 s, the two cars are side by side, the police car at rest, the speeder at 30 m/s.

At t = 10 s, the speeder is at 300 m and the police car at 150 m, doing 30 m/s, the speeder's speed. The gap, 150 m, is at its widest; from now on the police car gains.

At t = 20.01 s, the police car draws level and the run stops. The watch places the meeting between 19.99 s and 20.03 s, around the 20 s worked out above; the police car reads 600.3 m and 60.03 m/s at the step that noticed it.

### What it shows

A meeting is a root of x_P(t) − x_S(t) = 0, and a widest gap is a zero of its derivative, the moment the two speeds are equal. Both cars run on one clock, so every reading is taken at one shared moment (A0.1).

### Try

Give the speeder a 100 m head start (x = 100 m). The meeting is the positive root of 1.5t² = 100 + 30t: t = 22.91 s, at 787.3 m. The run stops at 22.92 s with the police car at 787.6 m.

Make the police car accelerate at 1.5 m/s². It takes twice as long, 40 s, and goes twice as far, 1200 m, reaching the same 60 m/s.

### Where the model stops

The police car keeps its 3 m/s² up to 60 m/s, 216 km/h, and beyond (A0.14); a real car's acceleration falls away long before that.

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
