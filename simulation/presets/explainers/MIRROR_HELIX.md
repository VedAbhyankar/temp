### The question

A helix that climbs as it turns can be right-handed, like a screw, or left-handed, like its reflection in a mirror. How does a calculation tell them apart, when both turn the same way and climb at the same speed in size?

### The calculator's answer

The helix r(t) = (R cos ωt, R sin ωt, c t) has the triad of its velocity v, acceleration a and jerk j, the rates of change of r. Their triple product is v · (a × j) = c R² ω⁵, the same at every moment. Its sign is the sign of c ω: positive for a helix that turns counterclockwise seen from +z while it climbs, a right-handed screw; negative for its mirror image, which climbs down. The reflection through the plane z = 0 turns c into −c and leaves R and ω, so it turns the triple product into its negative. A reflection has determinant −1, and a triple product changes sign under it.

### In the scene

A three-axis scene with two prescribed helices of radius 0.5 m turning at 2 rad/s about the z axis from the origin: the Right helix climbs at c = +0.6 m/s, and the Mirror helix is its reflection, climbing at −0.6 m/s. The scene stops at 3 s, when each has climbed 1.8 m in size.

### Look

Show the position and the velocity of both helices, the frame's axes, and the triad's numbers in the sandbox's readings.

At t = 3 s, the Right helix is at (0.480, −0.140, 1.8) m, moving at (0.279, 0.960, 0.6) m/s. Its acceleration is (−1.920, 0.559, 0) m/s² and its jerk (−1.118, −3.841, 0) m/s³. The cross product a × j is (0, 0, 8.00) m²/s⁵, along the axis, and v · (a × j) = 0.6 × 8.00 = +4.8 m³/s⁶.

At the same moment the Mirror helix is at (0.480, −0.140, −1.8) m, moving at (0.279, 0.960, −0.6) m/s, with the same a and j. Its a × j is the same, (0, 0, 8.00) m²/s⁵, but its velocity points down, so v · (a × j) = −0.6 × 8.00 = −4.8 m³/s⁶.

The two helices are one and the same curve reflected: the position of the Right helix reflected through z = 0 is the position of the Mirror helix at every moment, to within 1e-12 m.

### What it shows

The triple product is the test that a mirror cannot pass: it is a number that the reflection changes in sign, though every length and every speed of the two helices is the same. Its sign says whether the triad is right-handed, as the calculator reads it from the frame of the curve, and the value 4.8 m³/s⁶ is c R² ω⁵ itself, so it also measures the climb.

### Try

Set the climb to 0. The helix becomes a circle in the plane z = 0, the triple product falls to 0, and the handedness is refused, since no sign is proven (A1.27): the circle lies in a plane, and its mirror image is the same circle.

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.001", SECOND))
radius, rate = decimal("0.5", METRE), decimal("2", SECOND**-1)
right = helix.helix(radius, rate, decimal("0.6", METRE_PER_SECOND))
mirror = helix.helix(radius, rate, decimal("-0.6", METRE_PER_SECOND))
scene.add_path("Right helix", right, pole=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE))
scene.add_path("Mirror helix", mirror, pole=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE))
scene.stop_at_time(decimal("3", SECOND))
```

### Sources

Maxwell, A Treatise on Electricity and Magnetism (1873), vol. 1, art. 23, on the right-handed and left-handed systems. Gibbs, Elements of Vector Analysis (1881–84), on the triple product of three vectors. Heaviside, Electromagnetic Theory (1893), vol. 1, on the vector product. The radius, rate and climb are chosen for the scene, and the triple product's value is the closed form c R² ω⁵ of the engine's helix, checked against the run to 1e-14 m³/s⁶.
