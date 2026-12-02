### The question

A cart rolls along level ground at 2 m/s. Someone on it throws a ball straight up at 9.8 m/s, as they see it. Does the ball come down behind the cart, or back in it?

### The calculator's answer

Over the ground the ball's velocity is the throw plus the cart's: (0, 9.8) + (2, 0) = (2, 9.8) m/s. Vertically it is a throw at 9.8 m/s, up for 0.998 s to 4.89 m and back down at 1.996 s. Horizontally it moves at 2 m/s, as the cart does, so at every moment it is directly above the cart, and it lands in it 3.99 m along.

### In the scene

The Cart moves along at 2 m/s; the Ball leaves it at (2, 9.8) m/s with the Earth's surface pull. Watches mark the top and the landing; the run stops at the landing. The step is 0.5 ms.

### Look

At t = 0 s, the cart and the ball are together at the origin, the ball moving at (2, 9.8) m/s.

At t = 1 s, the ball has just passed its top, 4.89 m above the cart, which is 2 m along; both read x = 2 m.

At t = 1.9965 s, the ball lands back in the cart at 3.99 m along, moving at (2, −9.81) m/s, and the run stops.

### What it shows

Galileo's ship: a body thrown up on a moving carrier shares its motion and comes down where it went up. From the ground the ball traces a parabola 3.99 m long; from the cart, a straight line up and down. Both are one motion, and the two views differ by the cart's (2, 0) m/s.

### Try

Brake the cart at −1 m/s²: it comes nearly to rest at 2 m along, and the ball, still moving across at 2 m/s, lands 3.99 m along, about 2 m ahead of it.

### Where the model stops

No air (A0.14), and a perfectly steady cart (A0.13): a jolt of the cart while the ball is aloft leaves it behind or ahead.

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
