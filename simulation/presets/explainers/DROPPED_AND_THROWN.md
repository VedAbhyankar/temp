**The question.** A ball is let go from 20 m at the moment another is thrown straight up from the ground at 20 m/s. When and where do they meet?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The dropped ball is at 20 − 4.9t², the thrown one at 20t − 4.9t². The −4.9t² is the same in both and drops out of the difference: 20 − 20t = 0, so **t = 1 s**. They meet 20 − 4.9 = **15.1 m** up, the dropped ball falling at 9.8 m/s and the thrown one still rising at 20 − 9.8 = 10.2 m/s. The gap closes at a steady 20 m/s, exactly as if neither ball were falling.

**In the scene.** The **Dropped ball** starts at x = 20 m, at rest, and the **Thrown ball** at x = 0 m, rising at 20 m/s. Both have a = −9.8 m/s², entered as one and the same −9.8. One clock steps both every 1 ms (dt = 1 ms, one advance of the clock), and a watch, a question the scene asks as it runs, stops the scene when they meet.

**Look.**

*t = 0.5.* The dropped ball is at 18.7775 m and the thrown one at 8.7775 m (calculator: 18.775 m and 8.775 m): 10 m apart, half the gap gone in half the time, and both lagging by the same 0.00245 m.

*t = 1.* Both reach 15.1049 m at the step ending at 1.000 s. The calculator says 15.1 m. Both balls run high by the same Euler lag, so the gap between them is exact, and the meeting is noticed at 1.000 s itself. The meeting is an event, and its window, the stretch of time it surely lies in, runs from 0.999 s to 1.001 s. The window holds 1 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the dropped ball's velocity lies between −9.8098 and −9.7902 m/s, and the thrown ball's between 10.1902 and 10.2098 m/s.

**What it shows.** A shared acceleration cancels from the difference between two motions: relative to each other, freely falling bodies move uniformly. The calculator must know that both balls are given the same −9.8, and it does: one number less itself is exactly zero (T0.17). Were the two accelerations equal only within rounding, the calculator could not say whether the gap moves along a line or a parabola, and it would refuse to guess.

**Try.** Throw the second ball at 10 m/s instead: they meet at t = 2 s, by which time the dropped ball is 19.6 m down, at 0.4 m. Throw it at 5 m/s: they would meet at t = 4 s, 58.4 m below the ground, so the dropped ball has passed x = 0 by then. Tier 0's ground stops nothing.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
dropped = scene.add_object(
    "Dropped ball",
    x=decimal("20", METRE),
    v=0.0 * METRE_PER_SECOND,
    a=decimal("-9.8", METRE_PER_SECOND_SQUARED),
)
thrown = scene.add_object(
    "Thrown ball",
    x=0.0 * METRE,
    v=decimal("20", METRE_PER_SECOND),
    a=decimal("-9.8", METRE_PER_SECOND_SQUARED),
)
scene.stop_when(scene.watch_meeting(dropped.id, thrown.id))
```

**Sources.** Galileo, *Two New Sciences* (1638), Third Day, "Naturally Accelerated Motion" (every falling body gains speed alike); MIT 8.01 Fall 1999 (Lewin), Lec. 2.
