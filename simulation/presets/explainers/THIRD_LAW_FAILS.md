**The question.** Newton's third law says the forces of two bodies on each other are equal and opposite, along the line between them (A2.18). Coulomb's force keeps it. Do the magnetic forces of two moving charges keep it?

**The calculator's answer.** Take q₁ at (−1, 0, 0) m moving along +x at 10⁶ m/s toward q₂ at the origin, which moves along +y at 10⁶ m/s, both 1 μC. Each charge makes at the other's place the slow-speed field B = (μ₀/4π) q v × r̂/r² (A11.13, the Biot–Savart law for a point charge, true to v²/c² = 1.1 × 10⁻⁵ here). At q₁ the field of q₂ has v₂ × r̂ = ŷ × (−x̂) = +ẑ, of size 10⁻⁷ × 10⁻⁶ × 10⁶/1 = 10⁻⁷ T, so q₁ feels q₁ v₁ × B = 10⁻⁶ × 10⁶ × 10⁻⁷ x̂ × ẑ = −10⁻⁷ ŷ N: at right angles to the line between them. At q₂ the field of q₁ has v₁ × r̂ = x̂ × x̂ = 0, so q₂ feels no magnetic force. The Coulomb pair is k q²/r² = 8.98755 mN, equal and opposite along x. So the total force on the pair is (0, −10⁻⁷) N at the start and the momentum of the pair changes: the third law fails for the magnetic force, in its strong form (equal, opposite and along the line) and in its weak form (equal and opposite) too.

**In the scene.** A scene in space. **q1, approaching along x** at (−1, 0, 0) m with (10⁶, 0, 0) m/s and **q2, moving along y** at the origin with (0, 10⁶, 0) m/s, each 1 μC and 10⁶ kg, so that no force shown changes their motion over the run (Tier 8's driven bodies would do it by decree; the mass does it by a ratio of 10⁻²⁰ between the Coulomb energy, 8.98755 mJ, and the kinetic energy, 5 × 10¹⁷ J). set_magnetism_between_charges switches on each moving charge's field at the others (A11.13). The step is 10 ns and the run stops after 10 steps, 0.1 μs, in which the bodies move 0.1 m.

**Look.**

*t = 0.* The electric force on q1 reads (−8.98755 × 10⁻³ ± 4.1 × 10⁻¹², 0, 0) N and on q2 (8.98755 × 10⁻³ ± 4.1 × 10⁻¹², 0, 0) N: an equal and opposite pair. The magnetic force on q1 reads (0, −1 × 10⁻⁷ ± 4.5 × 10⁻¹⁷, 0) N and on q2 (0, 0, 0) N: one has a force and the other none. The Laws table gives energy as kept and momentum and angular momentum as not promised, with the reason named: magnetic forces between moving charges are no equal and opposite pair (A11.13).

*t = 1e-7.* The bodies are at (−0.9, 0, 0) and (0, 0.1, 0) m. On q1 the electric force reads (−0.0108934, −0.00121038, 0) N and the magnetic (0, −1.21205 × 10⁻⁷, 0) N; on q2 the electric force is the negative of q1's and the magnetic reads (1.34673 × 10⁻⁸, 0, 0) N: now q2 feels one too, because q₁'s velocity is no longer along the line to it, but the two magnetic forces are neither equal nor opposite, and neither lies along the line between the bodies. The powers of both magnetic forces read 0 W within 10⁻²⁶ W (A11.6).

**What it shows.** The third law holds for forces between bodies that touch or that act at a distance at once along the line between them; the magnetic force between moving charges does neither. Where does the momentum go? It has not vanished: each moving charge carries a field, the fields carry momentum, and the total of bodies and field is kept. Tier 11c finds it there; here the scene says only that the bodies' momentum is not promised, and the Laws table shows it. The pair's momentum changes by 10⁻⁷ N × 0.1 μs = 10⁻¹⁴ kg m/s in the run, against the 10¹² kg m/s each body carries: the failure is real and 10⁻²⁶ of the momentum, so the forces are the evidence and not the momentum's reading.

**Try.** Turn the magnetism off (set_magnetism_between_charges(False)): the forces are Coulomb's pair alone, equal and opposite, and the Laws table promises momentum again. Point q2's velocity along x: the two fields vanish, since each v is along the line, and again the pair is equal and opposite.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("1e-8", SECOND))
scene.set_magnetism_between_charges(True)  # A11.13: each moving charge's slow-speed field
approaching = scene.add_body("q1, approaching along x", _place("-1", "0", "0"),
                             _speed("1e6", "0", "0"), decimal("1e6", KILOGRAM))  # fmt: skip
crossing = scene.add_body("q2, moving along y", _place("0", "0", "0"),
                          _speed("0", "1e6", "0"), decimal("1e6", KILOGRAM))  # fmt: skip
scene.set_charge(approaching.id, decimal("1e-6", COULOMB))
scene.set_charge(crossing.id, decimal("1e-6", COULOMB))
scene.stop_at_time(decimal("1e-7", SECOND))  # 10 steps
```

**Sources.** R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 26 (the third law between moving charges; the section to be located). D. J. Griffiths, *Introduction to Electrodynamics*, 4th ed., ch. 8 (the field's momentum). MIT 8.02, Walter Lewin, Spring 2002: Lecture 14 (the Biot–Savart law).
