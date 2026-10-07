**The question.** A 1 kg disc hangs on a rigid rod 1 m long from a fixed pin. It is held level with the pin and let go. When does it pass the bottom of its swing?

**The calculator's answer.** A pendulum swung to θ₀ has the period T = 2π √(L / g) / M(1, cos(θ₀ / 2)), M the arithmetic-geometric mean (A8.11). At θ₀ = 90° the mean of 1 and cos 45° is 0.847213, so T = 2.36661 s and the bottom comes a quarter of it after the release, at 0.591652 s, with g = 9.82022 m/s² and L = 1 m. The small-angle formula, T₀ = 2π √(L / g), gives a quarter of 0.501256 s: 90 ms early, since at 90° its bound k² / (4 (1 − k²)) = 0.25 is far from small.

**In the scene.** A flat scene on the Earth, stepped every 1 ms. The Bob, a 1 kg disc of radius 0.05 m at (1, 0) m, at rest; a distance joint, the Rod, from its centre to the fixed point (0, 0) m, 1 m long; projection moves the bob back onto the rod after each step (A8.7). The scene stops at 0.62 s.

**Look.**

*t = 0.001.* The bob has fallen 4.91 micrometres, the rod pulling nothing yet: v = (0 ± 4.8e-8, −0.00982022) m/s.

*t = 0.3.* The bob is at (0.905788 ± 0.0018, −0.423731 ± 0.0019) m, at 25° below the level, moving at (−1.22396 ± 0.0079, −2.61641 ± 0.0059) m/s.

*t = 0.5.* The bob is at (0.392566 ± 0.021, −0.919724 ± 0.021) m. The rod keeps its length to 1e-6 m.

The bob's x range holds zero from step 581 to step 608: the run passes the bottom between 0.580 s and 0.609 s. The AGM's 0.591652 s lies inside; the small-angle 0.501256 s lies 79 ms before the window opens.

*t = 0.59.* The bob moves at (−4.42296 ± 0.29, −0.0477732 ± 0.29) m/s. Energy says √(2 g L) = 4.43175 m/s at the bottom, inside the range.

**What it shows.** A rigid joint keeps the bob on its circle, and the period of a wide swing is the AGM's: the small-angle formula is its limit for small swings and misses this one by 18%.

**Why the run stops at 0.62 s.** Each body's declared ranges are kept as an interval on each axis. The bob's error turns with the swing, as a point on a circle turns, and a box around a turning segment must grow to hold it: by a factor near 1 + ω dt a step, about e to the angle swept (Moore's wrapping effect). At 0.62 s the place is known to 0.08 m. The run that refused at 0.268 s before Tier 8's fix grew far faster; docs/tier_notes/tier8.md, "Why the joints' ranges grew", gives the cause and the proof of the fix.

**Try.** Release the bob 30° from the vertical, from (0.5, −0.866025) m: T = 2.03993 s, and the bottom comes at 0.509983 s, the small-angle formula's 0.501256 s 8.7 ms early.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
bob = scene.add_rigid_body(
    "Bob",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=STILL,
    mass=decimal("1", KILOGRAM),
    shape=shapes.Disc(decimal("0.05", METRE)),
)
scene.add_distance_joint(
    "Rod", bob.id, bob.particle.x, anchor_second=Vector2(0.0 * METRE, 0.0 * METRE)
)
scene.set_position_correction("projection")
scene.stop_at_time(decimal("0.62", SECOND))
```
