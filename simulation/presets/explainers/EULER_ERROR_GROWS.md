**The question.** A car sets off from rest at 2 m/s², and the scene steps it every 0.1 s, a step chosen large on purpose. How far is forward Euler's car from the true one at each step, does the error the engine declares cover it, and what happens to it at smaller steps?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The true car is at x = t², reaching 25 m at **t = 5 s** and 100 m at 10 s, moving at 2t m/s. Forward Euler moves the car each step at the velocity the step began with, then raises the velocity by a·dt. Its velocity is exact, 2t. Its position after n steps, at t = n·dt, is a·dt²·(0 + 1 + … + (n − 1)) = ½·a·t·(t − dt): behind the true one by **½·a·t·dt**, an error growing in proportion to the time and to the step. At dt = 0.1 s it is 0.1 m at 1 s, 0.5 m at 5 s and **1 m at 10 s**. Each step leaves out ½·a·dt². This is the declared error, and it is added to the position's range, the interval value ± radius that holds every value the number's inputs allow (T0.12). After n steps the declared radius is n·½·a·dt² = ½·a·t·dt: the error itself.

**In the scene.** The **Car** on a level track at x = 0 m, at rest, a = 2 m/s², stepped every 0.1 s: dt = 0.1 s is the length of one step, one advance of the clock. A watch, a question the scene asks as it runs, asks when it reaches x = 25 m. The scene stops at t = 10 s. Under the graphs, the **Error** tab draws the car's simulated position less the calculator's at every step, with the range the step declared, and the calculator as the zero line; Compare runs the scene at 0.1, 0.05, 0.01 and 0.001 s.

**Look.**

*t = 1.* The car is at 0.9 ± 0.1 m; the calculator says 1 m. The Error tab reads −0.1 ± 0.1 m: behind by 0.1 m, and the declared range reaches exactly to the true position. The velocity's error is −2 × 10⁻¹⁶ m/s, rounding alone.

*t = 5.1.* The 25 m is noticed in the step ending at 5.1 s, a step late, since at 5 s Euler's car is still 0.5 m short, at 24.5 ± 0.5 m. The event's window, the stretch of time it surely lies in, runs from 4.9 s to 5.2 s. It holds the calculator's 5 s, so the event is **validated**: its window holds the calculator's moment for it.

*t = 10.* The car is at 99 ± 1 m against the calculator's 100 m, moving at 20 m/s exactly. The error line in the Error tab has fallen in a straight line to −1 m, and its band's edge has ridden the zero line all the way: the declared error is the error, step for step. The scene stops.

**What it shows.** Forward Euler's error follows a rule: under a constant acceleration it is a straight line, −½·a·t·dt, growing as long as the motion lasts. Halving the step halves it. Compare shows the error at the end, 1 m, 0.5 m, 0.1 m and 0.01 m at 0.1, 0.05, 0.01 and 0.001 s: a hundredth of the step, a hundredth of the error, which is why the other presets step every millisecond or less wherever the motion is fast enough for the error to show. Every position carries its error in its range, and every step is checked against the calculator with it (S0.8).

**Try.** Set the step to 0.001 s: the 25 m is noticed at 5.001 s, and at 10 s the car is at 99.99 ± 0.01 m.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.1", SECOND))
car = scene.add_object(
    "Car",
    x=0.0 * METRE,
    v=0.0 * METRE_PER_SECOND,
    a=decimal("2", METRE_PER_SECOND_SQUARED),
)
scene.watch_position(car.id, decimal("25", METRE))
scene.stop_at_time(decimal("10", SECOND))
```

**Sources.** MIT 18.03 Spring 2010 (Mattuck), Lecture 2, "Euler's Numerical Method for y'=f(x,y)" (the error of Euler's method, in proportion to the step); MIT 8.01 Fall 1999 (Lewin), Lec. 2 (motion under a constant acceleration).
