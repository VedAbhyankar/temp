### The question

A helix that climbs as it turns can be right-handed, like a screw, or left-handed, like its reflection in a mirror. How does a calculation tell them apart, when both turn the same way and climb at the same speed in size?

### The calculator's answer

The helix r(t) = (R cos ωt, R sin ωt, c t) has the triad of its velocity v, acceleration a and jerk j, the rates of change of r. Their triple product is v · (a × j) = c R² ω⁵, the same at every moment. Its sign is the sign of c ω: positive for a helix that turns counterclockwise seen from +z while it climbs, a right-handed screw; negative for its mirror image, which climbs down. The reflection through the plane z = 0 turns c into −c and leaves R and ω, so it turns the triple product into its negative. A reflection has determinant −1, and a triple product changes sign under it.

### In the scene

A three-axis scene with two prescribed helices of radius 0.5 m turning at 2 rad/s about the z axis from the origin: the Right helix climbs at c = +0.6 m/s, and the Mirror helix is its reflection, climbing at −0.6 m/s. The scene stops at 3 s, when each has climbed 1.8 m in size.

### Look

Show the position and the velocity of both helices, the frame's axes, and the sandbox's readings.

At t = 0 s, both helices stand at (0.5, 0, 0) m with acceleration (−2, 0, 0) m/s². The right helix moves at (0, 1, 0.6) m/s and the mirror image at (0, 1, −0.6) m/s: the same turning in the plane, and the opposite climb.

At t = 3.142 s, the first turn is complete, at π s. The preset stops at 3 s, so this moment comes from the same run continued past its stop, and the step ending at 3.142 s is read. The right helix is at (0.5, 0.000407, 1.8852) m, moving at (−0.000815, 1, 0.6) m/s. The mirror image is at (0.5, 0.000407, −1.8852) m, moving at (−0.000815, 1, −0.6) m/s. The two agree in x and y to the printed ranges, and their z values have equal size and opposite sign.

At t = 3 s, the run stops. The right helix is at (0.480085, −0.139708, 1.8) m, moving at (0.279415, 0.96017, 0.6) m/s, with acceleration (−1.92034, 0.558831, 0) m/s². The mirror image is at (0.480085, −0.139708, −1.8) m, moving at (0.279415, 0.96017, −0.6) m/s, with the same acceleration. The run gives x and y identical in the two, and z reversed.

### What it shows

The triple product is the test that a mirror cannot pass: a reflection changes its sign while every length and speed of the two helices keeps its size. The calculator gives v · (a × j) = c R² ω⁵ = 0.6 × 0.25 × 32 = +4.8 m³/s⁶ for the right helix and −4.8 m³/s⁶ for the mirror image. The run's readings give the places, velocities and accelerations that fix the reflection, and the jerk is the calculator's.

The 2D/3D switch: this preset is in three axes, since the helices climb along z. The Scene accepts the switch to two axes for this preset, although the helices move along z. The plane view then drops the climb, so it is not the helix's path; the solid view shows the climb.

### Try

Set the climb to 0. The helix becomes a circle in the plane z = 0. The run of this change gives, at 3 s, the place (0.480085, −0.139708, 0) m with velocity (0.279415, 0.96017, 0) m/s, the same as the right-hand wheel's, and the place stays in z = 0. The calculator's triple product falls to 0, so the helix's sign is no longer defined, since the circle and its mirror image are the same curve.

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
