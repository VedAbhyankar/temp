**The question.** Two trains on one track, 300 m apart, run toward each other, one at 20 m/s and the other at 10 m/s. When and where do they meet?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Measure x from the first train's start. Then 20t = 300 − 10t, so **t = 10 s**, at **x = 200 m**: the faster train covers two thirds of the gap. The gap closes at 20 + 10 = 30 m/s, and 300 m / 30 m/s = 10 s.

**In the scene.** The **Eastbound train** at x = 0 m, moving at +20 m/s; the **Westbound train** at x = 300 m, moving at −10 m/s; neither accelerates. One clock steps both every 0.01 s (dt = 0.01 s, one advance of the clock), and a watch, a question the scene asks as it runs, stops the scene when they meet.

**Look.**

*t = 5.* The eastbound train is at 100 m and the westbound at 250 m, 150 m apart. Both positions are exact up to rounding: with no acceleration, Euler's step is the exact motion.

*t = 10.* Both reach 200 m at the step ending at 10.00 s. The meeting is an event, and its window, the stretch of time it surely lies in, runs from 9.99 s to 10.01 s. The window holds the calculator's 10 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the eastbound train lies between 199.8 m and 200.2 m, and the westbound between 199.9 m and 200.1 m.

**What it shows.** A velocity's sign is its direction along the line: −10 m/s is 10 m/s toward −x. The meeting is the root of 20t − (300 − 10t) = 0, and the sum of the two speeds is the rate at which the gap closes. At Tier 0 the trains pass straight through each other: nothing in this tier knows what a collision is.

**Try.** Give the eastbound train an acceleration of 1 m/s²: they meet sooner, at 8.73 s and 212.7 m, the positive root of 0.5t² + 30t = 300. Or start them together and send them apart: the scene never notices a meeting.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.01", SECOND))
eastbound = scene.add_object(
    "Eastbound train",
    x=0.0 * METRE,
    v=decimal("20", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
westbound = scene.add_object(
    "Westbound train",
    x=decimal("300", METRE),
    v=decimal("-10", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
scene.stop_when(scene.watch_meeting(eastbound.id, westbound.id))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 2 (velocity has a sign: one-dimensional motion in both directions).
