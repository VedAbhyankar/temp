**The question.** Two trains stand side by side on parallel tracks, both moving at 10 m/s. From the window of each a passenger lets go of a ball tossed straight up at 4.91 m/s, at the same instant, from hands level with each other. One train runs on steadily; the other is speeding up at 2 m/s². Each passenger expects the ball back in the hand. Who gets it?

**The calculator's answer.** At the instant of the toss both balls have the same velocity over the ground, the train's (10, 0) m/s plus the toss's (0, 4.91) m/s, and once released each has only the Earth's pull, (0, −9.82) m/s². So the two balls move as one, and the scene holds one ball. It is back at hand height when 4.91t − 4.91t² = 0, at **t = 1 s**, **10 m** along the track. The steady passenger is then at 10 × 1 = **10 m**: the ball lands in the hand. The speeding passenger is at 10 × 1 + ½ × 2 × 1² = **11 m**: the ball lands **1 m behind** the hand. Seen from the speeding train, the ball moves as if a push of 2 m/s² acted on it toward the back of the train, its acceleration (0, −9.82) − (2, 0) = (−2, −9.82) m/s²: nothing pushed it.

**In the scene.** A flat scene stepped every millisecond, three bodies without a mass, all at (0, 0) m at the start. The **Thrower on the steady train** moves at (10, 0) m/s with no acceleration. The **Thrower on the speeding train** moves at (10, 0) m/s with (2, 0) m/s². The **Ball** moves at (10, 4.91) m/s, given (0, −9.82) m/s². A watch asks when the ball is back at y = 0, and the scene stops there.

**Look.**

*t = 0.5.* The ball is at its top, (5, 1.22995 ± 0.0025) m. The steady thrower is at 5 m, directly beneath it. The speeding thrower is at 5.2495 ± 0.0005 m (the calculator: 5.25 m), already ahead. In the Relative motion tab, seen from the steady thrower the ball is at (0, 1.229955 ± 0.0025) m, straight overhead; seen from the speeding thrower it is at (−0.2495 ± 0.0005, 1.229955 ± 0.0025) m, drifting back at 1 m/s.

*t = 1.001.* The ball is noticed back at hand height, window 0.999 to 1.003 s, holding the calculator's 1 s, **validated**. The ball is at x = 10.01 m; the steady thrower at 10.01 m, the ball exactly in hand, (0, 0 ± 0.0049) m relative to it. The speeding thrower is at 11.011 ± 0.001 m: seen from it the ball lies at (−1.001 ± 0.001, 0 ± 0.0049) m, moving at (−2.002, −4.92) m/s, a metre behind (½ × 2 × 1.001² = 1.002 m by the calculator).

**What it shows.** Galileo's relativity covers steady motion only. In the steady train the toss behaves as it would on the ground: no experiment inside tells that the train moves. In the speeding train it does not: a ball tossed straight up comes down behind, as though a force pushed it backwards. Such a frame is accelerating, and Tier 2 names the distinction: Newton's first law holds in a frame where a body left alone keeps its velocity, an inertial frame, and the steady train is one; the speeding train is not, and in it bodies seem pushed by forces nothing exerts.

**Try.** Let the second train brake at 2 m/s² instead, (−2, 0) m/s²: the ball lands 1 m ahead of the hand. Give the second train (2, 0) m/s² from rest and the ball no train velocity: it rises and falls at x = 0 while the passenger, 1 m along at 1 s, sees it fall 1 m behind, as before: what matters is the train's acceleration, and its speed plays no part.

**Build it yourself.**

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

**Sources.** Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (motion shared with a ship); MIT 8.01 Fall 1999 (Lewin), Lec. 4 (free-falling reference frames) and Lec. 6 (Newton's first law and inertial frames).
