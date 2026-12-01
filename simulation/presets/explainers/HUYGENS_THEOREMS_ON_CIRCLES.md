### The question

Huygens printed five theorems on the force that keeps a body on a circle (Horologium Oscillatorium, 1673, Part V). Written for an acceleration, the first three say that the acceleration of a body round a circle is v^2 / r, and they say how it depends on the radius, the speed and the period. The fourth and fifth pair the force with the fall: how fast a body falling through a quarter of the diameter must be to match the pull on the circle. What do the runs show of each?

### The calculator's answer

For a circle of radius r at speed v the acceleration is v^2 / r, and at angular speed omega it is omega^2 r, with omega = v / r and period T = 2 pi / omega. Three sweeps follow from this `[hand]`:

- one speed, v = 3 m/s, radii 1, 2 and 4 m (omega 3, 1.5 and 0.75 rad/s): a = 9, 4.5 and 2.25 m/s^2, falling as the radius grows (Theorem II), with periods 2.094, 4.189 and 8.378 s;
- one radius, r = 2 m, speeds 1, 2, 3 and 4 m/s (omega 0.5, 1, 1.5 and 2 rad/s): a = 0.5, 2, 4.5 and 8 m/s^2, the square of the speed (Theorem III);
- one period, T = 2 pi s (omega 1 rad/s), radii 1, 2 and 4 m, with speeds 1, 2 and 4 m/s: a = 1, 2 and 4 m/s^2, growing with the radius (Theorem I).

The fall: a body at rest at (5, 0) m with a = (0, -18) m/s^2 reaches speed v = sqrt(2 a h) at a fall h. At h = r / 2 = 1 m with r = 2 m, v^2 = 2 x 18 x 1 = 36, so v = 6 m/s, and the fall takes t = sqrt(2 h / a) = sqrt(1/9) = 0.3333 s `[hand]`. The ball on the circle of radius 2 m at 3 rad/s moves at 6 m/s and has a = v^2 / r = 36 / 2 = 18 m/s^2, the same as the faller's pull. This is Theorem V: the speed gained through a quarter of the diameter is the speed of the circle.

### In the scene

A plane of two axes, stepped every millisecond, with eleven paths of kind `circle` about the origin: the three sweeps, and one more circle of radius 2 m at 3 rad/s, the Ball of Theorem V. A body Faller starts at (5, 0) m at rest with a = (0, -18) m/s^2. A watch stops nothing and reports when the Faller reaches -6 m/s on y, and the run stops when it has fallen 1 m, at half the radius of the Ball.

### Look

At t = 0 the paths lie at (r, 0) m, the Ball at (2, 0) m with velocity (0, 6) m/s. The readings table sets each path's a = v^2 / r beside its radius and speed: the three columns of the first sweep read 9, 4.5 and 2.25 m/s^2; of the second, 0.5, 2, 4.5 and 8 m/s^2; of the third, 1, 2 and 4 m/s^2. The tangential acceleration is zero on every circle, so the whole acceleration is the normal part v^2 / rho, with rho = r.

The Faller reaches 6 m/s, the same speed as the Ball, at t = 1/3 s = 0.33333 s, its closed form from rest at 18 m/s^2 (v = -18 t). Its window, 0.3335 +- 0.00051 s, holds that moment, and the watch is validated. At the same instant it has fallen 1 m, y = -9 t^2 = -1 m; the window of that watch, 0.334 +- 0.0011 s, holds 1/3 s too. The Ball's normal part is 18 +- 2e-13 m/s^2, and the Faller's is its weight, 18 m/s^2. The stop is the end of the step that notices the event, as it is for every watch (A0.28): the run's speed there, 6.012 m/s, is one step past the event, the Euler step of 0.001 s overshooting the exact 0.33333 s by 0.0007 s. The event itself is located by its window and its calculator: at 0.333333 s the Faller is at −1.000 m, moving at 6.000 m/s.

### What it shows

The acceleration of a circle depends on the three quantities in the one law: the period, the speed and the radius are not independent (v = omega r). Huygens's three theorems say the square of the speed grows with the radius at one period (Theorem I), and that at one speed the acceleration falls with the radius (Theorem II): both are v^2 / r read in a different sweep. The fall gives the same quantity as a motion: a body falling through half the radius gains the speed of the circle, and the pull that holds the body on the circle is the weight it would have falling the same distance.

### Try

Set the Ball's rate to 6 rad/s at radius 2 m: its speed is 12 m/s and a = 72 m/s^2. Set the Faller's acceleration to 18 m/s^2 with a fall of 4 m: it reaches 12 m/s at 0.67 s, the Ball's speed. Set the Faller's pull to 9 m/s^2 with its fall still 1 m: it reaches 4.24 m/s at 0.47 s, and the Ball's speed of 6 m/s is not reached at 1 m, so the identity fails for the wrong pair.

### Build it yourself

```python
from physics.kinematics import curvilinear

scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))


def turning(name, radius, rate):
    centre = Vector.zero(2, METRE)
    path = curvilinear.circle(centre, decimal(radius, METRE), Quantity(0.0), decimal(rate, SECOND**-1))
    scene.add_path(name, path, pole=centre)


for radius, rate in (("1", "3"), ("2", "1.5"), ("4", "0.75")):  # one speed, 3 m/s: omega = 3 / radius
    turning(f"3 m/s on radius {radius} m", radius, rate)
for rate in ("0.5", "1", "1.5", "2"):  # one radius, 2 m: omega = speed / 2
    turning(f"2 m on speed {float(rate) * 2:g} m/s", "2", rate)
for radius in ("1", "2", "4"):  # one period, 2 pi s: omega = 1 rad/s, speed = radius
    turning(f"period 2 pi s, radius {radius} m", radius, "1")
turning("Ball, radius 2 m at 3 rad/s", "2", "3")  # Theorem V's circle: speed 6 m/s
faller = scene.add_object(
    "Faller",
    x=Vector2(decimal("5", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-18", METRE_PER_SECOND_SQUARED)),
)
scene.watch_velocity(faller.id, decimal("-6", METRE_PER_SECOND), axis=1)
scene.stop_when(scene.watch_position(faller.id, decimal("-1", METRE), axis=1))
```

### Sources

Huygens, *Horologium Oscillatorium* (1673), Part V, Theorems I to V, as the dossier `docs/lab/experiments/HUYGENS_HOROLOGIUM.md` reads them (the Latin as OCR, the statements without proof). The kinematic form a = v^2 / r is the project's, written for an acceleration (Tier 1, `docs/project/stops/stop01_specs.md` section 1.4). The sweep values are `[label]` round numbers that spread the ratios; the readings are the run's, with ranges as the sandbox prints them.
