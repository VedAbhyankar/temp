**The question.** A cart rolls along level ground at 2 m/s. Someone on it throws a ball straight up, at 9.8 m/s as they see it. Where does the ball come down: behind the cart, or back in it?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Over the ground, the ball's velocity is the throw plus the cart's: (0, 9.8) + (2, 0) = (2, 9.8) m/s. Up, it is Tier 0's thrown ball: it stops rising at **t = 1 s**, 4.9 m up, and is back at y = 0 at **t = 2 s**. Along, it covers 2t, exactly as the cart does, so at 2 s both are at **x = 4 m**: the ball lands **back in the cart**. Seen from the cart, its velocity is (2, 9.8) − (2, 0) = (0, 9.8) m/s at the start. At every moment it is straight above the cart: it goes straight up and straight down.

**In the scene.** A flat scene. The **Cart** starts at (0, 0) m, moving at (2, 0) m/s, with no acceleration. The **Ball** starts at (0, 0) m, moving at (0, 9.8) + (2, 0) m/s, with a = (0, −9.8) m/s². The scene is stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). Two watches, questions the scene asks as it runs, ask when the ball's v_y reaches 0 and when its y reaches 0; the scene stops at the second.

**Look.**

*t = 0.5.* The cart is at (1, 0) m, and the ball at (1, 3.67745 ± 0.00245) m, where ± 0.00245 m is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included (the calculator: (1, 3.675) m). Seen from the cart, the ball is at (0, 3.67745) m, moving at (0, 4.9) m/s: straight up.

*t = 1.* The top is noticed in the step ending at 1 s, an event. Its window, the stretch of time it surely lies in, runs from 0.999 s to 1.001 s and holds 1 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the ball is between 1.998 and 2.002 m along and between 4.89999 and 4.90981 m up, which holds (2, 4.9) m. It still moves along at 2 m/s, as the cart does. Seen from the cart it is at rest for that instant, 4.9049 ± 0.0049 m straight above.

*t = 1.5.* The cart is at (3, 0) m and the ball at (3, 3.68235 ± 0.00735) m, coming down at 4.9 m/s. Seen from the cart it is straight above, falling straight down.

*t = 2.001.* The landing is noticed. The window, 1.999 s to 2.003 s, holds 2 s: **validated**. Over it the ball is between 3.998 and 4.006 m along, which holds 4 m. The cart is at 4.002 m, and so is the ball: seen from the cart, its position along is 0. The scene stops.

**What it shows.** Galileo's ship: whatever is dropped or thrown up aboard a moving ship comes down at the foot of the mast, because it shares the ship's motion. From the ground the ball's path is a parabola 4 m long; from the cart, a straight line up and down. Both describe one motion. The ball and the cart have the same velocity along and no acceleration along, so their x are the same numbers at every step. A watch for the ball meeting the cart along x would never answer. They are level along x all the time, moving as one, and moving as one is not meeting (T0.15).

**Try.** Brake the cart: give it a = (−1, 0) m/s². It comes to rest at 2 s, at x = 2 m. The ball, still moving along at 2 m/s, lands at x = 4 m, 2 m ahead of it. Seen from the braking cart, the ball drifts forward and lands moving at (2, −9.8) m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
cart_velocity = Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
throw = Vector2(0.0 * METRE_PER_SECOND, decimal("9.8", METRE_PER_SECOND))
scene.add_object(
    "Cart",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=cart_velocity,
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=throw + cart_velocity,
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

**Sources.** Galileo, *Dialogue Concerning the Two Chief World Systems*, Second Day (the stone let fall from the mast of a moving ship lands at its foot); MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector subtraction).
