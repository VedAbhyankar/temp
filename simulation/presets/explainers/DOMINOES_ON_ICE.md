**The question.** Four dominoes, 0.05 m by 0.3 m and 0.1 kg each, stand upright on frictionless ice on the Earth, 5 cm apart. The first is pushed along the ice at 1 m/s. On a table it would strike the second, tip it over, and the row would fall. What happens on ice?

**The calculator's answer.** On a table a domino falls because friction holds its foot while the blow near its top turns it. Ice holds nothing: a frictionless contact pushes along its normal. Two dominoes meet face to face, the normal level, and the push acts at the two corners of the face, one above the centre and one below, so their turning effects cancel. The dominoes meet one another with e = 1, and the ice with e = 0, which only holds them up. Each strike is then a head-on collision of equal masses at e = 1: the striker stops, and the struck domino skates off at **1 m/s**, upright, as in a Newton's cradle. The strikes come at **0.05, 0.1 and 0.15 s**, each gap of 5 cm closed at 1 m/s.

**In the scene.** A flat scene on the Earth, stepped every 0.5 ms. The **Ice**, a static box 4 m wide with its top at y = 0. **Domino 1** to **Domino 4** stand on it at x = 0, 0.1, 0.2 and 0.3 m, their centres 0.15 m up; Domino 1 moves at 1 m/s. The scene's e is 0, and each pair of neighbouring dominoes has its own, e = 1. The scene stops at 0.4 s. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0341 m/s² to a body's acceleration, 0.35% of its pull, at 1 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.05.* Domino 1 strikes Domino 2. The Contacts tab holds both dominoes and the ice in one island: the two face points take 0.0499596 and 0.0500405 N s, together 0.1 N s, m × 1 m/s, in nearly equal halves. Domino 1 leaves at (−1.1 × 10⁻⁶ ± 0.018, 0) m/s and Domino 2 at (1 ± 0.018, 0) m/s.

*t = 0.15.* Domino 3 strikes Domino 4, which leaves at 1 ± 0.12 m/s.

*t = 0.4.* Domino 4 at (0.550001 ± 0.059, 0.149999 ± 0.0098) m, by hand 0.3 + 1 × 0.25 = 0.55 m; the others stand where they stopped, at x = 0.05, 0.15 and 0.25 m. Every domino's angle reads −4.2 × 10⁻⁵ rad: it stands, tilted by 42 µrad, the trace of its two feet solved one after the other at every step, as the stack's boxes tilt. The system's kinetic energy reads 0.0500004 ± 0.013 J, the 0.05 J Domino 1 began with.

**What it shows.** Toppling needs friction. A frictionless push along a level normal, at two points that straddle the centre, turns nothing, and a row of dominoes on ice passes momentum and energy along as a Newton's cradle does. The real planet shows in the readings too: Domino 4, standing at x = 0.3 m before it is struck, moves at −4.6 × 10⁻⁸ m/s at 0.1 s, by hand −g (x / R) t = −9.82 × 4.7 × 10⁻⁸ × 0.1 m/s. The Earth's centre lies straight below the origin, so at x = 0.3 m the pull leans back toward it by x / R = 4.7 × 10⁻⁸ rad, and flat ice is a very shallow bowl. Friction is Tier 8's.

**Try.** Run on past 0.4 s: the standing dominoes rest on the ice through contacts solved afresh at every step, their ranges growing, until at 2.158 s the step refuses, naming A7.19, as the stack does sooner.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
scene.add_static_body(
    "Ice",
    x=Vector2(decimal("1", METRE), decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
)
dominoes = []
for k, x in enumerate(("0", "0.1", "0.2", "0.3")):
    domino = scene.add_rigid_body(
        f"Domino {k + 1}",
        x=Vector2(decimal(x, METRE), decimal("0.15", METRE)),
        v=Vector2(decimal("1" if k == 0 else "0", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.1", KILOGRAM),
        shape=shapes.Box(decimal("0.05", METRE), decimal("0.3", METRE)),
    )
    if dominoes:
        scene.set_pair_restitution(dominoes[-1].id, domino.id, decimal("1", DIMENSIONLESS))
    dominoes.append(domino)
scene.stop_at_time(decimal("0.4", SECOND))
```

**Sources.** Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006); MIT 8.01 Fall 1999 (Lewin), Lecture 16, "Collisions - Elastic and Inelastic - Center of Mass Frame of Reference".
