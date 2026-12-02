### The question

Two ships steam at 6 m/s on parallel, opposite courses 30 m apart: Ship A from (0, 0) m along +x, Ship B from (120, 30) m along −x. When are they level, and how close do they come?

### The calculator's answer

They are level along x when 6t = 120 − 6t: at t = 10 s, both at x = 60 m, 30 m apart across. Seen from A, B moves at (−6, 0) − (6, 0) = (−12, 0) m/s and is at (120 − 12t, 30) m: its along part shrinks to zero at 10 s while the across part stays 30 m, so 10 s is also the closest moment.

### In the scene

Ship A and Ship B on their courses, neither accelerating. A watch asks when they meet along x; the run goes on to 20 s. The step is 10 ms.

### Look

At t = 5 s, A is at (30, 0) m and B at (90, 30) m; from A, B is 67.1 m away, closing at 12 m/s.

At t = 10 s, the ships are level at x = 60 m, 30 m apart: the closest they come.

At t = 20 s, they have changed places, A at (120, 0) m and B at (0, 30) m, 123.7 m apart as at the start.

### What it shows

A watch along one axis asks about one component: level along x says nothing of y, and these ships never share a place. Here the relative velocity lies along x, so level and closest coincide; in general the closest moment comes when the relative velocity is square to the line between them, which needs the dot product (A1.6, Tier 3).

### Try

Turn Ship B toward A's course, at (−6, −1) m/s: they are still level at 10 s, 20 m apart, but the closest moment is later, about 10.14 s, at 19.93 m.

### Where the model stops

The ships are points on straight courses (A0.13); real ships passing close feel each other's bow waves.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
ship_a = scene.add_object(
    "Ship A",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("6", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
ship_b = scene.add_object(
    "Ship B",
    x=Vector2(decimal("120", METRE), decimal("30", METRE)),
    v=Vector2(decimal("-6", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.watch_meeting(ship_a.id, ship_b.id, axis=0)
scene.stop_at_time(decimal("20", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector subtraction; the dot product, shown there and deliberately not built here).
