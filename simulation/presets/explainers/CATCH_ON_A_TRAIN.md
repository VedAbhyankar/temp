**The question.** Two friends play catch in a train running at a steady 30 m/s (108 km/h). The thrower lobs the ball to a catcher 4 m ahead, at 4 m/s forward and 4.91 m/s up, measured in the train. On the platform two others play the same throw. Seen from the platform, the train's ball crosses 34 m of track in the air. Does the catch on the train go any differently from the catch on the platform?

**The calculator's answer.** On the platform the ball moves at (4, 4.91) m/s, its acceleration given as the Earth's pull at the ground, (0, −9.82) m/s². It is back at hand height when 4.91t − 4.91t² = 0, at **t = 1 s**, having travelled 4 × 1 = **4 m**: in the catcher's hands. On the train the ball's velocity over the ground is the train's plus the throw, (30, 0) + (4, 4.91) = (34, 4.91) m/s. Its height is the platform ball's, 4.91t − 4.91t², since the train adds nothing up or down: back at hand height at **1 s**. Along the track it covers 34 m, and the catcher, carried at 30 m/s, has moved from 4 m to 34 m: the ball arrives in the catcher's hands at **34 m**. Seen from the thrower on the train, the ball's position is its own less the thrower's, (34t, 4.91t − 4.91t²) − (30t, 0) = (4t, 4.91t − 4.91t²): the platform's lob, exactly.

**In the scene.** A flat scene stepped every millisecond, six bodies without a mass. On the platform, a **Thrower** at (0, 0) m and a **Catcher** at (4, 0) m, at rest, and the **Ball on the platform** at (0, 0) m moving at (4, 4.91) m/s. On the train, a **Thrower** at (0, 0) m and a **Catcher** at (4, 0) m, both moving at (30, 0) m/s, and the **Ball on the train** moving at the train's velocity plus the same throw. Each ball is given (0, −9.82) m/s²; the people are given none. Two watches ask when each ball is level with its catcher along the track; the scene stops at 1.2 s.

**Look.**

*t = 0.5.* Both balls are at their highest, 1.22995 ± 0.0025 m up (the calculator: 1.2275 m; forward Euler, stepping each body at the velocity its step began with, runs ½ × 9.82 × 0.5 × 0.001 m high). The platform ball is 2 m along; the train's is at 17 m, its thrower at 15 m. The Relative motion tab, the train's ball seen from the train's thrower, reads position (2, 1.229955 ± 0.0025) m and velocity (4, 0) m/s, within rounding: the numbers of the platform ball seen from its thrower.

*t = 1.* The platform ball meets its catcher along x: noticed at 1 s, window 0.999 to 1.001 s, holding the calculator's 1 s, **validated**, the ball over the window at (4 ± 0.004, 0.0049 ± 0.0098) m. The train's ball meets its catcher one step later in the nominal run, noticed at 1.001 s, in the same window, **validated**, at (34 ± 0.034, 0.0049 ± 0.0098) m. Seen from each thrower, the ball is at (4, 0.00491 ± 0.0049) m moving at (4, −4.91) m/s.

**What it shows.** Galileo's principle of relativity in two axes: a steady velocity shared by the thrower, the catcher and the ball at its release changes nothing they can measure among themselves. Over the ground the train's lob is a long, flat arc at 34.35 m/s; in the train it is the platform's 4 m lob at 6.33 m/s. Velocities add as vectors, v_ground = v_train + v_throw, and the throw seen from the train is the difference, v_ball − v_thrower (A1.13).

**Try.** Make it an aircraft cabin at 300 m/s: give both people on the train (300, 0) m/s and their ball (304, 4.91) m/s; the catch still comes at 1 s, 304 m along. Let the train brake at 3 m/s² while the ball flies: give the train's thrower and catcher (−3, 0) m/s². The ball, given only the fall, keeps its 34 m/s along the track, and it passes its catcher at 0.7749 s, 0.86 m above hand height: in a braking train a lob sails over the catcher, though nothing pushed it.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
train = Vector2(decimal("30", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
throw = Vector2(decimal("4", METRE_PER_SECOND), decimal("4.91", METRE_PER_SECOND))
still = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
fall = Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.82", METRE_PER_SECOND_SQUARED))
none = Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED)
hand = Vector2(0.0 * METRE, 0.0 * METRE)
four_metres_on = Vector2(decimal("4", METRE), 0.0 * METRE)
scene.add_object("Thrower on the platform", x=hand, v=still, a=none)
platform_catcher = scene.add_object(
    "Catcher on the platform", x=four_metres_on, v=still, a=none
)
platform_ball = scene.add_object("Ball on the platform", x=hand, v=throw, a=fall)
scene.add_object("Thrower on the train", x=hand, v=train, a=none)
train_catcher = scene.add_object("Catcher on the train", x=four_metres_on, v=train, a=none)
train_ball = scene.add_object("Ball on the train", x=hand, v=train + throw, a=fall)
scene.watch_meeting(platform_ball.id, platform_catcher.id, axis=0)
scene.watch_meeting(train_ball.id, train_catcher.id, axis=0)
scene.stop_at_time(decimal("1.2", SECOND))
```

**Sources.** Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (the cabin below decks, and things thrown to a friend); MIT 8.01 Fall 1999 (Lewin), Lec. 4 (projectiles; free-falling reference frames).
