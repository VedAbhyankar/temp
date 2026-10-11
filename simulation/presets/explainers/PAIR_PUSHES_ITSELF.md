### The question

Two 50 kg carts stand 1 m apart on frictionless ice. The rear one pushes the front one forward with 100 N, and the front one pulls the rear one forward by a rope with 100 N. In our universe each cart also feels the other's reaction, 100 N backward, and nothing moves. Switch the third law off. What does the pair do?

### The calculator's answer

Each cart now feels one force, (100, 0) N forward, and no reaction. Each accelerates at a = F / m = 100 / 50 = 2 m/s². Starting from rest, each moves at v = a t, 2 m/s at 1 s and 4 m/s at 2 s, and has gone ½ a t², 1 m at 1 s and 4 m at 2 s. The gap stays 1 m. The pair's momentum is p = (m₁ + m₂) v = 100 v: 200 kg m/s at 1 s and 400 kg m/s at 2 s. Its kinetic energy, ½ × 100 × v², is 200 J at 1 s and 800 J at 2 s. The two carts gain 200 kg m/s every second, with nothing outside them to push on.

### In the scene

A flat scene seen from above, stepped every 1 ms, with no field. The Rear cart, 50 kg, starts at rest at (0, 0) m and the Front cart, 50 kg, at rest at (1, 0) m. The third law is off (`set_third_law(False)`, A2.19). Two pushes are set as pairs: "rear pushes front", (100, 0) N on the front cart, and "front pushes rear", (100, 0) N on the rear cart; the bent law makes neither reaction. A watch asks when the rear cart reaches v_x = 2 m/s, another when the front one reaches x = 2 m. The scene stops at 2 s.

### Look

At t = 0 s, each cart reads one force of (100, 0) N and an acceleration of (2, 0) m/s². The Laws table says why momentum and energy are not promised: the third law is off.

At t = 1 s, both watches answer near 1 s, each validated: each window holds the calculator's moment, 1 s, for the rear cart's 2 m/s and the front cart's 2 m. The rear cart is at (0.999 ± 0.001, 0) m against the calculator's 1 m, the front one at (1.999 ± 0.001, 0) m against 2 m, both moving at (2, 0) m/s. The system's momentum reads (200, 0) kg m/s and its kinetic energy 200 J.

At t = 2 s, the carts are at 3.998 ± 0.002 m and 4.998 ± 0.002 m against 4 and 5 m, moving at 4 m/s. Momentum reads (400, 0) kg m/s, energy 800 J. The momentum and energy verdicts have read "changes, as the environment allows" since the first step, at 1 ms. The angular momentum about the origin stays zero: every force lies on the x axis.

### What it shows

A machine that pushes on itself goes nowhere in our universe: the push of the rear cart on the front one and the front cart's push back sum to zero inside the pair, so only an outside force can move its centre of mass. Bend the third law and the inside forces no longer cancel: the pair speeds up for ever with no fuel and no outside help, a perpetual motion machine for momentum, and for energy too. Every engine, from the rocket to the walking foot, works by pushing something else the other way.

### Try

Tick "third law" in the toolbar before a run: each cart then feels its own push and the other's reaction, (100, 0) N + (−100, 0) N = 0, and the pair stays where it stands.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
rear = scene.add_body(
    "Rear cart",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("50", KILOGRAM),
)
front = scene.add_body(
    "Front cart",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("50", KILOGRAM),
)
scene.set_third_law(False)
forward = Vector2(decimal("100", NEWTON), 0.0 * NEWTON)
scene.set_force_pair(front.id, rear.id, "rear pushes front", forward)
scene.set_force_pair(rear.id, front.id, "front pushes rear", forward)
scene.watch_velocity(rear.id, decimal("2", METRE_PER_SECOND), axis=0)
scene.watch_position(front.id, decimal("2", METRE), axis=0)
scene.stop_at_time(decimal("2", SECOND))
```

### Sources

Newton, Principia (1687), Law III and Corollary IV (the common centre of gravity of bodies acting on one another does not change its state of motion); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws".
