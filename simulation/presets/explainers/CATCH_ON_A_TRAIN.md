### The question

Two friends play catch in a train running at a steady 30 m/s. The thrower lobs the ball to a catcher 4 m ahead at 4 m/s forward and 4.91 m/s up, measured in the train. On the platform two others make the same throw. Seen from the platform, the train's ball crosses 34 m of track in the air. Does the catch on the train go any differently?

### The calculator's answer

On the platform the ball moves at (4, 4.91) m/s under (0, −9.82) m/s²: back at hand height when 4.91t − 4.91t² = 0, at t = 1 s, 4 m on, in the catcher's hands. On the train its ground velocity is (30, 0) + (4, 4.91) = (34, 4.91) m/s. Its height is the platform ball's, back at hand height at 1 s; along the track it covers 34 m, and the catcher, carried at 30 m/s, has moved from 4 m to 34 m. Seen from the train's thrower, the ball is at (34t, 4.91t − 4.91t²) − (30t, 0): the platform's lob.

### In the scene

On the platform, a Thrower at the origin, a Catcher at 4 m and a Ball thrown at (4, 4.91) m/s. On the train the same three, all carried at 30 m/s along x. Each ball falls with (0, −9.82) m/s². Watches mark when each ball is level with its catcher; the run stops at 1.2 s. The step is 1 ms.

### Look

At t = 0 s, both balls leave hands at the origin, the platform ball at (4, 4.91) m/s and the train ball at (34, 4.91) m/s. Their vertical velocities are the same.

At t = 1 s, both balls reach their catchers at hand height: the platform ball 4 m from the throw, the train ball 34 m along the track, where the train's catcher now stands. Both are falling at 4.91 m/s.

At t = 1.2 s, the run stops with both balls 1.17 m below hand height, the train ball 36 m further along: 30 m/s for 1.2 s.

### What it shows

Velocities add. The catch on the train is the catch on the platform carried along the track at 30 m/s, and the train's catcher is carried with it, so the catch holds. The two catches are one kind of event seen from two frames; the vertical motion is the same in both, since the train moves only along x.

### Try

Set the train to 10 m/s for its thrower, catcher and ball: both catches still come at 1 s, the train's now 14 m along the track.

### Where the model stops

The train runs at an exactly steady velocity (A0.13) and the balls meet no air (A0.14); a train braking during the throw sends its ball ahead of the catcher.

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
