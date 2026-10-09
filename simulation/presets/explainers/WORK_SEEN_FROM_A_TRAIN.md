**The question.** A thrower on a platform pushes a 2 kg ball forward with 100 N for 0.2 s. A second thrower, standing on a 40 t train running past at 30 m/s, gives a 2 kg ball the same push. Seen from the platform, how much work does each push do? Both balls gain the same 10 m/s, so is the work the same?

**The calculator's answer.** No. Each push gives its ball 100 N / 2 kg = 50 m/s² for 0.2 s, so each gains 10 m/s. The platform ball moves ½ × 50 × 0.2² = **1 m** during the push, and the push does 100 N × 1 m = **100 J**, its kinetic energy going from 0 to ½ × 2 × 10² = 100 J. The train's ball moves 30 × 0.2 + 1 = **7 m** during the same push, so the same force does **700 J** on it, and its kinetic energy goes from ½ × 2 × 30² = 900 J to ½ × 2 × 40² = 1600 J: 700 J gained. Each ball gains exactly the work done on it, the work–energy theorem in the platform's frame. Seen from the train, the second ball starts at rest and gains 100 J. Kinetic energy depends on the frame, and so does work: the 600 J between the two accounts is u · F T = 30 m/s × 100 N × 0.2 s. The thrower on the train is pushed back by the ball with 100 N, and the train under the thrower's feet takes that push. It moves 6 m forward against it, so the ball does −600 J of work on the train: the train slows by 100 N × 0.2 s / 40 000 kg = 0.0005 m/s and gives up **599.995 J**. The pair of forces between the ball and the train does 700 − 599.995 = **100.005 J** in all, the same in every frame, since a pair's total work depends only on how far the two bodies move apart.

**In the scene.** A flat scene with no field, stepped every millisecond. The **Ball thrown on the platform**, 2 kg, starts at rest at the origin and carries a named force *hand* of (100, 0) N, scheduled to end at 0.2 s: the platform takes its reaction, and the platform is the frame. The **Ball thrown on the train**, 2 kg, starts at (0, 3) m moving at (30, 0) m/s. The **Train**, 40 000 kg, runs beside it at (0, 6) m, also at (30, 0) m/s. The ball and the train carry a pair of forces *hand*, (100, 0) N on the ball and (−100, 0) N on the train, set and ended together at 0.2 s (A2.15). The scene stops at 1 s.

**Look.**

*t = 0.1.* Halfway through the push the two balls move at 5 m/s and 35 m/s; the train at 29.99975 m/s. The Laws table reads energy, momentum and angular momentum *changes, as the environment allows*, from 0.001 s: named forces act, and the platform's push is one-sided, its reaction in the ground.

*t = 0.2.* The pushes end. The platform ball is at (0.995 ± 0.005, 0) m moving at 10 m/s, the train's ball at (6.995 ± 0.005, 3) m moving at 40 m/s, the train at (5.99995, 6) m moving at 29.9995 m/s. The ranges are forward Euler's lag, ½ a t dt = 0.005 m, and hold the calculator's 1 m and 7 m.

*t = 1.* The Energy tab's work account for the platform ball: the hand did 99.5 ± 0.5 J, holding 100 J, and the ball gained 100 J: they **agree**. For the train's ball: 699.5 ± 0.5 J done, holding 700 J, and 700 J gained: they **agree**. For the train: −599.995 ± 0.000025 J done, and −599.995 J of kinetic energy gained. Seen from the train (the Readings' relative motion), the train's ball moves at 10.0005 m/s, 8.995 ± 0.005 m ahead along the track.

**What it shows.** Work and kinetic energy belong to a frame. In every inertial frame the work done on a body equals the kinetic energy it gains, but the amounts differ from frame to frame: one push does 100 J or 700 J on the same ball, depending on who watches. What every frame agrees on is the work a pair of forces does in all, since that depends only on the bodies' displacement relative to each other: the 100 J the thrower's muscles deliver. The 600 J extra the platform sees comes out of the train's motion.

**Try.** Set the train ball's velocity to (0, 0) m/s and the train's too, before the run: the train's ball gains 100 J, like the platform's, and the train's kinetic energy changes by ½ × (20 kg m/s)² / 40 000 kg = 0.005 J. Set the train running backward at (−30, 0) m/s, and its ball's velocity to (−30, 0) m/s: the same push does −500 J on the ball, which slows from 30 to 20 m/s, and 600 J on the train.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
push = Vector2(decimal("100", NEWTON), 0.0 * NEWTON)
on_the_platform = scene.add_body(
    "Ball thrown on the platform",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
)
on_the_train = scene.add_body(
    "Ball thrown on the train",
    x=Vector2(0.0 * METRE, decimal("3", METRE)),
    v=Vector2(decimal("30", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
)
train = scene.add_body(
    "Train",
    x=Vector2(0.0 * METRE, decimal("6", METRE)),
    v=Vector2(decimal("30", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("40000", KILOGRAM),
)
scene.set_force(on_the_platform.id, "hand", push)
scene.schedule_force(on_the_platform.id, decimal("0.2", SECOND), "hand", None)
scene.set_force_pair(on_the_train.id, train.id, "hand", push)
scene.schedule_force_pair(on_the_train.id, train.id, decimal("0.2", SECOND), "hand", None)
scene.stop_at_time(decimal("1", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (work and kinetic energy; the work–energy theorem); Galileo, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (the ship: motion shared by everything on board is no motion to them).
