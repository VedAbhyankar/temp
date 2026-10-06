**The question.** A ball is let go from rest 20 m above the ground. When does it land, and how fast is it going then?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Take up as +x, the ground as x = 0, and the acceleration as a = −9.8 m/s². The closed form x(t) = x₀ + v₀t + ½at² gives 0 = 20 − 4.9t², so t = √(2h/g) = √(40/9.8) = **2.0203 s**. The equation's other root, −2.0203 s, is when a ball on the same arc, rising, would have passed the ground. The velocity then is v = v₀ + at = **−19.799 m/s**, which is √(2gh), downward.

**In the scene.** The **Ball** starts at x = 20 m, at rest, with a = −9.8 m/s², stepped every 1 ms by forward Euler: dt = 1 ms is the length of one step, one advance of the clock. A watch, a question the scene asks as it runs, asks when the ball reaches x = 0 m, and the scene stops there. After every step the scene checks the ball against the calculator.

**Look.**

*t = 0.* x = 20 m, v = 0 m/s, each a range of radius zero. A range is the interval, value ± radius, that holds every value the number's inputs allow, rounding included. Nothing has been computed yet, and the simulation (the scene stepped forward, step by step, by Euler) and the calculator agree exactly: two ranges agree when they overlap.

*t = 1.* The ball is at 15.1049 m ± 0.0049 m; the calculator says 15.1000 m. Each Euler step moves the ball at the speed the step began with, a little slow for a ball that is speeding up, so the ball lags. The particle declares that lag, the error Euler leaves out of a step, in its range: ½ × 9.8 m/s² × 1 s × 0.001 s = 0.0049 m. The velocity, −9.800 m/s, has no lag at all.

*t = 2.* The ball is at 0.4098 m ± 0.0098 m, against the calculator's 0.4000 m. The lag has doubled with the time, as ½·|a|·t·dt says it must.

*t = 2.021.* The step ending here takes the ball's nominal height below zero, to −0.0039 m, so the scene notices the landing, an event, and stops. The event's window, the stretch of time it surely lies in, runs from 2.020 s to 2.022 s: from the last step at which the whole range of the height was above the ground to the first at which all of it was below, found by running a copy ahead. The calculator's 2.020305 s lies inside, so the landing is **validated**: an event is validated when its window holds the calculator's moment for it. Over the window the velocity lies between −19.8156 and −19.7960 m/s, which holds both the calculator's −19.799 m/s and the spec's −19.8 m/s.

**What it shows.** Galileo's uniformly accelerated motion: the velocity gains 9.8 m/s every second, and the height falls as the square of the time. The landing time grows as √h, so a ball dropped from four times as high takes twice as long. Forward Euler notices the landing late, because it lags behind the falling ball and because it only looks at the end of each step. Its error is declared in the ranges: every reported number carries a range that provably holds the exact motion.

**Try.** In the Time panel, set the step to 0.01 s and run again. The landing is noticed at 2.03 s, the window widens, and it still holds 2.0203 s. Then edit the ball's starting height to 80 m: it lands at 4.04 s, twice the time for four times the height.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
ball = scene.add_object(
    "Ball",
    x=decimal("20", METRE),
    v=0.0 * METRE_PER_SECOND,
    a=decimal("-9.8", METRE_PER_SECOND_SQUARED),
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 1 (units, measurement, dimensional analysis) and Lec. 2 (one-dimensional kinematics); MIT 18.01 Fall 2006 (Jerison), Lec. 1 (velocity as the derivative of position).
