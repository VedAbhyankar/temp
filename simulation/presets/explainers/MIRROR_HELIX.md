### The question

A helix that climbs as it turns can be right-handed, like a screw, or left-handed, like its reflection in a mirror. Both turn the same way and climb at the same speed. What number tells them apart?

### The calculator's answer

The helix r(t) = (R cos ωt, R sin ωt, ct) has velocity v, acceleration a and jerk j, and their triple product v · (a × j) = cR²ω⁵ is the same at every moment. With R = 0.5 m and ω = 2 rad/s it is +0.6 × 0.25 × 32 = +4.8 m³/s⁶ for a climb of +0.6 m/s, a right-handed screw, and −4.8 m³/s⁶ for the mirror image's −0.6 m/s. A reflection through z = 0 has determinant −1 and changes the triple product's sign; it leaves every length and speed alone.

### In the scene

Two prescribed helices of radius 0.5 m turning at 2 rad/s about z: the Right helix climbs at +0.6 m/s, the Mirror helix at −0.6 m/s. The run stops at 3 s. The step is 1 ms.

### Look

At t = 0 s, both stand at (0.5, 0, 0) m with speed 1.166 m/s: the right helix moves at (0, 1, 0.6) m/s, the mirror image at (0, 1, −0.6) m/s.

At t = 3 s, both are at x = 0.480 m, y = −0.140 m, moving at the same 1.166 m/s with the same radius of curvature, 0.68 m. The right helix is 1.8 m up, the mirror image 1.8 m down.

### What it shows

Every length, speed and curvature of the two helices agrees; only the triple product's sign, ±4.8 m³/s⁶, tells the screw from its reflection. A mirror reverses handedness, and a triple product is the quantity that records it.

### Try

Set the climb to 0: the helix becomes a circle in z = 0, the triple product falls to 0, and the circle and its mirror image are the same curve.

### Where the model stops

The paths are prescribed (A1.20); a frame read left-handed (A1.27 bent) would flip the sign of both triple products together.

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
