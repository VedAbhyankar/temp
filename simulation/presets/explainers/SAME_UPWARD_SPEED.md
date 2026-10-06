**The question.** Two balls are thrown from the same spot with the same upward speed, 14.7 m/s, one moving along at 5 m/s and the other at 25 m/s. Which lands first?

**The calculator's answer.** Neither. Up, both are the same thrown ball: y = 14.7t − 4.9t², at the top 11.025 m up at 1.5 s, back at y = 0 at **t = 3 s**. What happens along changes where they land, not when: the slow ball at 5 × 3 = **15 m**, the fast one at 25 × 3 = **75 m**.

**In the scene.** A flat scene. The **Slow ball** and the **Fast ball** at (0, 0) m, launched at (5, 14.7) and (25, 14.7) m/s, both with a = (0, −9.8) m/s², stepped every 1 ms. Each has a watch for its landing; the scene stops at the fast ball's.

**Look.**

*t = 1.5.* Both are 11.0323 ± 0.0074 m up (the calculator: 11.025 m), and both v_y ranges hold 0: both at the top together. The slow ball is 7.5 m along, the fast one 37.5 m.

*t = 3.001.* Both landings are noticed in the same step. The window, 2.999 s to 3.003 s, holds the calculator's 3 s for each: **validated**, twice. Over it the slow ball is between 14.995 and 15.015 m along and the fast one between 74.975 and 75.075 m: each holds its calculator's place. The scene stops.

**What it shows.** The independence of the axes (spec, Tier 1). The two balls' heights are not just close: at every step they are the same numbers, bit for bit, because each axis is stepped by itself and the y axis never reads the x axis (T1.2). A ball's motion along does not hurry or delay its fall.

**Try.** Give the slow ball no speed along: it goes straight up and down, Tier 0's thrown ball, and still lands at 3 s, now at x = 0.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
for name, along in (("Slow ball", "5"), ("Fast ball", "25")):
    ball = scene.add_object(
        name,
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal(along, METRE_PER_SECOND), decimal("14.7", METRE_PER_SECOND)),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (the horizontal and vertical motions of a projectile are independent); Galileo, *Two New Sciences*, Fourth Day.
