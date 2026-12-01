### The question

A cycloid is the path of a point on the rim of a rolling wheel. Its curvature changes along the arch: it is sharp at the cusp where the point touches the ground, and flat at the top. How large is the radius of curvature at each place, and where are the centres of curvature? Huygens needed both to make a pendulum swing in equal times, and the centres of curvature of the cycloid are a cycloid of their own (the evolute).

### The calculator's answer

With x = R (theta - sin theta) and y = R (1 - cos theta), the radius of curvature is rho = (x'^2 + y'^2)^(3/2) / |x' y'' - y' x''|. The numerator is 8 R^3 sin^3(theta / 2) and the denominator 2 R^2 sin^2(theta / 2), so rho = 4 R |sin(theta / 2)| `[hand]`. At the cusp (theta = 0) rho = 0; at theta = pi / 2 it is 2.8284 m for R = 1 m; at the top (theta = pi) it is 4 R = 4 m. The centre of curvature at the top is 2 R below the arch.

### In the scene

A path of kind `cycloid`, start (0, 0) m, radius 1 m and rate 1 rad/s, so that theta = t. A plane of two axes, stepped every millisecond. The run stops at 3.1416 s, the top of the arch (pi s). The readings at 1.571 s and 0 s are the same run at those moments.

### Look

At t = 0 the point is at the cusp, (0, 0) m, with speed 0 and acceleration (0, 1) m/s^2. The sandbox refuses the split of the acceleration there: the speed may be zero, so the tangent T is undefined (A1.21), and the radius of curvature is zero.

At t = 1.571 s (theta = pi / 2) the point is at (0.571, 1.0002) m, moving at 1.41436 m/s. The radius of curvature is 2.82872 +- 3.3e-14 m, the formula's 4 sin(0.7855) = 2.82872, and the centre of curvature is at (2.571, -1.0002) m. The circle of curvature touches the arch there and is larger than the wheel.

At t = 3.1416 s (theta = pi, the top) the point is at (3.14241, 2) m, moving at 2 m/s horizontally, and rho = 4 +- 4e-14 m: the centre of curvature is at (3.14159, -2) m, two radii below the arch, where a circle of radius 4 m touches it. Its normal part v^2 / rho = 1 m/s^2 reads the same as a = g at the top; the acceleration there is (0, -1) m/s^2 `[run]`.

### What it shows

The radius of curvature grows from zero at the cusp to 4 R at the top, because the arch is flattest there. The centres of curvature trace a second cycloid, the evolute, of the same size, displaced so that its cusp lies below the top of the first arch: a pendulum whose bob is guided along the evolute swings in equal times, which is Huygens's device of the cycloidal pendulum (Horologium Oscillatorium, Part III). The curvature is the one quantity the theory of a path needs at each place, and its sign and its zeros mark the cusps, where the tangent and the split fail.

### Try

Set the radius R to 2 m: every rho doubles, the top has rho = 8 m and the centre of curvature is 4 m below it. Set the rate to 2 rad/s: theta = 2 t, the time to the top halves to pi / 2 s, and the radius of curvature at the top is still 4 R = 8 m: rho depends on theta and R alone, and the rate enters it through theta only. Stop at 0 s: the cusp is refused with the split, as it is in our universe.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
rim = curvilinear.cycloid(Vector.zero(2, METRE), decimal("1", METRE), decimal("1", SECOND**-1))
scene.add_path("Rim", rim)
scene.stop_at_time(decimal("3.1416", SECOND))
```

### Sources

Huygens, *Horologium Oscillatorium* (1673): Part II (the cycloid) and Part III (the evolutes). The proposition numbers in the Latin are not yet read: the dossier lists both parts as unread, so no proposition number is cited here, and the number is to be read from the Latin file named in the dossier (`docs/project/stops/stop01_specs.md`, section 4, T1-12). The radius of curvature is worked by hand from the parametric curve (`[hand]`), and the run's readings are the sandbox's, with ranges as printed.
