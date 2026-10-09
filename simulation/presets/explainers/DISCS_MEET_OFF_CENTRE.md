**The question.** On an air table seen from above, a 1 kg disc of radius 0.1 m slides at 2 m/s and spins at 5 rad/s toward a disc like it at rest, its centre 0.1 m to one side of the other's: a glancing blow, with e = 1. Tier 4 could answer for two points; these discs have a size and a spin. What is kept, and how do they leave?

**The calculator's answer.** Two discs touch when their centres are 0.2 m apart. With the centres 0.1 m apart across the line of motion, the line between them then makes an angle φ with that line, sin φ = 0.1/0.2, φ = 30°, and the contact normal is n = (cos 30°, −sin 30°) = (0.866, −0.5). A disc's contact point lies on the normal through its centre, so the push passes through both centres: r × n = 0 for each, and neither spin changes. Along n the two equal masses at e = 1 swap their velocity components, as Tier 4's equal pucks do: the disc at rest leaves along n at 2 cos 30° = **1.7321 m/s**, the moving one keeps the part across n, 2 sin 30° = **1 m/s**, and they leave at right angles. Kept: momentum (2, 0) kg m/s; kinetic energy ½ m v² + ½ I ω² = 2 + 0.0625 = **2.0625 J**; and angular momentum about the origin, x × m v plus I ω: (−1, 0.05) × (2, 0) + 0.005 × 5 = −0.1 + 0.025 = **−0.075 kg m²/s**.

**In the scene.** A flat scene with no field, seen from above, stepped every 0.1 ms; the bodies meet by contact with e = 1. The **Spinning disc** at (−1, 0.05) m moving at (2, 0) m/s and turning at 5 rad/s; the **Disc at rest** at (0, −0.05) m. The scene stops at 1 s.

**Look.**

*t = 0.4134.* The contact, **proven**: the pair was surely apart a step before and its one point decided. The point is at (−0.0866, 0) m, the normal (0.866019, −0.500011), the impulse **1.73204 N s**. The disc at rest leaves at (1.49998 ± 0.0069, −0.866038 ± 0.0055) m/s, speed 1.73204 m/s; the spinning one at (0.500022 ± 0.0069, 0.866038 ± 0.0055) m/s, speed 1.00002 m/s. The spins read 5 and 0 rad/s, as before. The log's checks: momentum (2, 0) → (2 ± 0.014, 0 ± 0.011) kg m/s, angular momentum −0.075 → −0.075 ± 0.0016 kg m²/s, energy 2.0625 → 2.0625 ± 0.023 J: each **kept**.

*t = 1.* The Laws table: energy, momentum and angular momentum each *kept*, as the environment promises, with no field and no static body.

**What it shows.** At a contact the two bodies take equal and opposite impulses at one point, so the pair's momentum is kept, and so is its angular momentum about any point: J and −J at one place have no net turning effect. The ranges after the contact, ±0.007 m/s, are the lag's: the line of centres can turn by 2 × 2 m/s × 0.1 ms / 0.2 m = 0.002 rad in a step, and the impulse with it. Each disc's own spin is untouched, because a frictionless push passes through its centre; what the discs exchange is orbital angular momentum, x × m v. To pass spin from one disc to the other the push must have a part along the surface: friction, Tier 8's.

**Try.** Give the disc at rest a spin of −3 rad/s: it keeps it, and the angular momentum about the origin stays −0.075 − 0.015 = −0.09 kg m²/s, which the run reads at 1 s as −0.09 ± 0.027 kg m²/s. Set e = 0.5: momentum and angular momentum are kept, and the energy falls from 2.0625 J to 1.50001 ± 0.016 J. Along n the discs met at √3 m/s and leave at half of it, so ¼ (1 − e²) m (√3 m/s)² = 0.5625 J is lost.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("contact")
scene.set_restitution(decimal("1", DIMENSIONLESS))
scene.add_rigid_body(
    "Spinning disc",
    x=Vector2(decimal("-1", METRE), decimal("0.05", METRE)),
    v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
    shape=shapes.Disc(decimal("0.1", METRE)),
    omega=decimal("5", RADIAN_PER_SECOND),
)
scene.add_rigid_body(
    "Disc at rest",
    x=Vector2(0.0 * METRE, decimal("-0.05", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
    shape=shapes.Disc(decimal("0.1", METRE)),
)
scene.stop_at_time(decimal("1", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic collisions) and Lecture 20 (angular momentum); Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006).
