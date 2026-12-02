### The question

Two trains run side by side at 10 m/s. From each a passenger tosses a ball straight up at 4.91 m/s, at the same instant, from hands level with each other. One train runs on steadily; the other is speeding up at 2 m/s². Each expects the ball back in the hand. Who gets it?

### The calculator's answer

At the toss both balls have the same ground velocity, (10, 0) + (0, 4.91) m/s, and afterwards only the Earth's pull: they move as one, and the scene holds one ball. It is back at hand height at t = 1 s, 10 m along. The steady hand is then at 10 m; the speeding hand at 10 + ½ × 2 × 1² = 11 m, 1 m ahead. Seen from the speeding train, the ball accelerates at (0, −9.82) − (2, 0) = (−2, −9.82) m/s², pushed backward by nothing.

### In the scene

The Thrower on the steady train at 10 m/s; the Thrower on the speeding train at 10 m/s with 2 m/s²; the Ball tossed at (10, 4.91) m/s with the Earth's pull. A watch stops the run when the ball is back at hand height. The step is 1 ms.

### Look

At t = 0 s, the ball leaves both hands at the origin, moving at 10 m/s along with the trains.

At t = 0.5 s, the ball is at its top, 1.23 m up, directly above the steady hand at 5 m. The speeding hand is 0.25 m ahead, at 11 m/s.

At t = 1.001 s, the ball lands in the steady hand at 10.01 m. The speeding hand is at 11.01 m, 1.00 m ahead of it.

### What it shows

Nothing acts on the ball along the track, so it keeps the velocity it had at the toss. A steady train shares that velocity and the ball returns to the hand; an accelerating train runs out from under it. From inside the speeding train the ball seems pushed backward at 2 m/s², the mark of an accelerating frame.

### Try

Set the speeding train's acceleration to 4 m/s²: the ball lands 2.0 m behind its hand, and still in the steady hand.

### Where the model stops

No air (A0.14): in a closed carriage the air moves with the train and carries the ball a little with it.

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
