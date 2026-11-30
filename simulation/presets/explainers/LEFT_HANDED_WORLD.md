### The question

The right-hand rule is a convention: the axes could have been chosen left-handed, and the physics would be the same. What changes in the numbers when the frames of the world are left-handed, and what does not?

### The calculator's answer

A left-handed world is one in which x × y = −z. Every cross product the scene reads then changes sign, a × b becoming −(a × b). A quantity defined by one cross product is an axial vector, and its components change sign: r × v, the angular velocity ω = r × v / r², the angular momentum L = r × m v, and the magnetic field B, which the Lorentz force q v × B defines through a cross product. A polar vector, a place, a velocity, an acceleration or a force, keeps its components. A product of two cross products, such as a × (b × c), is the same in both: each cross product flips, and the two flips cancel. So does every measured length and every angle, since they are built from dot products and norms, which the bend does not touch (A1.27). The triple product of the axes changes from +1 to −1, which is how the frame is known to be left-handed.

### In the scene

The same wheel as in the right-hand rule: a valve at 0.5 m from the hub, turning at 2 rad/s, with the circle in the plane z = 0. The scene bends A1.27 to left before it is built, as a Scene.bend before the run (A0.43), and the motion is then the same motion. The scene stops at 3 s.

### Look

Show the position and the velocity, and the frame's axes labelled left-handed.

At t = 0 s, the valve is at (0.5, 0, 0) m, moving at (0, 1, 0) m/s. The scene's cross product reads r × v as (0, 0, −0.5) m²/s, the reverse of the right-hand wheel's (0, 0, 0.5) m²/s. The angular velocity ω = r × v / r² is (0, 0, −2) rad/s.

At t = 0.786 s, the step after the quarter turn, the valve is at (−0.000602, 0.5, 0) m, moving at (−0.999999, −0.001204, 0) m/s, with acceleration (0.002407, −2, 0) m/s². These are the printed values of the right-hand wheel at this step, to the run's ranges.

At t = 3 s, the run stops. The valve is at (0.480085, −0.139708, 0) m, moving at (0.279415, 0.96017, 0) m/s, with acceleration (−1.92034, 0.558831, 0) m/s². These are the right-hand wheel's values too, and the scene reads its r × v as (0, 0, −0.5) m²/s.

### What it shows

Handedness is a choice of names: the wheel is the same wheel. The places, velocities and accelerations are the same numbers in both worlds. Every cross product the scene reads changes sign, so the axle the world names points the other way, and a turning counterclockwise in the right-hand world reads as turning clockwise here.

The 2D/3D switch: this preset is in three axes, with the wheel in the plane z = 0. The Scene accepts the switch to two axes. In the plane the sign of the axle is not drawn, so the reversal appears only in the numbers of the cross product.

### Try

Bend the world to left-handed and add a second valve turning the other way, at −2 rad/s. In the left-handed world the first valve, at +2 rad/s, reads r × v = (0, 0, −0.5) m²/s, so ω = −2 rad/s. The second valve reads −0.5 m²/s in the right-hand world, and the bend flips that to +0.5 m²/s, so ω = +2 rad/s. The difference of the two angular velocities, first minus second, is −4 rad/s along z in this world, against +4 rad/s in ours. The places and speeds of the two valves are the same in both worlds.

### Build it yourself

```python
scene.bend("A1.27", "left")
scene.set_axes(3)
scene.set_step_size(decimal("0.001", SECOND))
hub = Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE)
valve = helix.helix(decimal("0.5", METRE), decimal("2", SECOND**-1), 0.0 * METRE_PER_SECOND)
scene.add_path("Valve", valve, pole=hub)
scene.stop_at_time(decimal("3", SECOND))
```

### Sources

Maxwell, *A Treatise on Electricity and Magnetism* (1873), vol. 1, art. 23, on adopting the right-handed system of axes as a convention. Gibbs, *Elements of Vector Analysis* (1881–84), on the vector product's sign. Heaviside, *Electromagnetic Theory* (1893), vol. 1, on the vector product in the field equations. MIT 8.01 Fall 1999 (Lewin), Lecture 5, on circular motion. The wheel is the one of the right-hand rule's preset.
