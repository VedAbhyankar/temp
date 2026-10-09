**The question.** A stone on a string goes round a 2 m circle at 3 rad/s. Its speed never changes. Does it accelerate, and by how much?

**The calculator's answer.** The path is prescribed: r(t) = R ê_r(θ) with θ = ωt, R = 2 m, ω = 3 rad/s. Differentiating twice, v = Rω ê_θ and a = −Rω² ê_r. The speed is v = Rω = **6 m/s**. The acceleration has size Rω² = v²/R = 36/2 = **18 m/s²** and points from the stone to the centre. Split along the path, a = (dv/dt) T + (v²/ρ) N: the tangential part dv/dt is **0**, the normal part v²/ρ is **18 m/s²**, and the radius of curvature ρ is the circle's own radius, **2 m**. One turn takes 2π/3 = 2.0944 s.

**In the scene.** A flat scene with one prescribed path, the **Stone**, on a circle of 2 m about the origin, read at the scene's clock every 10 ms. Its pole, for the polar split, is the centre. The scene stops at 2.1 s, just past one turn.

**Look.** Show T and N, the two parts of the acceleration and the osculating circle (Show menu).

*t = 0.* The stone is at (2, 0) m moving at (0, 6) m/s. Its acceleration is (−18, 0) m/s², straight at the centre. The readings give dv/dt = 0 ± 3.4e-15 m/s², v²/ρ = 18 ± 3.4e-14 m/s², ρ = 2 ± 8.7e-15 m and the centre of curvature at the origin within 1.3e-14 m. About the pole, a_r = r̈ − rθ̇² = −18 m/s² and a_θ = 0.

*t = 0.5.* The stone is at (0.1415, 1.9950) m, a quarter of a turn on less 0.07 rad. The acceleration is (−1.273, −17.955) m/s²: the same 18 m/s², turned with the stone. The osculating circle is the path itself.

*t = 2.1.* After one turn and 0.0168 rad more, the stone is at (1.99972, 0.03363) m. Every reading is as at the start, to 15 significant figures.

**What it shows.** A steady speed on a curve is an acceleration: its whole size lies across the path, v²/r = ω²r, and its direction turns with the body. No acceleration given once, constant through a step, follows it: Tier 1's particles could not move this stone, and the prescribed path can.

**Try.** Double ω to 6 rad/s: v = 12 m/s and the acceleration is 72 m/s², four times as large. Halve the radius at the same speed (R = 1 m, ω = 6 rad/s): 36 m/s², twice as large.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
centre = Vector2(0.0 * METRE, 0.0 * METRE)
stone = curvilinear.circle(centre, decimal("2", METRE), Quantity(0.0), decimal("3", SECOND**-1))
scene.add_path("Stone", stone, pole=centre)
scene.stop_at_time(decimal("2.1", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 5 (circular motion, a = v²/r). The radius and rate are illustrative, chosen for the scene.
