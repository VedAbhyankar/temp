### The question

In 1668 the Royal Society asked for the laws of bodies that strike one another. Wallis answered for soft bodies that stay together; Wren and Huygens, within weeks of each other, for hard bodies that rebound, and their rules agreed. Descartes had given seven rules of collision in 1644, and most were wrong: by his fourth rule a body at rest can never be moved by a smaller one, however fast. What do hard bodies do when they meet, and what stays the same?

### The calculator's answer

Huygens built his rules from two premises. Equal bodies meeting with equal and opposite speeds rebound with the same speeds, by symmetry. And the same collision seen from a boat gliding along the bank is a collision too: a law of collision holds in every frame moving uniformly (Galilean relativity). From these he found that equal bodies exchange their velocities, and that the speed with which two hard bodies separate equals the speed with which they approached.

In modern terms, for masses m_A and m_B with velocities u_A and u_B along the line of centres, Tier 4's elastic collision (A4.6) keeps the momentum and the kinetic energy:

m_A u_A + m_B u_B = m_A v_A + m_B v_B,   ½ m_A u_A² + ½ m_B u_B² = ½ m_A v_A² + ½ m_B v_B².

Subtracting and dividing by the momentum change gives Huygens's rule, v_B − v_A = −(u_B − u_A), and the solution

v_A = ((m_A − m_B) u_A + 2 m_B u_B) / (m_A + m_B),   v_B = ((m_B − m_A) u_B + 2 m_A u_A) / (m_A + m_B).

Huygens's Proposition XI states the second law in his words: the sum of each body's size times its speed squared is the same before and after. Leibniz later called m v² the vis viva, the living force; it is twice the kinetic energy.

Four pairs show the rules. Each is a pair of bodies with a radius of 0.05 m, A to the left:

| Pair | m_A, u_A | m_B, u_B | v_A, v_B by the formulas |
| --- | --- | --- | --- |
| Equal | 1 kg, 2 m/s | 1 kg, 0 | 0, 2 m/s |
| Boat | 1 kg, 3 m/s | 1 kg, 1 m/s | 1 m/s, 3 m/s |
| Inverse | 1 kg, 3 m/s | 3 kg, −1 m/s | −3 m/s, 1 m/s |
| Heavy at rest | 1 kg, 4 m/s | 3 kg, 0 | −2 m/s, 2 m/s |

The boat pair is the equal pair seen from a boat moving at −1 m/s along the line: add 1 m/s to every velocity of the equal pair and its collision becomes the boat pair's. The inverse pair is Huygens's Proposition VIII: speeds inversely as the bodies, m_A u_A = −m_B u_B, so the total momentum is zero, and each body leaves with its own speed reversed. In the heavy-at-rest pair a body at rest three times as heavy as the striker is moved, against Descartes's fourth rule, and the striker comes back.

### In the scene

A flat scene with no pull, stepped every 0.1 ms, collisions elastic. The pairs run in four rows 0.4 m apart. The equal and boat pairs start 0.5 m apart and meet at 0.2 s; the inverse and heavy-at-rest pairs start 1 m apart and meet at 0.225 s.

### Look

At t = 0. The system's momentum is 10 kg m/s, the sum of 2, 4, 0 and 4. Its kinetic energy is 21 J: 2 J, 5 J, 6 J and 8 J for the four pairs.

At t = 0.21 s. The equal and boat pairs have met. Equal A stands at −0.0998 m with 0 ± 8.3 × 10⁻¹⁶ m/s, and Equal B moves at 2 m/s. Boat A moves at 1 m/s and Boat B at 3 m/s: from the boat, as on the shore, the striker stops and the other takes its speed. The inverse and heavy-at-rest pairs are still closing, 0.06 m and 0.06 m short of touching.

At t = 0.5 s. Every pair has met once. Inverse A moves at −3 ± 2.5 × 10⁻¹⁵ m/s and Inverse B at 1 ± 8.2 × 10⁻¹⁶ m/s: each has its own speed back, reversed. Heavy at rest A comes back at −2 m/s, and B leaves at 2 m/s. The momentum reads 10 ± 1.5 × 10⁻¹⁴ kg m/s and the energy 21 ± 2.8 × 10⁻¹⁴ J, as at the start. Each pair parts at the speed it met with: 2, 2, 4 and 4 m/s.

### The evidence

Neither Wren nor Huygens printed measured figures with his rules in the 1669 Philosophical Transactions; Wren's were shown to the Society with pendulums. Newton's pendulums of the Scholium are the earliest measured test of the rules as this project holds it: the changes of motion of each pair equal and opposite within 3 inches in 8 feet, 1/32 of the motion. Each pair's imbalance after its collision is 2 × 10⁻¹² or less: allowed. Newton's same pendulums found real balls part slower than they meet, 15/16 for glass and 5/9 for wool, and the hard bodies of Huygens and Wren are the limit e = 1 ([Newton's ten-foot pendulums](preset:NEWTONS_PENDULUMS)).

### What it shows

Two conserved quantities fix a head-on collision of hard bodies: the momentum, Σ m v, and the vis viva, Σ m v². Descartes had a third candidate, the quantity of motion Σ m |v| with no sign, and collisions do not keep it in general: the equal, boat and inverse pairs keep it, 2, 4 and 6 kg m/s, but the heavy-at-rest pair takes it from 4 kg m/s to 8 kg m/s. Momentum keeps its sign, and the vector is the conserved quantity. Huygens's boat makes the rules frame-free: any collision is an equal or an inverse pair seen from some boat, the frame of the centre of mass.

### Try

Set the collisions to "stick": the equal pair goes on together at 1 m/s and half its 2 J is lost, Wallis's soft bodies. Ride with the boat: subtract 1 m/s from the boat pair's start velocities, and its run is the equal pair's to every digit.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("elastic")
for row, y, first, second in (
    ("Equal", "0.6", ("1", "-0.5", "2"), ("1", "0", "0")),
    ("Boat", "0.2", ("1", "-0.5", "3"), ("1", "0", "1")),
    ("Inverse", "-0.2", ("1", "-0.5", "3"), ("3", "0.5", "-1")),
    ("Heavy at rest", "-0.6", ("1", "-0.5", "4"), ("3", "0.5", "0")),
):
    for side, (mass, x, v) in (("A", first), ("B", second)):
        scene.add_body(
            f"{row} {side}",
            x=Vector2(decimal(x, METRE), decimal(y, METRE)),
            v=Vector2(decimal(v, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal(mass, KILOGRAM),
            radius=decimal("0.05", METRE),
        )
scene.stop_at_time(decimal("0.5", SECOND))
```

### Sources

C. Wren, "Lex naturae de collisione corporum", and C. Huygens, "Regles du mouvement dans la rencontre des corps", Philosophical Transactions 3 and 4 (1669); C. Huygens, De motu corporum ex percussione (1703), Propositions VIII and XI; R. Descartes, Principia philosophiae (1644), Part II, the rules of collision; I. Newton, Principia (Motte, 1729), the Scholium after Corollary VI; MIT 8.01 Fall 1999 (Lewin), Lecture 16. The papers' pages are listed in docs/project/sources/TO_READ.md, unread.
