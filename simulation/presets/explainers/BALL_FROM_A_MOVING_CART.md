### The question

A cart rolls along level ground at 2 m/s. Someone on it throws a ball straight up, at 9.8 m/s as they see it. Where does the ball come down: behind the cart, or back in it?

### The calculator's answer

Over the ground, the ball's velocity is the throw plus the cart's: (0, 9.8) + (2, 0) = (2, 9.8) m/s. Up, it is Tier 0's thrown ball: it stops rising at t = 9.8 / 9.820223 = 0.99794 s, 4.8899 m up, and is back at y = 0 at t = 1.99588 s. Along, it covers 2t, exactly as the cart does, so at 1.99588 s both are at x = 3.99176 m: the ball lands back in the cart. Seen from the cart, its velocity is (2, 9.8) − (2, 0) = (0, 9.8) m/s at the start. At every moment it is straight above the cart: it goes straight up and straight down.

### In the scene

A flat scene. The Cart starts at (0, 0) m, moving at (2, 0) m/s, with no acceleration. The Ball starts at (0, 0) m, moving at (0, 9.8) + (2, 0) m/s, with a = (0, −9.820223) m/s². The scene is stepped every 0.5 ms. Two watches ask when the ball's v_y reaches 0 and when its y reaches 0; the scene stops at the second.

### Look

At t = 0 s, the cart is at (0, 0) m, moving at 2 m/s, and the ball is at (0, 0) m, moving at (2, 9.8) m/s.

At t = 1 s, the cart is at (2 ± 2.3 × 10⁻¹³, 0) m, moving at 2 m/s. The ball is at (2 ± 2.3 × 10⁻¹³, 4.89234 ± 0.0025) m, against the calculator's (2, 4.88989) m, and v = (2, −0.0202234) m/s: it has just passed the top. The top is an event with window 0.99775 ± 0.00026 s, from 0.99749 s to 0.99801 s, holding the calculator's 0.997941 s: validated.

At t = 1.9965 s, the ball is back at the ground and the scene stops. Its landing window runs from 1.99549 s to 1.99701 s, 1.99625 ± 0.00076 s, and holds the calculator's 1.99588 s: validated. At the stop the cart is at (3.993 ± 1.2 × 10⁻¹² , 0) m, and the ball at (3.993 ± 1.2 × 10⁻¹² , |y| ≤ 0.0061) m, moving at (2, −9.80608) m/s. The ball lands in the cart's place, 3.99 m along.

### What it shows

Galileo's ship: whatever is dropped or thrown up aboard a moving ship comes down at the foot of the mast, because it shares the ship's motion. From the ground the ball's path is a parabola that spans 3.99176 m along the ground; from the cart, a straight line up and down. Both describe one motion. The ball and the cart have the same velocity along and no acceleration along, so their x are the same numbers at every step. A watch for the ball meeting the cart along x would never answer. They are level along x all the time, moving as one, and moving as one is not meeting (A0.19).

The 2D/3D switch: the scene is a plane, and a line refuses it, because the ball's velocity has a part off the x axis. Set to space, the cart and the ball keep z = 0, the sandbox adds that zero to its readings, and the numbers stay the same.

### Try

Brake the cart: give it a = (−1, 0) m/s². It comes to rest at 2 s, at x = 2 m. The prediction is that the ball, still moving along at 2 m/s, lands at x = 3.99176 m, 1.99176 m ahead of the cart. The run stops at 1.9965 s, with the cart at 2.0005 ± 0.0005 m, still creeping at 0.0035 m/s, and the ball at 3.993 m. The landing window, 1.99625 ± 0.00076 s, holds the prediction's 1.99588 s.

Seen from the braking cart, the ball drifts forward at 2 m/s and lands at (2, −9.8) m/s, while the cart has slowed to 0.00412 m/s at that moment.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("4.9", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("4.0", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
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
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

Galileo, *Dialogue Concerning the Two Chief World Systems*, Second Day (the stone let fall from the mast of a moving ship lands at its foot); MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector subtraction).
