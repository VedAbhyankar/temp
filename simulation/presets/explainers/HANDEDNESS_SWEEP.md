### The question

A valve on a wheel turning about an axle has velocity ω × r, with ω along the axle. Four valves turn at +2, −2, +4 and −4 rad/s. What changes with the sense of the turning, and what stays?

### The calculator's answer

At radius R = 0.5 m a valve moves at |ω|R and accelerates at ω²R toward the hub: 1 m/s and 2 m/s² at ±2 rad/s, 2 m/s and 8 m/s² at ±4 rad/s. The sense sits in the sign of ω: at (0, 0.5, 0) m, (2 ẑ) × (0.5 ŷ) = −1 x̂ m/s, and at −2 rad/s, +1 x̂ m/s. The sign of r × v, +0.5 or −0.5 m²/s along z, is the sign of ω.

### In the scene

Four paths of kind `helix` at radius 0.5 m with no climb, a circle each, at +2, −2, +4 and −4 rad/s, all starting at (0.5, 0, 0) m. The sandbox draws ω along +z for the positive rates and along −z for the negative. The run stops at a quarter turn at 2 rad/s. The step is 1 ms.

### Look

At t = 0 s, the four valves start together at (0.5, 0, 0) m, moving at (0, 1, 0), (0, −1, 0), (0, 2, 0) and (0, −2, 0) m/s.

At t = 0.3927 s, an eighth of a turn at 2 rad/s, the ±2 rad/s valves stand mirror-wise at (0.35, ±0.35, 0) m, their x velocities equal and their y velocities opposite. The ±4 rad/s valves have turned a quarter, to (0, ±0.5, 0) m.

At t = 0.7854 s, a quarter turn at 2 rad/s, the +2 valve is at (0, 0.5, 0) m and the −2 valve at (0, −0.5, 0) m, both moving at −1 m/s along x, both accelerating at 2 m/s² toward the hub.

### What it shows

Speed, radius of curvature and the acceleration's size are the same for both senses of turning; only the sign of ω, and of r × v, tells them apart. In a right-handed frame, ω along +z means counterclockwise seen from +z.

### Try

Bend A1.27 to the left-handed world (LEFT_HANDED_WORLD): the same +2 rad/s valve reads r × v = −0.5 m²/s. Give the helix a climb of 0.6 m/s (MIRROR_HELIX): the turning gains a drift along the axle.

### Where the model stops

The paths are prescribed (A1.20); the wheel's own spin and its angular momentum are Tier 6's.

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
