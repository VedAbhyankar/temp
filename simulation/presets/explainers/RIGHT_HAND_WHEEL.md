### The question

A valve on a wheel turns counterclockwise, seen from above. Which way does its turning point, and how is that direction got from the motion itself?

### The calculator's answer

The valve sits at R = 0.5 m from the hub at the origin and turns at ω = 2 rad/s, so its velocity is Rω = 1 m/s at right angles to its place. The cross product r × v is the vector at right angles to both r and v, of size |r||v| sin 90° = 0.5 m²/s. The right-hand rule gives its direction: curl the fingers of the right hand from r toward v, and the thumb points along the axle, +z. Divided by r², it is the angular velocity ω = r × v / r² = 2 rad/s along +z. Nothing is put in by hand: the cross product gives the axle, and the axle gives the sense of the turning.

### In the scene

A three-axis scene with one prescribed circle, the Valve, of radius 0.5 m about the hub, at 2 rad/s, with the circle lying in the plane z = 0 (a helix with no climb, A1.25). The pole is the hub. Every cross product is read through the scene's own product, Scene.cross, and the frame's handedness is read from its axes (A1.27). The scene stops at 3 s.

### Look

Show the position and the velocity, and the sandbox's frame view, with its axes and the vector r × v.

At t = 0 s, the valve is at (0.5, 0, 0) m, moving at (0, 1, 0) m/s, with acceleration (−2, 0, 0) m/s². From the run's place and velocity, r × v = (0, 0, 0.5) m²/s, out of the plane of the wheel, and the scene's own product reads the same 0.5 m²/s along +z.

At t = 0.786 s, the step after the quarter turn at π/4 = 0.7854 s, the valve is at (−0.000602, 0.5, 0) m, moving at (−0.999999, −0.001204, 0) m/s. Its place lies along +y and its velocity along −x. The arrow ω × r, with ω = (0, 0, 2) rad/s, is (−1, 0, 0) m/s, the velocity the run gives. The acceleration, (0.002407, −2, 0) m/s², points along −y, at the hub, with size 2.00 m/s².

At t = 3 s, the run stops. The valve is at (0.480085, −0.139708, 0) m, moving at (0.279415, 0.96017, 0) m/s, and its acceleration is (−1.92034, 0.558831, 0) m/s², size 2.00 m/s², pointing at the hub. It has turned 6 rad, which is 0.955 of a turn: 3 s at 2 rad/s is not 1.5 turns. Its r × v is still (0, 0, 0.5) m²/s, since a circle keeps r × v at one value.

### What it shows

The cross product of a place and a velocity points along the axle of a turning body, and the right-hand rule fixes which end. The wheel turns counterclockwise seen from +z, so the axle points up, toward +z. The sign is a convention the scene states (A1.27), and the preset LEFT_HANDED_WORLD runs the same wheel with that convention reversed.

The 2D/3D switch: this preset is in three axes, with the circle in the plane z = 0. The Scene accepts the switch to two axes, and the circle is the same in the plane. The axle lies out of the plane, so the plane view shows the sign of r × v only as a number.

### Try

Turn the valve clockwise, at ω = −2 rad/s. The run of this change gives, at 3 s, r = (0.480085, 0.139708, 0) m and v = (0.279415, −0.96017, 0) m/s. By hand from these, r × v = 0.480085 × (−0.96017) − 0.139708 × 0.279415 = −0.5 m²/s, along −z as predicted: the axle reverses, and the place and speed keep their size.

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.001", SECOND))
hub = Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE)
valve = helix.helix(decimal("0.5", METRE), decimal("2", SECOND**-1), 0.0 * METRE_PER_SECOND)
scene.add_path("Valve", valve, pole=hub)
scene.stop_at_time(decimal("3", SECOND))
```

### Sources

Maxwell, A Treatise on Electricity and Magnetism (1873), vol. 1, art. 23, on the right-handed and left-handed systems of axes. Gibbs, Elements of Vector Analysis (1881–84), on the vector product as a cross. MIT 8.01 Fall 1999 (Lewin), Lecture 5, on circular motion and the centripetal acceleration. The wheel's radius and rate are chosen for the scene.
