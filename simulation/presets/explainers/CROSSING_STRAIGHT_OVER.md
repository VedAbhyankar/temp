**The question.** The river of *Crossing a river* again: 100 m wide, with a current of 3 m/s. This boat moves at 5 m/s through the water, and it must land straight across from where it starts. Which way does it head, how long does it take, and what does a float drifting with the current see?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. To land straight across, its velocity over the ground must have no part along the river, so its velocity through the water must cancel the current's (3, 0) m/s. At 5 m/s through the water that is (−3, 4) m/s: heading upstream 3 m for every 4 m across, since 3² + 4² = 5². Over the ground it moves at (−3, 4) + (3, 0) = **(0, 4) m/s**. It crosses in 100 / 4 = **25 s** and lands at **(0, 100) m**, straight across. The float moves with the water, so it sees (0, 4) − (3, 0) = **(−3, 4) m/s, 5 m/s**: the boat's velocity through the water.

**In the scene.** A flat scene, x downstream and y across. The **Float** starts at (0, 0) m, moving at the current's (3, 0) m/s. The **Boat** starts at (0, 0) m, moving at (−3, 4) + (3, 0) m/s, a sum the code writes out. Neither accelerates. The scene is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock). A watch, a question the scene asks as it runs, asks when the boat reaches y = 100 m, and the scene stops there.

**Look.**

*t = 10.* The float is at (30, 0) m and the boat at (0, 40) m. Seen from the float, the boat is at (−30, 40) m, 50 m away, moving at (−3, 4) m/s, 5 m/s.

*t = 25.* The far bank is noticed in the step ending at 25 s, an event. Its window, the stretch of time it surely lies in, runs from 24.99 s to 25.01 s and holds 25 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the boat is between 99.96 and 100.04 m across, and at x = 0 exactly, as it was all the way over. Seen from the float it is at (−75, 100) m, 125 m away, still moving at (−3, 4) m/s. The scene stops.

**What it shows.** Velocities add (T1.10): the boat over the ground moves at its velocity through the water plus the water's. Compare *Crossing a river*, where the boat heads straight across at 4 m/s through the water and lands 75 m downstream. Both crossings take 25 s, because only the part across, 4 m/s in both, carries the boat over. Heading upstream spends the boat's extra speed on cancelling the current.

**Try.** Head upstream less, at (−2, 4) m/s through the water. Over the ground it moves at (1, 4) m/s: the crossing still takes 25 s, and it lands at (25, 100) m, 25 m downstream. The float sees (−2, 4) m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
current = Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
through_the_water = Vector2(decimal("-3", METRE_PER_SECOND), decimal("4", METRE_PER_SECOND))
scene.add_object(
    "Float",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=current,
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
boat = scene.add_object(
    "Boat",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=through_the_water + current,
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.stop_when(scene.watch_position(boat.id, decimal("100", METRE), axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector addition and subtraction).
