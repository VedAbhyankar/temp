### The question

Uniform circular motion has an acceleration that points at the centre, of size v^2 / r. A wheel that is spun up from rest is not in uniform circular motion: its speed changes, and so does the direction of its acceleration. Does the pull still point at the centre? If not, what does the law a = v^2 / r still say about it?

### The calculator's answer

A point on a rim of radius R = 2 m with angle theta(t) = alpha t^2 / 2 and alpha = 1 rad/s^2 (a wheel spun up from rest) has speed v = R alpha t and two parts of acceleration: a tangential part a_t = R alpha along the rim and a normal part a_n = v^2 / R = alpha^2 t^2 R toward the centre. Their sum points away from the centre by the angle arctan(a_t / a_n) from the centre line. The magnitudes at t = 0.5, 1, 2 and 3 s are a_n = 0.5, 2, 8 and 18 m/s^2, with a_t = 2 m/s^2 throughout `[hand]`. The total |a| is 2.0616, 2.8284, 8.2462 and 18.1108 m/s^2, and the angles from the centre line are 75.96, 45.00, 14.04 and 6.34 degrees.

### In the scene

A plane of two axes, stepped every millisecond. A path of kind `circle` with its centre and its pole at the origin, radius 2 m, phase 0, a rate of 0 rad/s at the start and a rate change of 1 rad/s^2: the wheel's rim is spun up from rest. The run stops at 3 s.

### Look

At t = 0.5 s the acceleration is almost wholly tangential: the normal part is 0.5 m/s^2 and the tangential 2 m/s^2, so the arrow is 76 degrees off the centre line. The run reads a_r = -0.5 m/s^2 and a_theta = 2 m/s^2 `[run]` for the polar split about the pole.

At t = 1 s the two parts are equal, a_n = a_t = 2 m/s^2, and the arrow is 45 degrees off the centre line. The speed is 2 m/s and the normal part v^2 / rho = 2 m/s^2 `[run]`.

At t = 3 s the arrow is 6 degrees off the centre line: the normal part is 18 m/s^2 and the tangential 2 m/s^2, the run reads v = 6 m/s, normal v^2 / rho = 18 +- 3.7e-13 m/s^2, and the polar a_r = -18 m/s^2 with a_theta = 2 m/s^2 `[run]`. The formula a = v^2 / r is a good guide only here.

### What it shows

The law a = v^2 / r is the normal part of the acceleration, and only that. The tangential part is the rate of change of the speed, dv/dt, and it is not in the law. When a wheel speeds up, the acceleration is a_t T + (v^2 / r) N: its direction is set by the ratio of the two parts, and the angle from the centre line is arctan(a_t / a_n), which is 76 degrees at 0.5 s and 6 degrees at 3 s. Both statements of the same motion are in the run: the tangent-normal split (dv/dt and v^2 / rho) and the polar split (a_r and a_theta about the pole), each with its own range.

### Try

Set the rate change to 0.1 rad/s^2: the tangential part is 0.2 m/s^2 and the normal part at 3 s is 0.18 m/s^2, so the arrow is arctan(0.2 / 0.18) = 48.0 degrees off the centre line `[hand]`, not 6 degrees: a slow spin-up keeps the arrow far from the centre line for longer. Set the rate change to -1 rad/s^2 (a wheel slowing down): the tangential part is -2 m/s^2 and the arrow lies on the other side of the centre line by the same angle.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
centre = Vector.zero(2, METRE)
rim = curvilinear.circle(
    centre, decimal("2", METRE), Quantity(0.0), 0.0 * SECOND**-1, decimal("1", SECOND**-2)
)
scene.add_path("Rim", rim, pole=centre)
scene.stop_at_time(decimal("3", SECOND))
```

### Sources

The law a = v^2 / r is Huygens's kinematic form (Horologium Oscillatorium, 1673, Part V; the dossier in `docs/lab/experiments/HUYGENS_HOROLOGIUM.md`), and the split of the acceleration into its tangential and normal parts is the Tier 1 curvilinear statement in `docs/notes/tier_notes/tier1.md`, section 5. The spin-up rate of 1 rad/s^2 is a `[label]`: a wheel spun up from rest. The readings are the run's, with ranges as printed.
