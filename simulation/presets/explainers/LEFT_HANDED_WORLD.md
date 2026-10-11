### The question

The right-hand rule is a convention: the axes could have been chosen left-handed, and the physics would be the same. What changes in the numbers when the frames of the world are left-handed, and what does not?

### The calculator's answer

A left-handed world is one in which x × y = −z. Every cross product the scene reads then changes sign, a × b becoming −(a × b). A computed direction built from one cross product, such as r × v or the angular velocity ω = r × v / r², changes sign. A product of two cross products, such as a × (b × c), is the same in both: each cross product flips, and the two flips cancel. So does every measured length and every angle, since they are built from dot products and norms, which the bend does not touch (A1.27). The triple product of the axes changes from +1 to −1, which is how the frame is known to be left-handed.

### In the scene

The same wheel as in the right-hand rule: a valve at 0.5 m from the hub, turning at 2 rad/s, with the circle in the plane z = 0. The scene bends A1.27 to left before it is built, as a Scene.bend before the run (A0.43), and the motion is then the same motion. The scene stops at 3 s.

### Look

Show the position and the velocity, and the frame's axes labelled left-handed.

At t = 3 s, the valve is at (0.480, −0.140, 0) m, moving at (0.279, 0.960, 0) m/s. The motion is the one the right-hand wheel had: the same place, the same velocity, the same acceleration of 2.00 m/s² pointing at the hub.

The scene reads r × v as (0, 0, −0.5) m²/s, and ω as (0, 0, −2) rad/s. The same counterclockwise turning is now written as a clockwise one, since the axle the world names is reversed. The frame's triple product is −1, so the frame is left-handed, as the bend says.

### What it shows

Handedness is a choice of names; the wheel itself is the same wheel. Nothing the valve does changes: its place, its speed and its acceleration are the same numbers, and the wheel turns the same way in the room. What changes is the direction the scene calls the axle, which is the sign of every cross product. A physicist who reads ω = −2 rad/s in the left-handed world and +2 rad/s in ours is describing one wheel, and the rule that relates the two is the sign of the cross product.

### Try

Bend the world to left-handed and add a second valve turning the other way, at −2 rad/s. In our world the two axles point in opposite directions. In the left-handed world they still point in opposite directions, and their ω are +2 and −2 rad/s: the difference between the two is the same in both worlds.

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

Maxwell, A Treatise on Electricity and Magnetism (1873), vol. 1, art. 23, on adopting the right-handed system of axes as a convention. Gibbs, Elements of Vector Analysis (1881–84), on the vector product's sign. MIT 8.01 Fall 1999 (Lewin), Lecture 5, on circular motion. The wheel is the one of the right-hand rule's preset.
