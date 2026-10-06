**The question.** A speeder doing 30 m/s passes a parked police car, which sets off at that moment with a steady 3 m/s². When and where does it draw level, and how fast is it going then?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Set the police car's position equal to the speeder's: 1.5t² = 30t, so t = 0, the passing, or **t = 20 s**. They are level at 30 × 20 = **600 m**, and the police car is doing 3 × 20 = **60 m/s**, twice the speeder's speed. Starting from rest, it has covered the same distance in the same time, so its average speed must equal the speeder's 30 m/s.

**In the scene.** The **Police car** at x = 0, at rest, a = 3 m/s²; the **Speeder** at x = 0, at 30 m/s, a = 0. One clock steps both every 0.01 s: dt = 0.01 s is the length of one step, one advance of the clock. A watch, a question the scene asks as it runs, asks when they meet, and the scene stops there. The answer to a watch is an event, and an event is a crossing, so starting side by side is no meeting.

**Look.**

*t = 10.* The speeder is 300 m on and the police car 149.85 m ± 0.15 m, where the calculator says 150 m. The ± 0.15 m is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included. The police car is doing 30 m/s now, the speeder's speed, and the gap between them is at its widest, 150 m.

*t = 20.01.* The police car's nominal position passes the speeder's at the step ending here. The event's window, the stretch of time it surely lies in, runs from 19.99 s to 20.03 s. It holds the calculator's 20 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the police car's position lies between 598.80 m and 601.80 m, and holds 600 m; its velocity, 59.97 to 60.09 m/s, holds 60 m/s.

**What it shows.** Two bodies run on one clock, so every reading is taken at one shared moment (the spec's A4). A meeting is a moment at which two positions are equal, a root of x₁(t) − x₂(t) = 0. The gap is widest when the two velocities are equal, at 10 s, the moment its derivative is zero.

**Try.** Give the speeder a 100 m head start (x = 100 m): the police car catches up at 22.91 s, 787.3 m on, the positive root of 1.5t² = 100 + 30t. Make the police car accelerate at 1.5 m/s²: it takes twice as long, 40 s, and twice as far, 1200 m.

**Build it yourself.**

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

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 2; MIT 18.01 Fall 2006 (Jerison), Lec. 1 (a maximum where the derivative is zero).
