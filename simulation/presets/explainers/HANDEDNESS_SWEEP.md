### The question

A point on a wheel that turns about an axle has a velocity omega x r, where omega is the angular velocity, along the axle, and r the place of the point from the hub. Reversing the sense of the turning reverses the sign of omega, and so the sign of the velocity. What does the sweep of four valves, two rates each way, show about the velocity, the acceleration and the sense of the turning?

### The calculator's answer

A valve at radius R = 0.5 m on a wheel turning at omega (rad/s) about +z moves at speed |omega| R and has acceleration -omega^2 r, toward the hub. For omega = +2 rad/s, the velocity of the valve at the place (0, 0.5, 0) m is omega x r = (2 z-hat) x (0.5 y-hat) = -1 x-hat m/s, and for omega = -2 rad/s it is +1 x-hat m/s at the same place. The speed is 1 m/s in both, and the radius of curvature rho = R = 0.5 m. For omega = +-4 rad/s the speed is 2 m/s and the acceleration 8 m/s^2 toward the hub `[hand]`. The sign of the triple product r x v decides the sense: r x v = +0.5 m^2/s along +z for +2 rad/s and -0.5 m^2/s for -2 rad/s, with omega = (r x v) / r^2 = +2 or -2 rad/s `[hand]`.

### In the scene

A three-axis scene, stepped every millisecond. Four paths of kind `helix`, each at radius 0.5 m with no climb (climb 0 m/s), at rates of +2, -2, +4 and -4 rad/s: a helix with no climb is a circle, and the sign of the rate is the sense of the turning. The run stops at 0.7854 s, a quarter turn at 2 rad/s (pi / 4 s), and the sandbox draws the omega arrow along +z for the positive rates and along -z for the negative ones.

### Look

At t = 0 the four valves are at (0.5, 0, 0) m and their velocities are (0, 1, 0), (0, -1, 0), (0, 2, 0) and (0, -2, 0) m/s, with the sense of each drawn by its arrow.

At t = 0.3927 s (an eighth of a turn at 2 rad/s, pi / 8 rad) the valves at +2 and -2 rad/s are at (0.35334, +-0.35377, 0) m, with v = (-0.70753, -0.70668, 0) m/s and (-0.70753, +0.70668, 0) m/s, and accelerations (-1.41336, -1.41506, 0) and (-1.41336, +1.41506, 0) m/s^2. The senses are opposite: the first valve is climbing toward +y, the second toward -y, and their x velocities are equal `[run]`.

At t = 0.7854 s (a quarter turn at 2 rad/s, to within the step: the run stops at 0.786 s) the +2 valve is at (-0.0006, 0.5, 0) m with velocity (-1, -0.0012, 0) m/s, and the -2 valve at (-0.0006, -0.5, 0) m with velocity (-1, 0.0012, 0) m/s. Their x velocities are the same, -1 m/s, and their accelerations are (0.0024, -2, 0) and (0.0024, 2, 0) m/s^2 `[run]`. The right-hand rule on the omega arrow says the first is turning counterclockwise seen from +z and the second clockwise.

### What it shows

The velocity of a turning point is omega x r, so the sign of omega is the sign of the sense of the motion: reversing it reverses the velocity at every place, with the same speed. The vector product does this in three axes and needs a sign to say which way round a turn is: in a plane, r x v is a scalar, and the handedness is a convention about the sign of its axis. Our universe is right-handed: the cross product r x v = x v_y - y v_x is +0.5 m^2/s for the +2 valve and -0.5 m^2/s for the -2 valve. The sweep shows that the speed, the radius and the acceleration are the same for both senses, and only the sign of the cross product, and of omega, differs.

### Try

Look at the +4 and -4 rad/s valves (the other two of the sweep): the speed is 2 m/s and the acceleration 8 m/s^2 `[hand]`, and at 0.3927 s, a quarter turn at 4 rad/s, they stand at (0, +-0.5) m, where the 2 rad/s valves stand at the eighth turn. Bend A1.27 to the left-handed world (`LEFT_HANDED_WORLD`): the same valve reads r x v = -0.5 m^2/s and omega = -2 rad/s along the axle. Set the climb to 0.6 m/s (`MIRROR_HELIX`): the same turning gains a drift along the axle, and its mirror image drifts the other way.

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.001", SECOND))
for rate in ("2", "-2", "4", "-4"):  # radius 0.5 m, no climb: the valves turn both ways at two rates
    valve = helix.helix(decimal("0.5", METRE), decimal(rate, SECOND**-1), 0.0 * METRE_PER_SECOND)
    scene.add_path(f"Valve, {rate} rad/s", valve)
scene.stop_at_time(decimal("0.7854", SECOND))
```

### Sources

The right-hand rule for omega and r x v is the convention of Gibbs's vector analysis (Vector Analysis, 1901, the cross product), and the helix with no climb is the project's `physics/kinematics/helix.py` (Tier 1, A1.20). The radius of 0.5 m and the rates of 2 and 4 rad/s are `[label]`s, as in the wheel of `RIGHT_HAND_WHEEL`. The readings are the run's, with ranges as printed; the 0.7854 s stop is the step's, 0.786 s.
