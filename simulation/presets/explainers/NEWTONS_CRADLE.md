**The question.** Five 1 kg discs of radius 0.1 m lie in a row on an air table, the last four 2 mm apart. The first slides into them at 1 m/s with e = 1. A Newton's cradle on a desk answers with a ball leaving the far end; these discs hang from nothing. Does the row do the same, and why one disc leaves and no other number?

**The calculator's answer.** Two equal masses meeting head on at e = 1 swap their velocities: momentum, m u = m u₁' + m u₂', and restitution, u₂' − u₁' = u, give u₁' = 0 and u₂' = u. So Disc 1 stops dead and Disc 2 leaves at 1 m/s; Disc 2 closes its 2 mm gap in 2 ms and does the same to Disc 3, and so on down the row. Disc 1 strikes at (0.3 − 0.2) m / 1 m/s = **0.1 s**, the others about 2 ms apart, and Disc 5 leaves at **1 m/s** with the row's momentum, 1 kg m/s, and its energy, 0.5 J. Two discs leaving at 0.5 m/s each would carry the momentum and half the energy; one disc at 1 m/s carries both.

**In the scene.** A flat scene with no field, seen from above, stepped every 0.1 ms, the discs meeting by contact with e = 1. **Disc 1** at (−0.3, 0) m moving at 1 m/s; **Disc 2** to **Disc 5** at rest at x = 0, 0.202, 0.404 and 0.606 m. The scene stops at 0.5 s.

**Look.**

*t = 0.1001.* The first contact, in the Contacts tab: Disc 1 and Disc 2, an impulse of 1 N s, m u. Disc 1's velocity becomes (0 ± 0.002, 0 ± 0.001) m/s and Disc 2's (1 ± 0.002, 0 ± 0.001) m/s; momentum, angular momentum and energy each kept, as they must be.

*t = 0.1063.* The fourth contact, Disc 4 and Disc 5, 1 N s again: the blow has run down the row in 6.2 ms, a gap of 2 mm closed at 1 m/s in each 2.1 ms, to the step.

*t = 0.5.* Disc 5 at (0.9997 ± 0.006, 0) m moving at 1 ± 0.015 m/s, by hand 0.606 + 1 × (0.5 − 0.1063) = 0.9997 m; the other four at rest. The system's momentum reads (1 ± 0.03, 0 ± 0.0082) kg m/s and its kinetic energy 0.5 ± 0.015 J, both kept.

**What it shows.** A row of equal masses at e = 1 passes a blow along one pair at a time, each pair swapping velocities, and only one disc can leave with both the momentum and the energy. The ranges grow at each contact, ±0.002 m/s after the first and ±0.015 m/s after the fourth: each contact began up to a step before it was found, and the ranges declare it. The discs here are rigid and the gaps real; in a cradle of steel balls touching one another, the blow travels through them as a wave at the speed of sound, and the notes tell what that changes.

**Try.** Set e = 0.9 before running: each pair keeps a little of the blow, so every disc moves on, Disc 1 at 0.05 m/s, Discs 2 to 4 at 0.0475, 0.0451 and 0.0429 m/s, and Disc 5 at 0.8145 m/s; the kinetic energy falls to 0.336 ± 0.0098 J. Give Disc 1 a speed of 2 m/s: Disc 5 leaves at 2 m/s and the others stand.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("contact")
scene.set_restitution(decimal("1", DIMENSIONLESS))
for k, x in enumerate(("-0.3", "0", "0.202", "0.404", "0.606")):
    scene.add_rigid_body(
        f"Disc {k + 1}",
        x=Vector2(decimal(x, METRE), 0.0 * METRE),
        v=Vector2(decimal("1" if k == 0 else "0", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
scene.stop_at_time(decimal("0.5", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 16, "Collisions - Elastic and Inelastic - Center of Mass Frame of Reference"; Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006).
