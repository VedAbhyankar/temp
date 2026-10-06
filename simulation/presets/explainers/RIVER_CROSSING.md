**The question.** A boat heads straight across a river 100 m wide, moving at 4 m/s through the water, while the current carries the water downstream at 3 m/s. How fast does it move over the ground, how long does it take to cross, and where does it land? What does someone drifting on a float see?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Over the ground the boat moves at its velocity through the water plus the water's: (0, 4) + (3, 0) = (3, 4) m/s, a speed of **5 m/s**. It crosses when 4t = 100, at **t = 25 s**, **75 m** downstream. A float drifts at the current's (3, 0) m/s, so the boat's velocity seen from it is (3, 4) − (3, 0) = **(0, 4) m/s**: straight across, at 4 m/s.

**In the scene.** A flat scene, x downstream and y across, the far bank at y = 100 m. The **Float** starts at (0, 0) m, moving at (3, 0) m/s, and the **Boat** at (0, 0) m, moving at (3, 4) m/s; neither accelerates. The scene is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock). A watch, a question the scene asks as it runs, asks when the boat reaches y = 100 m, and the scene stops there.

**Look.**

*t = 10.* The float is at (30, 0) m and the boat at (30, 40) m, moving at (3, 4) m/s, 5 m/s. The boat is always level with the float along the river, exactly.

*t = 25.* The far bank is noticed, an event, in the step ending at 25 s. Its window, the stretch of time it surely lies in, runs from 24.99 s to 25.01 s and holds the calculator's 25 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the boat is between 74.97 and 75.03 m downstream. Seen from the float it moves at (0, 4) m/s and is (0, 100) m away. The scene stops.

**What it shows.** Relative velocity is subtraction (T1.10): what the float sees is the boat's velocity minus its own, the Galilean rule. With no acceleration, forward Euler makes no error, and every range here (the interval, value ± radius, that holds every value a number's inputs allow) is rounding alone, about 10⁻¹² m.

**Try.** Double the current to 6 m/s, for the float and the boat both: the crossing still takes 25 s and lands 150 m downstream, and from the float the boat still moves straight across at 4 m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.add_object(
    "Float",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
boat = scene.add_object(
    "Boat",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("3", METRE_PER_SECOND), decimal("4", METRE_PER_SECOND)),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.stop_when(scene.watch_position(boat.id, decimal("100", METRE), axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector subtraction); Galileo, *Dialogue Concerning the Two Chief World Systems*, Second Day (motion shared with a moving ship is not seen aboard it).
