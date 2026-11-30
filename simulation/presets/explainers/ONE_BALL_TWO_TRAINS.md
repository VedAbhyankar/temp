### The question

Two trains stand side by side on parallel tracks, both moving at 10 m/s. From the window of each a passenger lets go of a ball tossed straight up at 4.91 m/s, at the same instant, from hands level with each other. One train runs on steadily; the other is speeding up at 2 m/s². Each passenger expects the ball back in the hand. Who gets it?

### The calculator's answer

At the instant of the toss both balls have the same velocity over the ground, the train's (10, 0) m/s plus the toss's (0, 4.91) m/s, and once released each has only the Earth's pull, (0, −9.82) m/s². So the two balls move as one, and the scene holds one ball. It is back at hand height when 4.91t − 4.91t² = 0, at t = 1 s, 10 m along the track. The steady passenger is then at 10 × 1 = 10 m: the ball lands in the hand. The speeding passenger is at 10 × 1 + ½ × 2 × 1² = 11 m: the ball lands 1 m behind the hand. Seen from the speeding train, the ball moves as if a push of 2 m/s² acted on it toward the back of the train, its acceleration (0, −9.82) − (2, 0) = (−2, −9.82) m/s²: nothing pushed it.

### In the scene

A flat scene stepped every millisecond, three bodies without a mass, all at (0, 0) m at the start. The Thrower on the steady train moves at (10, 0) m/s with no acceleration. The Thrower on the speeding train moves at (10, 0) m/s with (2, 0) m/s². The Ball moves at (10, 4.91) m/s, given (0, −9.82) m/s². A watch asks when the ball is back at y = 0, and the scene stops there.

### Look

At t = 0 s, the ball leaves the hand at the origin with the velocity (10, 4.91) m/s, the steady train's 10 m/s plus the throw straight up. The steady thrower is at (0, 0) m, moving at (10, 0) m/s. The speeding thrower is at (0, 0) m too, at the same 10 m/s, and it is about to gain speed at 2 m/s². Look at the ball's horizontal velocity: it is the train's velocity, so the ball has no sideways motion of its own.

At t = 0.5 s, the ball is at the top of its climb. Its place is (5 ± 1.8e-13, 1.22995 ± 0.0025) m, against the calculator's (5, 1.2275) m, and its vertical velocity is zero to within 1.4e-13 m/s. The steady thrower is at (5 ± 1.8e-13, 0) m. The speeding thrower is at (5.2495 ± 0.00051, 0) m, moving at 11 m/s: 0.25 m ahead of the steady thrower and 0.25 m ahead of the ball's place. Look at the ball's horizontal place against the two throwers: it is at 5 m, with the steady hand, and the speeding hand has moved ahead of it.

At t = 1.001 s, the ball reaches y = 0 m and the run stops there. The window of this event, 1.001 ± 0.0021 s, holds the calculator's 1 s, so the event is validated. The ball is at (10.01 ± 8.1e-13, |y| ≤ 0.005) m, and it is in the steady thrower's hand at (10.01 ± 8.1e-13, 0) m. The speeding thrower is at (11.011 ± 0.0011, 0) m, moving at (12.002 ± 1.8e-12, 0) m/s, and the calculator gives 11.012 m for it. The ball is 1.001 m behind the speeding hand. Its own landing speed is (10, −4.91982 ± 2.4e-13) m/s.

### What it shows

The ball keeps the steady train's velocity because nothing acts on it along x. The speeding train's thrower gains its speed from its own acceleration, so the two hands separate, and the ball's landing place is set by the steady train alone. The speeding train's extra distance is the one the ball does not share: 1.001 m at 1 s.

The 2D/3D switch: this preset is in two axes, x along the tracks and y up, the plane of the climb. Switching to 3D keeps every body in the plane z = 0 and places a new body there.

Forward Euler carries the speeding thrower's place with an error of 0.0021 m at 1 s, which the window of the event also holds.

### Try

Set the speeding train's acceleration to 4 m/s² in place of 2. The speeding thrower is then at (12.012 ± 0.0021, 0) m at 1.001 s, moving at (14.004, 0) m/s, and the ball still lands in the steady hand at (10.01, 0) m. The ball is 2.002 m behind the speeding hand, twice the 1.001 m of the preset, and the landing event is validated at 1.001 ± 0.0021 s.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
trains = Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
up = Vector2(0.0 * METRE_PER_SECOND, decimal("4.91", METRE_PER_SECOND))
hand = Vector2(0.0 * METRE, 0.0 * METRE)
scene.add_object(
    "Thrower on the steady train",
    x=hand,
    v=trains,
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.add_object(
    "Thrower on the speeding train",
    x=hand,
    v=trains,
    a=Vector2(decimal("2", METRE_PER_SECOND_SQUARED), 0.0 * METRE_PER_SECOND_SQUARED),
)
ball = scene.add_object(
    "Ball",
    x=hand,
    v=trains + up,
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.82", METRE_PER_SECOND_SQUARED)),
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (motion shared with a ship); MIT 8.01 Fall 1999 (Lewin), Lec. 4 (free-falling reference frames) and Lec. 6 (Newton's first law and inertial frames).
