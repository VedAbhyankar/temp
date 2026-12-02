### The question

A valve on a wheel turns counterclockwise, seen from above. Which way does its turning point, and how is that direction got from the motion itself?

### The calculator's answer

The valve is 0.5 m from the hub and turns at 2 rad/s, so it moves at 1 m/s at right angles to its place. The cross product r × v is at right angles to both, of size 0.5 × 1 × sin 90° = 0.5 m²/s; curl the right hand's fingers from r toward v and the thumb gives its direction, +z, along the axle. Divided by r², ω = r × v / r² = 2 rad/s along +z.

### In the scene

A prescribed circle, the Valve, of radius 0.5 m about the hub at 2 rad/s in the plane z = 0. The scene's own cross product reads r × v, and the frame's handedness is read from its axes (A1.27). The run stops at 3 s. The step is 1 ms.

### Look

At t = 0 s, the valve is at (0.5, 0, 0) m moving at (0, 1, 0) m/s. r × v = (0, 0, 0.5) m²/s, out of the plane of the wheel.

At t = 0.786 s, a quarter turn on, the valve is at (0, 0.5, 0) m moving at (−1, 0, 0) m/s: ω × r with ω = (0, 0, 2) rad/s gives that velocity. Its acceleration, 2 m/s², points at the hub.

At t = 3 s, the valve has turned 6 rad, 0.955 of a turn, to (0.48, −0.14, 0) m, and r × v still reads (0, 0, 0.5) m²/s: a circle keeps r × v at one value.

### What it shows

The cross product of a place and a velocity points along the axle of the turning, and the right-hand rule fixes which end: counterclockwise seen from +z gives +z. The sign is a convention of the frame, reversed in LEFT_HANDED_WORLD.

### Try

Turn the valve at −2 rad/s: at 3 s it is at (0.48, 0.14, 0) m and r × v = −0.5 m²/s, along −z.

### Where the model stops

The circle is prescribed (A1.20); r × v per unit mass becomes angular momentum in Tier 6.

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
