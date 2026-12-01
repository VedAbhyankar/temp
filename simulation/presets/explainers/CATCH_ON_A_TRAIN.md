### The question

Two friends play catch in a train running at a steady 30 m/s (108 km/h). The thrower lobs the ball to a catcher 4 m ahead, at 4 m/s forward and 4.91 m/s up, measured in the train. On the platform two others play the same throw. Seen from the platform, the train's ball crosses 34 m of track in the air. Does the catch on the train go any differently from the catch on the platform?

### The calculator's answer

On the platform the ball moves at (4, 4.91) m/s, its acceleration given as the Earth's pull at the ground, (0, −9.82) m/s². It is back at hand height when 4.91t − 4.91t² = 0, at t = 1 s, having travelled 4 × 1 = 4 m: in the catcher's hands. On the train the ball's velocity over the ground is the train's plus the throw, (30, 0) + (4, 4.91) = (34, 4.91) m/s. Its height is the platform ball's, 4.91t − 4.91t², since the train adds nothing up or down: back at hand height at 1 s. Along the track it covers 34 m, and the catcher, carried at 30 m/s, has moved from 4 m to 34 m: the ball arrives in the catcher's hands at 34 m. Seen from the thrower on the train, the ball's position is its own less the thrower's, (34t, 4.91t − 4.91t²) − (30t, 0) = (4t, 4.91t − 4.91t²): the platform's lob, exactly.

### In the scene

A flat scene stepped every millisecond, six bodies without a mass. On the platform, a Thrower at (0, 0) m and a Catcher at (4, 0) m, at rest, and the Ball on the platform at (0, 0) m moving at (4, 4.91) m/s. On the train, a Thrower at (0, 0) m and a Catcher at (4, 0) m, both moving at (30, 0) m/s, and the Ball on the train moving at the train's velocity plus the same throw. Each ball is given (0, −9.82) m/s²; the people are given none. Two watches ask when each ball is level with its catcher along the track; the scene stops at 1.2 s.

### Look

At t = 0 s, both balls leave the same hand at the origin. The platform ball goes at (4, 4.91) m/s and the train ball at (34, 4.91) m/s, since the train adds its 30 m/s to the same throw. The screen shows the two thrower figures at x = 0 and the two catchers at x = 4 m, the platform pair still and the train pair moving at 30 m/s. Look at the one difference between the two balls: the horizontal velocity. Their vertical velocity is the same, 4.91 m/s, so both rise to the same height and both fall back at the same time.

At t = 1 s, both balls meet their catchers along x. The platform ball is at (4 ± 3e-13, |y| ≤ 0.0099) m, against the calculator's (4, 0) m, and it is on the way down at (4, −4.91) m/s. The train ball is at (34 ± 2.3e-12, |y| ≤ 0.0099) m, and its catcher is at (34, 0) m: the catcher moved 30 m/s for 1 s, the same as the ball's horizontal motion. Both events have the window 1 ± 0.0011 s, and the calculator's 1 s lies in each, so both are validated. At this moment the train's thrower is at (30, 0) m, 4 m behind the train catcher's start, and the platform thrower is at (0, 0) m. The two catches happen at the same instant, 4 m from the throw on the platform and 34 m along the track on the train.

At t = 1.2 s, the run ends by the preset's own stop. Both balls have passed their catchers and kept falling: the platform ball is at (4.8 ± 3e-13, −1.17251 ± 0.0059) m, and the train ball at (40.8 ± 3.7e-12, −1.17251 ± 0.0059) m. Their heights agree, as they did all along. The train ball is 36 m ahead of the platform ball in x, which is the train's 30 m/s times 1.2 s. The run has no floor, so the balls fall below the level of the platform.

### What it shows

Velocities add. The ball's velocity on the train is the train's velocity plus the throw, and that sum is the velocity the platform sees. The catch on the train is the catch on the platform moved along the track by 30 m/s, and the train's catcher carries the same 30 m/s, so the catch holds. The two catches are the same event seen from two frames. The vertical motion is the same in both, because the train moves only along x.

The 2D/3D switch: this preset is in two axes, x along the track and y up, which is the plane the balls move in. Switching to 3D keeps every body in the plane z = 0 and places a new body there, as the sandbox's message says.

The run's ranges come from the step of 0.001 s. Forward Euler carries the vertical place with an error of at most 0.0099 m at 1 s, and the calculator's 0 m lies inside every range quoted here.

### Try

Set the train to 10 m/s, for the thrower, the catcher and the ball on the train alike. Both balls still meet their catchers at 1 s, and the train's catch now comes at x = 14 m: the train ball goes at (14, 4.91) m/s and the train catcher starts 4 m ahead and moves 10 m/s. The run of this change gives the two meetings at 1 ± 0.0011 s, both validated, and the train ball at (16.8 ± 1.3e-12, −1.17251 ± 0.0059) m at 1.2 s.

### Build it yourself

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

### Sources

Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (the cabin below decks, and things thrown to a friend); MIT 8.01 Fall 1999 (Lewin), Lec. 4 (projectiles; free-falling reference frames).
