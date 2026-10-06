**The question.** A 1 kg box on frictionless ice is pulled by two ropes at once, 3 N east and 4 N north. Which way does it go, and how quickly does it speed up? Nearby a 1 kg ring is pulled by the same two ropes and a third, of 5 N, pulling back toward the southwest along (−3, −4).

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Forces add as vectors: (3, 0) + (0, 4) = **(3, 4) N**, of size √(3² + 4²) = 5 N, along the diagonal of the rectangle the two ropes make, 53.13° north of east. So a = **(3, 4) m/s²**, **5 m/s²**. From rest, at 2 s the box moves at (6, 8) m/s, 10 m/s, and is at **(6, 8) m**, 10 m from where it started. On the ring the three forces sum to (3, 0) + (0, 4) + (−3, −4) = **(0, 0)**: it stays where it is.

**In the scene.** A flat scene seen from above, x east and y north, stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock), with no field. The **Box**, 1 kg, is a body with a mass, whose acceleration is the net force over its mass. It starts at rest at (0, 0) m, with forces "east" (3, 0) N and "north" (0, 4) N. The **Ring**, 1 kg, at rest at (6, 0) m, with "east", "north" and "back" (−3, −4) N. Two watches, questions the scene asks as it runs, ask when the box reaches x = 6 m and when it reaches y = 8 m; the scene stops at the second.

**Look.**

*t = 0.* The box's net force reads (3, 4) N and its acceleration (3, 4) m/s²; the ring's net force reads (0, 0) N exactly.

*t = 1.* The box is at (1.485 ± 0.015, 1.98 ± 0.02) m, where each ± is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included. The calculator's is (1.5, 2) m. The box moves at (3, 4) m/s, a speed of 5 m/s. Each axis declares its own Euler error, ½·aᵢ·t·dt.

*t = 2.01.* Both of the box's watches answer in the step ending at 2.01 s, two events: Euler lags, so the box reaches 6 m and 8 m a step late. The window of each, the stretch of time it surely lies in, runs from 1.99 s to 2.02 s and holds the calculator's 2 s, so both events are **validated**: a window holds the calculator's moment for its event. Over it the box is between 5.8804 and 6.1206 m east and between 7.8405 and 8.1609 m north, which holds (6, 8) m. It passes 8 m due north of the ring, which is at (6, 0) m, where it was at every step, exactly. The scene stops.

**What it shows.** Forces are vectors and add as vectors (T2.3): two pulls at right angles act as one pull along the diagonal, Newton's parallelogram of forces. The box moves along that diagonal, each axis taking its own share of the force. Forces that close a triangle when laid head to tail sum to zero, and a body under them is in equilibrium: the first law again.

**Try.** Take the ring's back rope away: the ring then moves exactly as the box does, and at 2 s it is 6 m east and 8 m north of where it started, at (12, 8) m.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
box = scene.add_body(
    "Box",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.set_force(box.id, "east", Vector2(decimal("3", NEWTON), 0.0 * NEWTON))
scene.set_force(box.id, "north", Vector2(0.0 * NEWTON, decimal("4", NEWTON)))
ring = scene.add_body(
    "Ring",
    x=Vector2(decimal("6", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.set_force(ring.id, "east", Vector2(decimal("3", NEWTON), 0.0 * NEWTON))
scene.set_force(ring.id, "north", Vector2(0.0 * NEWTON, decimal("4", NEWTON)))
scene.set_force(ring.id, "back", Vector2(decimal("-3", NEWTON), decimal("-4", NEWTON)))
scene.watch_position(box.id, decimal("6", METRE), axis=0)
scene.stop_when(scene.watch_position(box.id, decimal("8", METRE), axis=1))
```

**Sources.** Newton, *Principia* (1687), Axioms, or Laws of Motion, Corollary I ("A body by two forces conjoined will describe the diagonal of a parallelogram, in the same time that it would describe the sides, by those forces apart", Motte's translation, 1729); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (F = ma as a vector relationship; for a body at rest the forces along x and along y each sum to zero).
