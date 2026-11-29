### The question

A game of pool opens with the break: the cue ball is driven into a triangle of fifteen balls. The cue ball brings all the momentum and all the energy. Where do they go among sixteen balls, and how much of the energy is still motion when the contacts are over?

### The calculator's answer

Every contact is between two balls of one mass m, along the line of their centres (A7.5), so the momentum is kept at each, and with it the sixteen balls' total, m u = 0.17 × 5 = 0.85 kg m/s. The energy is not: a contact with closing speed w along its line takes ½ μ (1 − e²) w² from the motion, μ = m/2 the pair's reduced mass. At e = 0.95 that is 9.75% of ½ μ w².

The first contact is head on. The cue ball at u = 5 m/s gives Ball 1, the apex of the triangle, u (1 + e)/2 = 4.875 m/s, through the impulse j = m u (1 + e)/2 = 0.82875 N s, and keeps u (1 − e)/2 = 0.125 m/s.

Ball 1 then strikes Balls 2 and 3 at once, one on each side of its path, each along a line at an angle θ to it. By symmetry each takes the same impulse j along its own line. Ball 1 loses 2 j cos θ along its path. The restitution law on each line, the two balls parting at e times the speed they met with, gives

j / m = (1 + e) u₁ cos θ / (1 + 2 cos² θ),   u₁' = u₁ − 2 (j/m) cos θ.

The balls stand 2 mm apart, so Ball 1 meets them a little off the triangle's 30°: the run's normal is (0.855605, −0.517629), cos θ = 0.855605, θ = 31.2°. Then j/m = 1.95 × 4.875 × 0.855605 / 2.46412 = 3.30081 m/s, and Ball 1 comes back at 4.875 − 2 × 3.30081 × 0.855605 = −0.773382 m/s. It meets the slow cue ball again.

Ball 2's push sends it along the line toward Ball 4, the next ball on the triangle's edge, and Ball 4's toward Ball 7, and Ball 7's toward Ball 11, the corner. Along each edge the balls pass the blow on as in a cradle, nearly head on. The balls inside the triangle lie off those lines, and with gaps between them no edge ball reaches them.

### In the scene

Seen from above: no pull and no friction, the table's cloth left out. Sixteen balls of radius 0.028575 m and mass 0.17 kg (`shapes.Ball`), the fifteen in a triangle of five rows with 2 mm between neighbours, the cue ball 0.1 m short of the apex at 5 m/s. Every pair meets at e = 0.95. The step is 0.02 ms: a ball at 5 m/s moves 0.1 mm a step, one twentieth of a gap, so the contacts come one after another. The scene stops at 0.03 s.

### Look

At t = 0.00858 s. The cue ball meets Ball 1, proven: j = 0.82875 N s, as the calculator gives. Ball 1 leaves at 4.875 m/s, the cue ball goes on at 0.125 m/s.

At t = 0.00906 s. Ball 1 meets Balls 2 and 3 in one step. The contact is estimated, two points solved one after another.

At t = 0.00968 s, 0.01032 s and 0.01096 s. The blow runs down the two edges: Ball 2 to Ball 4, then Ball 7, then Ball 11; Ball 3 to Ball 6, then Ball 10, then Ball 15. Each normal reads (0.866, ∓0.5), the edge's direction at 30°.

At t = 0.01 s. Ball 1 has come back at −0.773382 ± 0.11 m/s, the calculator's −0.773382 m/s.

At t = 0.01156 s. Ball 1 strikes the cue ball a second time, and the cue ball leaves backward.

At t = 0.03 s. The momentum reads (0.85 ± 0.23, 0 ± 0.2) kg m/s, kept. Its nominal value is 0.85 kg m/s to every digit printed: each contact's two impulses are equal and opposite (A2.18), so the sum moves by rounding alone. The range is the sum of the sixteen balls' velocity ranges times their mass. It is an estimate: it grows from ± 0.034 m/s on the cue ball after the first contact, proven, to ± 0.095 kg m/s for the whole by 0.01 s, after Ball 1 meets Balls 2 and 3 in one step, and to ± 0.23 kg m/s by the end. "Kept" says the start lies within that range. The corner balls 11 and 15 move at (2.64891 ± 0.22, ∓1.52935 ± 0.13) m/s, 3.0587 m/s along the edges at 30.0°. The cue ball moves back at −0.750922 ± 0.15 m/s. The shares of the kinetic energy at the end, from the velocities:

| Balls | Speed | Kinetic energy | Share |
| --- | --- | --- | --- |
| 11 and 15, the corners | 3.0587 m/s | 0.7952 J each | 48.4% each |
| the cue ball | 0.750922 m/s | 0.0479 J | 2.9% |
| 1, 2, 3, 4, 6, 7, 10 | 0.07 to 0.11 m/s | 0.0005 to 0.0010 J each | 0.3% together |
| 5, 8, 9, 12, 13, 14 | 0 | 0 | none |

The total is 1.64342 ± 0.33 J of the 2.125 J at the start: 0.48158 J, 22.7%, went to heat in the nine contacts.

### What it shows

With gaps between the balls, a rigid break is a chain of two-ball contacts along straight lines. The energy follows the lines through the balls' centres, the triangle's two edges, and the corner balls carry 97% of what is left. Six balls inside the triangle never move. Momentum is kept to the end and the energy falls at every contact, by (1 − e²)/2 of the pair's energy along the line, 4.9% in a head-on meeting.

What the engine cannot do. A real rack is tight, its balls touching. Touching rigid balls are struck at once by many contacts, and the outcome depends on the order the contacts are solved in: rigid bodies leave it undecided. The engine reports the outcome as undecided. The same rack with 0.2 mm gaps at 10 m/s and 0.1 ms steps solves several contacts in one step, its ranges widen, and the step refuses at 8.2 ms: Balls 4 and 7's "centres may coincide" (A7.3, A7.19). A tight rack needs contacts that take time, Tier 9's springs, where a blow crosses each ball at its speed of sound. The cloth, the cushions and the pockets are left out, and so is the spin the cloth gives each ball as it slides (the side view of [A cue ball slides, then rolls](preset:CUE_BALL_SLIDES_THEN_ROLLS)).

### Try

Set every pair's restitution to 1: each contact keeps the energy, and the sixteen balls end with the 2.125 J they began with. Strike at 10 m/s: rigid contacts scale with the speed, so every velocity doubles and every share stays as it is, though the step must halve to keep a ball's travel in a step at a twentieth of a gap.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.00002", SECOND))
scene.set_collisions("contact")
scene.set_restitution(BALLS)
gap = decimal("0.002", METRE)  # each ball 2 mm clear of its neighbours
pitch = RADIUS * 2.0 + gap  # centre to centre along a row
row_step = pitch * sqrt(decimal("3", DIMENSIONLESS)) * 0.5  # the rows' spacing
number = 1
for row in range(5):
    for k in range(row + 1):
        place = Vector2(row_step * float(row), pitch * (float(k) - 0.5 * float(row)))
        scene.add_rigid_body(
            f"Ball {number}", x=place, v=STILL, mass=MASS, shape=shapes.Ball(RADIUS)
        )
        number += 1
scene.add_rigid_body(
    "Cue ball",
    x=Vector2(decimal("-0.1", METRE), 0.0 * METRE),
    v=Vector2(decimal("5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=MASS,
    shape=shapes.Ball(RADIUS),
)
scene.stop_at_time(decimal("0.03", SECOND))
```

`RADIUS`, `MASS`, `BALLS` (e = 0.95) and `STILL` are in `simulation/presets/tier7_billiards.py`.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic and inelastic collisions). The restitution between phenolic balls, e = 0.95, and the ball's size and weight are the scene's choices near a pool ball's, untraced from this session (`docs/project/sources/TO_READ.md`); the cue ball's 5 m/s is a soft break, chosen.
