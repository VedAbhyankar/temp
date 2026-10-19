### The question

A cart rolls along level ground at 2 m/s. Someone on it throws a ball straight up, at 9.8 m/s as they see it. Where does the ball come down: behind the cart, or back in it?

### The calculator's answer

Over the ground, the ball's velocity is the throw plus the cart's: (0, 9.8) + (2, 0) = (2, 9.8) m/s. Up, it is Tier 0's thrown ball: it stops rising at t = 1 s, 4.9 m up, and is back at y = 0 at t = 2 s. Along, it covers 2t, exactly as the cart does, so at 2 s both are at x = 4 m: the ball lands back in the cart. Seen from the cart, its velocity is (2, 9.8) − (2, 0) = (0, 9.8) m/s at the start. At every moment it is straight above the cart: it goes straight up and straight down.

### In the scene

A flat scene. The Cart starts at (0, 0) m, moving at (2, 0) m/s, with no acceleration. The Ball starts at (0, 0) m, moving at (0, 9.8) + (2, 0) m/s, with a = (0, −9.8) m/s². The scene is stepped every 0.5 ms. Two watches ask when the ball's v_y reaches 0 and when its y reaches 0; the scene stops at the second.

### Look

At t = 0.5 s, the cart is at (1, 0) m, and the ball at (1, 3.676225 ± 0.0013) m, where ± 0.0013 m is its range (the calculator: (1, 3.675) m). Seen from the cart, the ball is at (0, 3.676225) m, moving at (0, 4.9) m/s: straight up.

At t = 1 s, the ball is at (2, 4.90245 ± 0.0025) m. It still moves along at 2 m/s, as the cart does, and its v_y is 1.43 × 10⁻¹³ ± 4.6 × 10⁻¹³ m/s, a range that holds zero: seen from the cart it is at rest for that instant, 4.90245 ± 0.0025 m straight above. Rounding leaves v_y's value a hair above zero, so the top is noticed one step on.

At t = 1.0005 s, the top is noticed, an event. Its window runs from 0.9995 s to 1.0005 s and holds 1 s, so the event is validated: its window holds the calculator's moment for it. Over it the ball is between 1.999 and 2.001 m along and between 4.8999985 and 4.9049015 m up, which holds (2, 4.9) m.

At t = 1.5 s, the cart is at (3, 0) m and the ball at (3, 3.678675 ± 0.0037) m, coming down at 4.9 m/s. Seen from the cart it is straight above, falling straight down.

At t = 2.001 s, the landing is noticed. The window, 1.9995 s to 2.0015 s, holds 2 s: validated. Over it the ball is between 3.999 and 4.003 m along, which holds 4 m. The cart is at 4.002 m, and so is the ball: seen from the cart, its position along is 0. The scene stops.

### What it shows

Galileo's ship: whatever is dropped or thrown up aboard a moving ship comes down at the foot of the mast, because it shares the ship's motion. From the ground the ball's path is a parabola 4 m long; from the cart, a straight line up and down. Both describe one motion. The ball and the cart have the same velocity along and no acceleration along, so their x are the same numbers at every step. A watch for the ball meeting the cart along x would never answer. They are level along x all the time, moving as one, and moving as one is not meeting (A0.19).

### Try

Brake the cart: give it a = (−1, 0) m/s². It comes to rest at 2 s, at x = 2 m. The ball, still moving along at 2 m/s, lands at x = 4 m, 2 m ahead of it. Seen from the braking cart, the ball drifts forward and lands moving at (2, −9.8) m/s.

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
