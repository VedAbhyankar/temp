**The question.** A car pulls away from a standstill, gaining 2 m/s of speed every second. How fast is it going after 10 s, and how far has it gone?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. With v₀ = 0 and a = 2 m/s², v(t) = at = **20 m/s** at t = 10 s, and x(t) = ½at² = **100 m**. Equivalently, v² = v₀² + 2a(x − x₀) gives 400 = 4 × 100.

**In the scene.** The **Car** starts at x = 0 m, at rest, with a = 2 m/s², stepped every 1 ms: dt = 1 ms is the length of one step, one advance of the clock. The scene stops at t = 10 s.

**Look.**

*t = 0.* x = 0 m, v = 0 m/s, each a range of radius zero. A range is the interval, value ± radius, that holds every value the number's inputs allow, rounding included.

*t = 1.* x = 0.9990 m ± 0.0010 m against the calculator's 1.0000 m; v = 2.000 m/s exactly. Euler moves the car through each step at the speed it had when the step began, so the simulation (the scene stepped forward, step by step, by Euler) falls 0.5 × 2 × 1 × 0.001 = 0.001 m behind the calculator.

*t = 5.* x = 24.9950 m ± 0.0050 m (calculator: 25 m), v = 10 m/s. The lag grows in proportion to the time.

*t = 10.* The scene stops at x = 99.9900 m ± 0.0100 m and v = 20.000 m/s. The calculator's 100 m lies exactly at the edge of the range, so the two agree (two ranges agree when they overlap). The declared error, what Euler leaves out of a step, is under constant acceleration the true error, ½·a·t·dt = 0.01 m, so the range is as narrow as the truth allows.

**What it shows.** Under constant acceleration the velocity grows in step with time, and Euler gets it exactly at every step; the position grows as the square of time, and Euler gets it slightly short, by an amount proportional to the step. The area under the velocity graph, a triangle ½ × 10 s × 20 m/s, is the 100 m travelled.

**Try.** Watch the velocity graph: a straight line whose slope is the acceleration. Then set the car's acceleration to 4 m/s² and run: 40 m/s and 200 m at 10 s. Add a position watch at x = 100 m and stop when it fires: the calculator answers √(2 × 100 / 2) = 10 s.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
scene.add_object(
    "Car",
    x=0.0 * METRE,
    v=0.0 * METRE_PER_SECOND,
    a=decimal("2", METRE_PER_SECOND_SQUARED),
)
scene.stop_at_time(decimal("10", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 2 (one-dimensional kinematics, motion under constant acceleration); MIT 18.01 Fall 2006 (Jerison), Lec. 1.
