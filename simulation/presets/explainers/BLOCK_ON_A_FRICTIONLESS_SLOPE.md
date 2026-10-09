**The question.** A 1 kg block, 0.2 m by 0.1 m, is set at rest on a slope tilted 30° on the Earth. A steel block on a steel slope at that angle stays where it is put: the handbook's coefficient of static friction for mild steel on mild steel, 0.74, holds a block on any slope up to atan 0.74 = 36.5°. What does a contact that can only push along its normal do with it?

**The calculator's answer.** The slope's push acts along its normal n, at 30° from the vertical. Across the slope it balances the part of the weight that presses the block in, m g cos 30° = 8.50456 N, with g = 9.82022 m/s² at the ground. Along the slope nothing acts against the weight's other part, m g sin 30° = 4.91011 N, so the block slides down at a = g sin 30° = **4.91011 m/s²**: after 0.2 s at 0.982022 m/s, 9.82 cm down the slope. In one step of 1 ms the slope's push must give m g cos 30° dt = 0.00850456 N s, shared between the block's two bottom corners.

**In the scene.** A flat scene on the Earth, stepped every 1 ms, e = 0. The **Slope**, a static box 4 m by 1 m turned 30° about the origin, its top face 0.5 m from its centre; the **Block** turned 30° with it, its centre 0.55 m out along the slope's normal, at (−0.275, 0.476314) m, its bottom face on the slope's top face. The scene stops at 0.2 s.

**Look.**

*t = 0.001.* The first contact: two points, the block's bottom corners, each with the normal (−0.5, 0.866025) and an impulse of 0.00425228 N s, together 0.00850456 N s, the push across the slope. The block's velocity reads (−0.00425228 ± 0.0043, −0.00245506 ± 0.0074) m/s: 0.00491011 m/s down the slope, g sin 30° dt.

*t = 0.2.* The block moves at (−0.850456, −0.491011) m/s, 0.982022 m/s down the slope, which is 4.91011 m/s² × 0.2 s: the acceleration of the calculator's answer, read from the run. Its ranges read ±3.6 and ±2.1 m/s: each step's two points are solved afresh, as a new impact found a step late (A7.10), and the ranges grow far faster than the resting stack's, since the block moves along the slope.

**What it shows.** A contact that only pushes along its normal (A7.5) cannot hold a block on any slope: the weight's part along the slope meets nothing. Real surfaces hold, by friction, which Tier 8 adds: a force along the surface, up to μ_s times the normal force at rest and μ_k times it while sliding (Coulomb's law). `tests/test_tier7_block_on_a_slope.py` asks for the steel block to stay put, in Tier 8's vocabulary, and records this failure.

**Try.** Run on past 0.2 s: at 0.337 s the block's angle range has grown to ±7.5 rad and the step refuses, naming A7.19.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
tilt = angles.degrees(decimal("30", DIMENSIONLESS))
across = Vector2(-angles.sin(tilt), angles.cos(tilt))  # the slope's outward normal
scene.add_static_body(
    "Slope",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
    orientation=tilt,
)
scene.add_rigid_body(
    "Block",
    x=decimal("0.55", METRE) * across,
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
    shape=shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)),
    orientation=tilt,
)
scene.stop_at_time(decimal("0.2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 8, "Frictional Forces"; the coefficients for mild steel on mild steel, 0.74 static and 0.57 sliding, as tabulated from R. L. Weber, K. V. Manning and M. W. White, *College Physics*, and the *CRC Handbook of Chemistry and Physics* (Tier 8's register, D8.8).
