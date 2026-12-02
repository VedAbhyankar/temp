### The question

The right-hand rule is a convention: the axes could have been chosen left-handed. What changes in the numbers of a turning wheel when the world's frames are left-handed, and what does not?

### The calculator's answer

In a left-handed world x × y = −z, so every cross product the scene reads changes sign. Axial vectors, those defined by one cross product (r × v, ω = r × v / r², angular momentum, the magnetic field), change sign; polar vectors (places, velocities, accelerations, forces) keep theirs. Lengths and angles come from dot products and norms, which the bend leaves alone (A1.27).

### In the scene

The wheel of RIGHT_HAND_WHEEL, a valve 0.5 m from the hub turning at 2 rad/s in the plane z = 0, with A1.27 bent to left-handed before the run. The run stops at 3 s. The step is 1 ms.

### Look

At t = 0 s, the valve is at (0.5, 0, 0) m moving at (0, 1, 0) m/s, as in our world. The scene reads r × v = (0, 0, −0.5) m²/s and ω = (0, 0, −2) rad/s, the reverse of ours.

At t = 0.786 s, a quarter turn on, the valve is at (0, 0.5, 0) m moving at (−1, 0, 0) m/s, accelerating at 2 m/s² toward the hub: the same numbers as in the right-handed world.

At t = 3 s, the run stops with the valve at (0.48, −0.14, 0) m, still the right-handed wheel's place, and r × v still reads −0.5 m²/s.

### What it shows

Handedness is a choice of names: the wheel is the same wheel, every place, velocity and acceleration the same numbers. Only the cross products flip, so the named axle points the other way and a counterclockwise turning reads as clockwise.

### Try

Add a second valve turning at −2 rad/s: here its ω reads +2 rad/s, and the two valves' ω differ by −4 rad/s along z, against +4 rad/s in ours.

### Where the model stops

An alternate universe of naming only (A1.27 bent); the weak interaction alone tells left from right in nature, and its parity violation lies beyond this tier.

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
