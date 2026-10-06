**The question.** Two ships steam at 6 m/s on parallel, opposite courses 30 m apart. Ship A starts from (0, 0) m heading along +x; Ship B starts from (120, 30) m heading along −x. When are they level with each other, and how close do they come?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The ships are level along x when 6t = 120 − 6t: at **t = 10 s**, both at **x = 60 m**. Their y values never change, 0 and 30 m, so being level along x is not meeting: the ships are **30 m apart**. Seen from A, B moves at (−6, 0) − (6, 0) = (−12, 0) m/s, straight along x, and is at (120 − 12t, 30) m. Its along part shrinks to zero at 10 s and then grows again, while its across part stays 30 m. So 10 s is also their closest moment.

**In the scene.** A flat scene. **Ship A** starts at (0, 0) m, moving at (6, 0) m/s, and **Ship B** at (120, 30) m, moving at (−6, 0) m/s; neither accelerates. The scene is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock). A watch, a question the scene asks as it runs, asks when they meet along x. The scene runs on to 20 s, so the reader sees them pass.

**Look.**

*t = 5.* A is at (30, 0) m and B at (90, 30) m. Seen from A, B is at (60, 30) m, 67.082 m away, moving at (−12, 0) m/s.

*t = 10.* The meeting along x is noticed in the step ending at 10 s, an event. Its window, the stretch of time it surely lies in, runs from 9.99 s to 10.01 s and holds the calculator's 10 s, so the event is **validated**: its window holds the calculator's moment for it. Over it both ships are between 59.94 and 60.06 m along, which holds 60 m. A is at y = 0 and B at y = 30 m, exactly. Seen from A, B is at (0, 30) m, 30 m away: the closest they come.

*t = 20.* A is at (120, 0) m and B at (0, 30) m. They have changed places and are 123.693 m apart, as at the start. The scene stops.

**What it shows.** A watch along an axis asks about one component. "Ship A meets Ship B along x" means that their x coordinates are equal, which says nothing about their y coordinates, and these two are never in one place. Their relative velocity lies along x, so the moment they are level along x is also their closest. In general it is not. The closest approach comes when the relative velocity is square to the line between them, and saying "square to" takes a dot product, which is Tier 3's (T1.3). Tier 1 can read the distance between two bodies at any moment, in the Relative motion readings, but no watch asks when it is least.

**Try.** Turn Ship B in toward A's course, at (−6, −1) m/s. They are still level along x at 10 s, now 20 m apart, but that is not their closest moment. Step on to 10.14 s: they are 19.931 m apart, closer than when level, and closer than at any other step. Finding that moment without stepping needs the dot product.

**Build it yourself.**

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

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector subtraction; the dot product, shown there and deliberately not built here).
