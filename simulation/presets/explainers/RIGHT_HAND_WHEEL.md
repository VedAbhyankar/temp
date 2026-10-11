### The question

A valve on a wheel turns counterclockwise, seen from above. Which way does its turning point, and how is that direction got from the motion itself?

### The calculator's answer

The valve sits at R = 0.5 m from the hub at the origin and turns at ω = 2 rad/s, so its velocity is Rω = 1 m/s at right angles to its place. The cross product r × v is the vector at right angles to both r and v, of size |r||v| sin 90° = 0.5 m²/s. The right-hand rule gives its direction: curl the fingers of the right hand from r toward v, and the thumb points along the axle, +z. Divided by r², it is the angular velocity ω = r × v / r² = 2 rad/s along +z. Nothing is put in by hand: the cross product gives the axle, and the axle gives the sense of the turning.

### In the scene

A three-axis scene with one prescribed circle, the Valve, of radius 0.5 m about the hub, at 2 rad/s, with the circle lying in the plane z = 0 (a helix with no climb, A1.25). The pole is the hub. Every cross product is read through the scene's own product, Scene.cross, and the frame's handedness is read from its axes (A1.27). The scene stops at 3 s.

### Look

Show the position and the velocity, and the sandbox's frame view, with its axes and the vector r × v.

At t = 0 s, the valve is at (0.5, 0, 0) m, moving at (0, 1, 0) m/s. Its r × v is (0, 0, 0.5) m²/s, out of the plane of the wheel, and its ω is (0, 0, 2) rad/s.

At t = 3 s, the valve is at (0.480, −0.140, 0) m, moving at (0.279, 0.960, 0) m/s, having turned 6 rad. Its r × v is still (0, 0, 0.5) m²/s, since a turning circle keeps r × v at the same value, and its ω is still 2 rad/s along +z. Its acceleration, (−1.920, 0.559, 0) m/s², has size 2.00 m/s², which is Rω², pointing at the hub.

### What it shows

The cross product of a place and a velocity points along the axle of a turning body, and the right-hand rule fixes which end: the wheel turns counterclockwise seen from +z, so the axle points up, toward +z. The sign is a convention the scene states (A1.27), and the next preset shows what happens when the convention is changed.

### Try

Turn the valve clockwise, at ω = −2 rad/s. Its r × v becomes (0, 0, −0.5) m²/s and its ω = −2 rad/s: the axle reverses, and the valve's place and speed do not change size.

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
