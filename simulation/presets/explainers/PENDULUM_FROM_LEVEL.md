**The question.** A 1 kg disc hangs on a rigid rod 1 m long from a fixed pin. It is held level with the pin and let go. When does it pass the bottom of its swing?

**The calculator's answer.** A pendulum swung to θ₀ has the period T = 2π √(L / g) / M(1, cos(θ₀ / 2)), M the arithmetic-geometric mean (A8.11). At θ₀ = 90° the mean of 1 and cos 45° is 0.847213, so T = 2.36661 s and the bottom comes a quarter of it after the release, at 0.591652 s, with g = 9.82022 m/s² and L = 1 m. The small-angle formula, T₀ = 2π √(L / g), gives a quarter of 0.501256 s: 90 ms early, since at 90° its bound k² / (4 (1 − k²)) = 0.25 is far from small.

**In the scene.** A flat scene on the Earth, stepped every 1 ms. The Bob, a 1 kg disc of radius 0.05 m at (1, 0) m, at rest; a distance joint, the Rod, from its centre to the fixed point (0, 0) m, 1 m long; projection moves the bob back onto the rod after each step (A8.7). The scene stops at 0.62 s.

**Look.**

*t = 0.001.* The bob has fallen 4.91 micrometres, the rod pulling nothing yet: v = (0 ± 4.8e-8, −0.00982022) m/s.

*t = 0.3.* The bob is at (0.905788 ± 0.00069, −0.423731 ± 0.0015) m, at 25° below the level, moving at (−1.22396 ± 0.0048, −2.61641 ± 0.0041) m/s.

*t = 0.5.* The bob is at (0.392566 ± 0.0055, −0.919724 ± 0.0024) m. The rod keeps its length to 1e-6 m.

The bob's x range holds zero from step 591 to step 594: the run passes the bottom between 0.590 s and 0.595 s. The AGM's 0.591652 s lies inside; the small-angle 0.501256 s lies 89 ms before the window opens.

*t = 0.59.* The bob is at (0.0108006 ± 0.0092, −0.999942 ± 0.00027) m and moves at (−4.42296 ± 0.029, −0.0477732 ± 0.045) m/s. Energy says √(2 g L) = 4.43175 m/s at the bottom, inside the range.

**What it shows.** A rigid joint keeps the bob on its circle, and the period of a wide swing is the AGM's: the small-angle formula is its limit for small swings and misses this one by 18%.

**Why the ranges stay this narrow, and what remains.** The bob's error is carried in Lohner's turned frame (A8.21): the place's error and the velocity's are one set, carried by the step's Jacobian and kept square by a QR factorisation, so the error turns with the swing and the box around it turns too. Kept as a box per axis, each row's turn within the step declared, the same run reads ±0.034 m at 0.5 s and ±0.19 m at 0.62 s, and refuses at 0.643 s: the box forgot that the place's error and the velocity's are one error, and the restoring pull of the swing on its own error became a growth (docs/tier_notes/tier8.md, "Why the joints' ranges grew"). A test integrates the true swing beside the run and finds it inside the ranges at every step. What remains is each step's own error, Euler's and the pull's turn within the step, added by its size: at the bottom the range is 9.4 mm and the true bob lies 3.7 mm from the nominal one. The range is a first-order estimate: the step's Jacobian is taken at the nominal state (A8.21). A smaller step shrinks the bound in proportion; a shadow run at half the step would estimate it from the run itself. `scene.set_error_frame("axes")` brings back the box per axis.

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
