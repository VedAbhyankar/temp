**The question.** A 1 kg probe glides along x at 10 m/s. From t = 2 s to t = 7 s a 2 N push acts on it sideways, along y, square to the way it moves. Does a sideways push do work?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Yes, through the sideways motion it causes. From 2 s, a_y = 2 m/s², so by 7 s the probe has moved 25 m sideways and moves at (10, 10) m/s. The push's work is F · d = (0, 2) N · (50, 25) m = **50 J**: 2 N over the 25 m along it, and nothing over the 50 m along x. The kinetic energy grows from ½ × 10² = 50 J to ½ × (10² + 10²) = **100 J**, by 50 J. Force times distance moved would be 2 N × 55.9 m = 111.8 J. That is wrong, because most of the motion is not along the force. At first the push is square to the velocity, so its power, F · v = 2 N × v_y, is zero. It grows as v_y does, to 20 W at 7 s.

**In the scene.** A flat scene with no field. The **Probe**, 1 kg, is a body with a mass, whose acceleration is the net force over its mass. It starts at (0, 0) m, moving at (10, 0) m/s. Two changes of a named force are scheduled: push = (0, 2) N at 2 s, and the push ended at 7 s. A watch, a question the scene asks as it runs, asks when v_y reaches 5 m/s. The scene stops at t = 12 s. It is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock).

**Look.**

*t = 2.01.* The first step of the push gives v = (10, 0.02) m/s. The power is 0.04 W, F · v = 2 N × 0.02 m/s: the push, square to the 10 m/s along x, works only on the sideways speed it has made.

*t = 4.51.* v_y = 5 m/s is noticed, an event. Its window, the stretch of time it surely lies in, runs from 4.49 s to 4.51 s and holds 4.5 s, so the event is **validated**: its window holds the calculator's moment for it. At 4.5 s the readings give 62.5 J of kinetic energy, 12.5 J more than at the start. The push has done 12.45 ± 0.05 J of work (the ± is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included), over Euler's 6.225 ± 0.025 m sideways, and its power is 10 W.

*t = 7.* The push has ended. The probe is at (70, 24.95 ± 0.05) m, moving at (10, 10) m/s, 14.1421 m/s, with **100 J** of kinetic energy. The push did **49.9 ± 0.1 J** of work, which holds 50 J.

*t = 12.* The probe is at (120, 74.95 ± 0.05) m with its 100 J: with no force there is no work and no change. The scene stops.

**What it shows.** Work is F · d, the force dotted with the displacement; force times distance travelled would be wrong. A force square to the motion does no work at that moment, since its power is zero. But it turns the velocity toward itself, and from then on part of the motion is along it. The kinetic energy grows only through the sideways component of the velocity: the 50 J along x never changes.

**Try.** Push along x instead, (2, 0) N from 2 s to 7 s. The same force for the same time now does 149.9 ± 0.1 J of work, which holds 150 J, because the probe moves 75 m along it. The probe ends moving at 20 m/s with 200 J, and the v_y watch is never answered.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
probe = scene.add_body(
    "Probe",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.schedule_force(
    probe.id, decimal("2", SECOND), "push", Vector2(0.0 * NEWTON, decimal("2", NEWTON))
)
scene.schedule_force(probe.id, decimal("7", SECOND), "push", None)
scene.watch_velocity(probe.id, decimal("5", METRE_PER_SECOND), axis=1)
scene.stop_at_time(decimal("12", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (work as the dot product of force and displacement); Lecture 3, "Vectors" (the dot product); Daniel Shiffman, *The Nature of Code* (2024), Chapter 5, "Autonomous Agents", section "The Dot Product".
