### The question

In 1602 Galileo wrote to Guidobaldo del Monte that pendulums of one length swing in equal times whatever their arcs, and in the Two New Sciences of 1638 he had Salviati say that two such pendulums, one swung through a wide arc and one through a narrow, keep the same count of swings. Stillman Drake read the claim as a wide swing of 80° set beside a narrow one of 2°. Two 1 m pendulums are let go together, at 80° and at 2°. Do they keep time?

### The calculator's answer

A bob on a cord of length L obeys θ̈ = −(g/L) sin θ. For small swings sin θ ≈ θ and the motion is harmonic, with the period T₀ = 2π √(L/g) whatever the arc. That is Galileo's law, and it is the small-angle limit (A9.23). Energy gives the exact period: from rest at θ₀, ½ L θ̇² = g (cos θ − cos θ₀), so

T = 4 √(L/g) ∫₀^θ₀ dθ / √(2 (cos θ − cos θ₀)) = (2 T₀/π) K(sin(θ₀/2)),

with K the complete elliptic integral of the first kind. Gauss found that K(k) = π / (2 M(1, √(1 − k²))), M the arithmetic-geometric mean: a₍ₙ₊₁₎ = (aₙ + bₙ)/2, b₍ₙ₊₁₎ = √(aₙ bₙ), every bₙ ≤ M ≤ aₙ, the gap squaring at each step. So

T / T₀ = 1 / M(1, cos(θ₀/2)),

a bracket the engine works with ranges in five or six steps (mathematics/elliptic_period.py). In the scene's Earth, g = 9.82022 m/s² at the bobs, so T₀ = 2.00502 s, and

| θ₀ | T / T₀ | T |
|---|---|---|
| 2° | 1.00008 | 2.00518 s |
| 80° | 1.13749 | 2.28070 s |

The wide pendulum loses 0.27552 s a swing, and falls a whole swing behind the narrow one after 1 / (1.13749 / 1.00008 − 1) = 7.28 of the narrow one's swings. Galileo's claim fails as stated.

### In the scene

A flat scene on the Earth, stepped every 0.5 ms by velocity Verlet. Each bob is a body of 1 kg on a cord, a spring of 10⁵ N/m and rest length 1 m, from a pivot 2 m up: "At 80 degrees" from (1.5, 2) m, "At 2 degrees" from (−1.5, 2) m, each let go from rest. A stiff spring is the cord's model: at the bottom of the 80° swing it carries g (3 − 2 cos 80°) = 26.05 N and stretches 0.26 mm, which lengthens the period by at most 0.26 mm / (2 × 1 m) of itself, 0.0003 s. The spring's own period, 2π √(m/k) = 20 ms, is short beside the swing, and ω dt = 0.16 for it. A watch on each bob notices every crossing of the vertical through its pivot. The run stops at 2.9 s.

### Look

At t = 0 s. The bobs are at rest, the wide one at (2.48481, 1.82635) m, the narrow one at (−1.46510, 1.00061) m.

At t = 0.57025 ± 0.00025 s. The wide bob crosses below its pivot, a quarter swing done; the narrow one crossed at 0.50125 ± 0.00025 s, sooner.

At t = 1.0 s. The cord of the wide pendulum carries 5.7 N as it swings up the far side, and the narrow cord about 17 N, near the bottom. The system's energy is 27.7614 ± 0.0046 J, its start.

At t = 2.85125 ± 0.00025 s. The wide bob's third crossing. Its first and third crossings are a whole period apart: T = 2.85125 − 0.57025 = 2.2810 ± 0.0005 s, and the exact 2.28070 s lies within it. The narrow bob's first and third crossings, at 0.50125 and 2.50675 s, give 2.0055 ± 0.0005 s, holding both the exact 2.00518 s and the harmonic 2.00502 s: at 2° the run's windows cannot tell them apart.

At t = 2.9 s. The energy reads 27.7614 ± 0.017 J beside its start, kept.

### What it shows

A pendulum keeps its period whatever its swing only while the swing is small. Its restoring torque, m g L sin θ, falls below the harmonic m g L θ as the angle grows, so the wide bob is pulled back more weakly and takes longer. At 2° the difference is 8 parts in 10⁵, below anything Galileo's counting could find; at 80° it is 13.7%, a whole swing lost in seven. One way the claim could survive a test by counting: air drag shrinks a wide swing of a light bob within a few swings, and the later swings of both pendulums are then small arcs, which keep time. Huygens, who knew the circle's pendulum was not isochronous, built the cycloid's in 1673 (Tier 10).

### Try

Set the wide pendulum to 30°: T / T₀ = 1.01741, a swing lost in 58 of the narrow one's swings. Set the stiffness to 10³ N/m: the cord stretches 2.6 cm at the bottom of the 80° swing and the period lengthens past the window. Add a dashpot of 0.05 kg/s from each bob to its pivot: the wide swing shrinks and its period with it.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("earth")
for name, across, swing in (("At 80 degrees", "1.5", "80"), ("At 2 degrees", "-1.5", "2")):
    pivot = Vector2(decimal(across, METRE), decimal("2", METRE))
    start = decimal(swing, DIMENSIONLESS) - decimal("90", DIMENSIONLESS)
    bob = scene.add_body(
        name,
        x=pivot + polar(decimal("1", METRE), degrees(start)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_spring(f"{name}, cord", bob.id, decimal("100000", STIFFNESS), anchor=pivot,
                     rest_length=decimal("1", METRE))  # fmt: skip
    scene.watch_position(bob.id, pivot[0], axis=0)
scene.stop_at_time(decimal("2.9", SECOND))
```

### Sources

G. Galileo to Guidobaldo del Monte, Padua, 29 November 1602 (D9.1 of docs/project/plans/archive/tier9.md; the letter's wording is to verify). G. Galileo, Discorsi e dimostrazioni matematiche intorno a due nuove scienze (Leiden, 1638), First Day (the page and wording to verify). S. Drake, "New light on a Galilean claim about pendulums", Isis 66, 92 to 95 (1975). R. Ariotti, "Galileo on the isochrony of the pendulum", Isis 59 (1968). C. F. Gauss, on the arithmetic-geometric mean (1799, published in his Werke, vol. 3). MIT 8.01 (Walter Lewin, Fall 1999), Lecture 10: the pendulum and simple harmonic motion. Galileo's claim has no figure with an uncertainty, so the Evidence panel shows none; the comparison is with his statement.
