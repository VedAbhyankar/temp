**The question.** An astronaut floats at rest 20 m from her space station, her tether cut. There is nothing to push against, and swimming motions do nothing. She holds a 2 kg wrench. How does she get home, and how long does it take?

**The calculator's answer.** She throws the wrench away from the station. Her hand pushes the wrench with 100 N for 0.2 s, and the wrench pushes her back with 100 N for the same time: equal and opposite impulses of **20 N s** (A2.18, A4.2). The wrench, 2 kg, leaves at 20 / 2 = **10 m/s**; she, 100 kg, drifts toward the station at 20 / 100 = **0.2 m/s**. The pair's momentum is zero before the throw and 2 × 10 − 100 × 0.2 = 0 after it. During the throw she accelerates at 1 m/s² and covers ½ × 1 × 0.2² = 0.02 m; the remaining 19.98 m at 0.2 m/s take 99.9 s, so she reaches the station at **100.1 s**. The station, 420 t, is too far for the throw to touch it.

**In the scene.** A flat scene with no field, stepped every 0.02 s. The **Station**, 420 000 kg, rests at (−20, 0) m. The **Astronaut**, 100 kg, and the **Wrench**, 2 kg, rest together at the origin. A pair of forces *throw*, (100, 0) N on the wrench and (−100, 0) N on the astronaut, acts until 0.2 s. The scene stops when the astronaut meets the station along x.

**Look.**

*t = 0.02.* The throw has begun. The Laws table reads momentum *kept*, its reason "every push between two bodies is a pair, equal and opposite", and energy *changes, as the environment allows*: the throw does work on both bodies, 100 J on the wrench and 2 J on the astronaut by the end of it, from her muscles.

*t = 0.2.* The throw ends: the wrench moves at (10, 0) m/s and the astronaut at (−0.2, 0) m/s. The system's momentum reads (0, 0) kg m/s, kept.

*t = 100.12.* The scene stops one step after the astronaut meets the station: the event's window, 100.08 to 100.14 s, holds the calculator's 100.1 s, *validated*. The wrench is 1000.1 ± 0.1 m away, still at 10 m/s.

**What it shows.** A body can change its momentum only by giving momentum to something else. The astronaut buys 20 kg m/s toward home by sending 20 kg m/s the other way with the wrench; a rocket does the same with its exhaust, a gram at a time. The centre of mass of astronaut and wrench stays at the origin throughout.

**Try.** Make the throw 200 N, `scene.set_force_pair(wrench.id, astronaut.id, "throw", Vector2(decimal("200", NEWTON), 0.0 * NEWTON))`: the wrench leaves at 20 m/s, the astronaut drifts at 0.4 m/s, and she is home at 50.1 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.02", SECOND))
at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
station = scene.add_body(
    "Station",
    x=Vector2(decimal("-20", METRE), 0.0 * METRE),
    v=at_rest,
    mass=decimal("420000", KILOGRAM),
)
astronaut = scene.add_body(
    "Astronaut",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=at_rest,
    mass=decimal("100", KILOGRAM),
)
wrench = scene.add_body(
    "Wrench",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=at_rest,
    mass=decimal("2", KILOGRAM),
)
throw = Vector2(decimal("100", NEWTON), 0.0 * NEWTON)
scene.set_force_pair(wrench.id, astronaut.id, "throw", throw)
scene.schedule_force_pair(wrench.id, astronaut.id, decimal("0.2", SECOND), "throw", None)
scene.stop_when(scene.watch_meeting(astronaut.id, station.id, axis=0))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (conservation of momentum) and Lecture 17 (impulse; rockets).
