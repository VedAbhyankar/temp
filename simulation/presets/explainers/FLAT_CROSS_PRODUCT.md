### The question

In a plane, a cross product has no direction of its own: the vector at right angles to two vectors lies out of the plane. What does the flat cross product r × v measure, and how is its single number related to the vector?

### The calculator's answer

In a plane, r × v = (0, 0, r_x v_y − r_y v_x), a vector along z. Its single component r_x v_y − r_y v_x is the scalar the plane keeps: the signed area of the parallelogram that r and v span, positive when v lies counterclockwise of r. The two are one quantity, and the scene reads the scalar and draws the vector out of the plane beside it. Its sign follows the handedness of the plane's frame, so under a left-handed world it reverses (A1.27), as every cross product does.

### In the scene

A two-axis scene, a Ball thrown from (4, 3) m at (−2, 6) m/s, with the Earth's pull at its surface, 9.820223 m/s² downward from the planet record (A5.27), its model error over the flight carried (A0.14); the pull at each height enters at Tier 5. The scene stops when the ball lands, on the ground y = 0.

### Look

Show the position and the velocity, the plane's axes, and the sandbox's frame view with r × v drawn out of the plane.

At t = 0 s, r = (4, 3) m and v = (−2, 6) m/s. The scalar r_x v_y − r_y v_x = 4 × 6 − 3 × (−2) = 30 m²/s, and the vector is (0, 0, 30) m²/s, out of the page toward the viewer.

Its rate of change is d(r × v)/dt = r × a = r_x a_y − r_y a_x = 4 × (−9.820223) = −39.2809 m²/s² at the start: gravity turns the scalar down, as it turns the ball's path.

The ball lands at 1.60310 s by the calculator: its place is x = 0.79381 m, and it moves at (−2, −9.74226) m/s. The scalar is 0.79381 × (−9.74226) = −7.7335 m²/s: it has passed through zero and is now negative, the ball's path having turned clockwise about the origin. The run's landing window is 1.604 ± 0.0011 s, which holds the calculator's 1.60310 s; the scene stops at 1.604 s, with the ball at x = 0.792 m and v = (−2, −9.75164) m/s.

### What it shows

A flat cross product is a number, and the vector it stands for is that number along the axis at right angles to the plane. The vector form is the one that obeys the right-hand rule and changes sign under a change of handedness. The number is the same quantity seen as an area. It changes sign when r and v line up and the parallelogram of the two collapses, as it does between the throw and the landing, when the scalar passes through zero.

### Try

Throw the ball from (0, 3) m at (6, 0) m/s. Then r = (0, 3) m and v = (6, 0) m/s, and the scalar is 0 × 0 − 3 × 6 = −18 m²/s at the start: the ball's path turns the way a clock's hand does, and the vector points into the page.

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
