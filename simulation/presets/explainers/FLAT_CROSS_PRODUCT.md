### The question

In a plane, the vector at right angles to two vectors points out of the plane. What does the flat cross product r × v of a thrown ball measure, and how is its single number related to that vector?

### The calculator's answer

In a plane, r × v = (0, 0, r_x v_y − r_y v_x). Its one component is the signed area of the parallelogram r and v span, positive when v lies counterclockwise of r. Its rate of change is r × a, here r_x a_y with a = (0, −g): gravity drives the number down from the first moment.

### In the scene

A Ball thrown from (4, 3) m at (−2, 6) m/s with the Earth's surface pull. The sandbox reads r × v as a number and draws it as a vector out of the plane. A watch stops the run at the ground. The step is 1 ms.

### Look

At t = 0 s, r = (4, 3) m and v = (−2, 6) m/s: r × v = 4 × 6 − 3 × (−2) = 30 m²/s, drawn out of the page toward the viewer. It starts falling at r × a = 4 × (−9.82) = −39.3 m²/s².

At t = 1.604 s, the ball lands at (0.79, 0) m moving at (−2, −9.75) m/s, and the run stops. r × v = 0.79 × (−9.75) = −7.7 m²/s, into the page: it changed sign in flight, when r and v lined up and their parallelogram collapsed.

### What it shows

A flat cross product is a number, and the vector it stands for is that number along the axis at right angles to the plane. The sign says which way v turns relative to r: counterclockwise at the throw, clockwise at the landing. Under a left-handed frame the vector, and the sign, reverse (A1.27).

### Try

Throw the ball from (0, 3) m at (6, 0) m/s: r × v starts at −18 m²/s, into the page, and stays negative to the landing at 0.78 s.

### Where the model stops

No air (A0.14); r × v per unit mass becomes angular momentum in Tier 6.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface (A5.27, A0.20)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("4.84", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("3.21", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
ball = scene.add_object(
    "Ball",
    x=Vector2(decimal("4", METRE), decimal("3", METRE)),
    v=Vector2(decimal("-2", METRE_PER_SECOND), decimal("6", METRE_PER_SECOND)),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

Maxwell, A Treatise on Electricity and Magnetism (1873), vol. 1, art. 23, on right-handed and left-handed systems of axes. Gibbs, Elements of Vector Analysis (1881–84), on the product of two vectors in a plane. MIT 8.01 Fall 1999 (Lewin), Lecture 3, on projectile motion in two dimensions. The launch is chosen for the scene; the landing time and velocity are the run's.
