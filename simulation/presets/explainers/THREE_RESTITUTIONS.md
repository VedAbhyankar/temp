### The question

A 1 kg disc at 2 m/s strikes a 2 kg disc at rest, head on. The momentum after the blow is fixed at 2 kg m/s whatever the discs are made of. The energy is free to fall. What sets how much falls, how much can fall, and where does it go?

### The calculator's answer

Along the line of centres the blow is one impulse j, equal and opposite on the two discs (A7.5). The coefficient of restitution e sets the parting speed to e times the closing speed u (A7.6):

v_B − v_A = e u,   m_A v_A + m_B v_B = m_A u.

So j = (1 + e) μ u, with the reduced mass μ = m_A m_B / (m_A + m_B) = 2/3 kg, and

v_A = u (m_A − e m_B) / (m_A + m_B),   v_B = u m_A (1 + e) / (m_A + m_B).

The kinetic energy splits into the centre of mass's, ½ (m_A + m_B) V², with V = m_A u / (m_A + m_B) = 2/3 m/s, and the relative motion's, ½ μ (relative speed)². The first is fixed by momentum, 2/3 J. The second is ½ μ u² = 4/3 J before the blow and ½ μ e² u² after it. The energy lost is

ΔK = ½ μ (1 − e²) u².

| e | v_A | v_B | j | ΔK |
| --- | --- | --- | --- | --- |
| 1, elastic | −2/3 m/s | 4/3 m/s | 8/3 N s | 0 |
| 0.5, inelastic | 0 | 1 m/s | 2 N s | 1 J |
| 0, perfectly inelastic | 2/3 m/s | 2/3 m/s | 4/3 N s | 4/3 J |

The most a collision can lose is the energy of the relative motion, 4/3 J of the 2 J. The 2/3 J of the centre of mass's motion stays, since momentum must.

### In the scene

A flat scene with no pull, stepped every 0.1 ms, contacts between rigid discs of radius 0.05 m (A7.13). Three pairs in rows 0.3 m apart, each A 2 mm short of its B, every pair with its own restitution: 1, 0.5 and 0. They meet at 1 ms. The scene stops at 1.5 ms.

### Look

At t = 0. The system's energy is 6 J, 2 J a pair, and its momentum 6 kg m/s.

At t = 0.001 s. The three contacts. The impulses are 2.66667, 2 and 1.33333 N s, as the table gives. Elastic A comes back at −0.666667 ± 0.021 m/s and Elastic B leaves at 1.33333 ± 0.011 m/s. Inelastic A stops, 0 ± 0.016 m/s, and Inelastic B leaves at 1 ± 0.008 m/s. The perfectly inelastic pair moves on together at 0.666667 m/s.

At t = 0.0015 s. The energy reads 3.66667 ± 0.12 J: 2 J for the elastic pair, 1 J for the inelastic and 2/3 J for the perfectly inelastic. The 2.33333 J missing is 0 + 1 + 4/3 J. The Laws table shows energy changing from 1 ms. The perfectly inelastic pair is still touching, and the step finds its contact again at every step, with no impulse, j = 0, and a range a little wider each time: its velocities read 0.666667 ± 0.031 and ± 0.027 m/s after five steps. A contact that lasts is Tier 8's, which keeps it from one step to the next.

### Where the energy goes

A rigid disc has no inside, so the engine books the lost energy as gone (A7.18). A real body keeps it in two forms. Part becomes vibration: the blow starts waves in each body, and in [Rigid against deformable](preset:RIGID_AGAINST_DEFORMABLE) a steel bar struck by a shorter one keeps 46% of the energy as vibration, the same amount a rigid pair with e = 0.557 would lose. Part becomes heat: the material's internal friction damps those waves, and a dent or a crumple turns energy to heat at once. Measured restitutions lie between 0 and 1, from about 5/9 for Newton's wound wool to 15/16 for his glass ([Newton's pendulum collisions](preset:NEWTONS_PENDULUMS)).

### What it shows

Momentum fixes the centre of mass's share of the energy, and restitution sets how much of the rest survives: (1 − e²) of the relative motion's energy is lost. Elastic and perfectly inelastic are the ends of one rule, and the perfectly inelastic collision loses the most that momentum allows, which is why a body that sticks to another always leaves at V.

### Try

Make A and B equal, 1 kg each: μ = 0.5 kg, and the perfectly inelastic pair loses ½ × 0.5 × 4 = 1 J, half of the 2 J, and the elastic one is a stop shot. Strike the 2 kg disc with a 0.01 kg one at e = 0: μ = 0.00995 kg, and 99.5% of the striker's energy is lost, the sticking bullet of a ballistic pendulum.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("contact")
for row, e, y in (("Elastic", "1", "0.3"), ("Inelastic", "0.5", "0"),
                  ("Perfectly inelastic", "0", "-0.3")):
    a = scene.add_rigid_body(
        f"{row} A",
        x=Vector2(decimal("-0.102", METRE), decimal(y, METRE)),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Disc(decimal("0.05", METRE)),
    )
    b = scene.add_rigid_body(
        f"{row} B",
        x=Vector2(0.0 * METRE, decimal(y, METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
        shape=shapes.Disc(decimal("0.05", METRE)),
    )
    scene.set_pair_restitution(a.id, b.id, decimal(e, DIMENSIONLESS))
scene.stop_at_time(decimal("0.0015", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic and inelastic collisions); D. Kleppner and R. Kolenkow, An Introduction to Mechanics (1973), §4.8, collisions and the centre of mass; I. Newton, Principia (Motte, 1729), the Scholium after Corollary VI.
