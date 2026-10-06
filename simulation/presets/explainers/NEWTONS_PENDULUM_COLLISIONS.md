**The question.** In 1687 two rules of collision stood side by side. Descartes's, of 1644, kept the *quantity of motion*, each body's size times its speed, added up without regard to direction. Newton's kept the same product with its direction, the momentum, so that the changes of motion of two bodies that meet are equal and opposite. Newton tested his with pendulums of ten feet. Which rule do his pendulums uphold, and by how many standard uncertainties does the other miss?

**The calculator's answer.** Newton's Scholium works three cases for equal balls, counting motion in *parts*: A with 9 parts strikes B at rest; A with 12 meets B coming back with 6; A with 14 overtakes B with 5. In the scene a part is 0.1 kg m/s on a 1 kg ball. The balls of wool he used part with a relative speed about 5/9 of the speed they meet with, so Tier 7's impulse at a point, j = (1 + e) u/K with e = 5/9 and K = 1/m_A + 1/m_B = 2 kg⁻¹, gives A and B **2 and 7**, **−2 and 8**, and, for the overtaking case at e = 1, **5 and 14** parts. In every case A loses what B gains: the imbalance of the two changes, (Δp_A + Δp_B)/p_A, is **0**. Descartes's rules give, for the first case (his rule 6, a body at rest equal to the one that strikes it), A coming back with ¾ of its speed and B leaving with ¼: changes of −15.75 and +2.25 parts, an imbalance of **−1.5**. For the second (his rule 3, equal bodies head on, the faster prevailing) both go on at the mean speed, 9 parts each: changes of −3 and +15, an imbalance of **+1**. For the third (his rule 7, one overtaking another) both go on at 9.5: changes of −4.5 and +4.5, an imbalance of **0**. Newton found the changes equal "without an error of 3 inches" in chords of at least 8 feet, a stated maximum of 3/96 = 1/32 of the motion, whose standard uncertainty is (1/32)/√3 = **0.018** (A0.40).

**In the scene.** A flat scene, its bodies colliding at their contacts (Tier 7), stepped every 0.2 ms. Three pairs of discs of 1 kg and radius 0.1 m, 0.6 m apart, one pair per case at heights 1, 0 and −1 m: **A, case 1** at 0.9 m/s and **B, case 1** at rest; **A, case 2** at 1.2 m/s and **B, case 2** at −0.6 m/s; **A, case 3** at 1.4 m/s and **B, case 3** at 0.5 m/s. The restitution between the first two pairs is 5/9 and between the third 1. The scene stops at 0.6 s.

**Look.**

*t = 0.* The Evidence panel sets each theory's prediction beside Newton's measurement, 0 ± 0.018: Newton's imbalance, 0 within 5 × 10⁻¹⁶, *agrees* in all three cases. Descartes's agrees in case 3 and *disagrees* in the other two, at **83.1σ** in case 1 and **55.4σ** in case 2.

*t = 0.2224.* The pair of case 2 meets, closing at 1.8 m/s across a gap of 0.4 m.

*t = 0.4446.* The pairs of cases 1 and 3 meet, each closing at 0.9 m/s across the same gap.

*t = 0.6.* Case 1 reads (0.2 ± 0.0025, 0) and (0.7 ± 0.0025, 0) m/s; case 2, (−0.2 ± 0.01, 0) and (0.8 ± 0.01, 0) m/s; case 3, (0.5 ± 0.011, 0) and (1.4 ± 0.011, 0) m/s: Newton's 2 and 7, −2 and 8, 5 and 14 parts. The Laws table reads momentum *kept* and energy *changes, as the environment allows*, its reason the restitution of 5/9, below 1.

**What it shows.** The quantity a collision keeps has a direction. Descartes's sum of sizes times speeds survives where both bodies move one way, as in case 3, where speed and velocity coincide; where one body comes back, it fails Newton's pendulums by fifty to eighty standard uncertainties. Wallis, Wren and Huygens, answering the Royal Society's call of 1668 for the laws of collision, each gave rules that keep momentum with its direction. Momentum is kept in all three cases, while kinetic energy is lost in the first two: a collision keeps momentum whatever the bodies are made of, and its kinetic energy only when they are perfectly elastic.

**Try.** Set the restitution of case 1's pair to 1, `scene.set_pair_restitution` on its two bodies with `decimal("1", DIMENSIONLESS)`: A stops and B leaves with all 9 parts, 0.9 m/s, the stop shot of Tier 4's elastic collision, and Descartes's imbalance for the case is still −1.5.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0002", SECOND))
scene.set_collisions("contact")
wool = decimal("5", DIMENSIONLESS) / decimal("9", DIMENSIONLESS)
for case, height, before_a, before_b, e in (
    ("1", "1", "0.9", "0", wool),
    ("2", "0", "1.2", "-0.6", wool),
    ("3", "-1", "1.4", "0.5", decimal("1", DIMENSIONLESS)),
):
    a = scene.add_rigid_body(
        f"A, case {case}",
        x=Vector2(decimal("-0.3", METRE), decimal(height, METRE)),
        v=Vector2(decimal(before_a, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
    b = scene.add_rigid_body(
        f"B, case {case}",
        x=Vector2(decimal("0.3", METRE), decimal(height, METRE)),
        v=Vector2(decimal(before_b, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
    scene.set_pair_restitution(a.id, b.id, e)
scene.stop_at_time(decimal("0.6", SECOND))
```

**Sources.** I. Newton, *Philosophiae Naturalis Principia Mathematica* (1687), the Scholium after the Laws of Motion, translated by A. Motte (1729) (the pendulums, the three cases, the balls of wool, 5 to 9); R. Descartes, *Principia Philosophiae* (1644), Part II, articles 46–52 (the seven rules of collision); J. Wallis, C. Wren and C. Huygens, papers on the laws of motion in collisions, *Phil. Trans. R. Soc.* 3 (1668), 864–868, and 4 (1669), 925–928; NEWTON_COLLISIONS dataset.
