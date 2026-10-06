**The question.** The same push, 200 N held for 2 s, is given to a 20 kg shopping cart and to a 1000 kg car, both at rest, with nothing else pushing or holding them. How fast is each going when the push stops, and where is each a second later? This is the scenario Tier 1 could not even state (`tests/test_tier1_pushed_cart.py`): kinematics has no word for a push or for heaviness.

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Newton's second law gives each its acceleration, a = F/m: the cart's is 200/20 = **10 m/s²**, the car's 200/1000 = **0.2 m/s²**. The cart reaches 10 m/s at **t = 1 s**, and so does the car reach 0.2 m/s. At 2 s, when the push stops, the cart moves at **20 m/s**, 20 m on, and the car at **0.4 m/s**, 0.4 m on. With no force after that, each keeps its velocity: at 3 s the cart is at 40 m and the car at 0.8 m.

**In the scene.** A flat scene seen from above, x along the road and y across it, stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock). No field is set: on level ground the weights are held by the ground, and neither appears in a scene seen from above. The **Cart**, 20 kg, starts at (0, 0) m and the **Car**, 1000 kg, at (0, 4) m, both at rest; each is a body with a mass, whose acceleration is the net force over its mass. Each has a named force, "push", of (200, 0) N from the start, scheduled to end at 2 s. Two watches, questions the scene asks as it runs, ask when the cart reaches v_x = 10 m/s and when the car reaches v_x = 0.2 m/s. The scene stops at t = 3 s.

**Look.**

*t = 0.* Before any step the readings show each body's net force, (200, 0) N, and the acceleration it gives: (10, 0) m/s² for the cart, (0.2, 0) m/s² for the car. Neither acceleration was typed in: it is read from the forces and the mass, and it cannot be set (T2.7).

*t = 0.5.* The cart is at 1.225 ± 0.025 m (the ± 0.025 m is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included), the calculator's 1.25 m, moving at 5 m/s; the car is at 0.0245 ± 0.0005 m, the calculator's 0.025 m, moving at 0.1 m/s. Euler lags behind by ½·a·t·dt, 0.025 m for the cart, exactly the error it declares.

*t = 1.* The car's 0.2 m/s is noticed in the step ending at 1 s, an event. Its window, the stretch of time it surely lies in, runs from 0.99 s to 1.01 s and holds the calculator's 1 s, so the event is **validated**: its window holds the calculator's moment for it.

*t = 1.01.* The cart's 10 m/s is noticed a step later, since rounding left it a hair below 10 m/s at 1 s. The window, 0.99 s to 1.01 s, holds 1 s: **validated**. Over it the cart is between 4.8014 and 5.1006 m along, which holds the calculator's 5 m.

*t = 2.* The push ends, by the schedule, for both at once. The cart is at 19.9 ± 0.1 m, the calculator's 20 m, at 20 m/s; the car at 0.398 ± 0.002 m, the calculator's 0.4 m, at 0.4 m/s. The net force on each is now zero, and so is each acceleration.

*t = 3.* The cart is at 39.9 ± 0.1 m against the calculator's 40 m, still at 20 m/s; the car at 0.798 ± 0.002 m against 0.8 m, still at 0.4 m/s. Euler's error stopped growing when the force stopped. The scene stops.

**What it shows.** The cause of an acceleration, and what resists it. One push gives the cart fifty times the car's acceleration because the car has fifty times the mass: a = F/m. Mass is inertia, the body's resistance to a change of velocity. Mass times acceleration is the push on each, 20 × 10 = 1000 × 0.2 = 200 N. When the push stops, nothing changes the velocity any more (the first law).

**Try.** Push the car with 10 000 N, fifty times the force for fifty times the mass: it keeps pace with the cart, 20 m/s and 39.9 ± 0.1 m along at 3 s (the calculator's 40 m), and its 0.2 m/s is reached at 0.02 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
cart = scene.add_body(
    "Cart",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("20", KILOGRAM),
)
car = scene.add_body(
    "Car",
    x=Vector2(0.0 * METRE, decimal("4", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1000", KILOGRAM),
)
for body in (cart, car):
    scene.set_force(body.id, "push", Vector2(decimal("200", NEWTON), 0.0 * NEWTON))
    scene.schedule_force(body.id, decimal("2", SECOND), "push", None)
scene.watch_velocity(cart.id, decimal("10", METRE_PER_SECOND), axis=0)
scene.watch_velocity(car.id, decimal("0.2", METRE_PER_SECOND), axis=0)
scene.stop_at_time(decimal("3", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (the same pull of a stretched spring on a ten times larger mass gives a ten times lower acceleration); Newton, *Principia* (1687), Axioms, or Laws of Motion, Law II, in Motte's translation (1729).
