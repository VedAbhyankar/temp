**The question.** Ampère found in 1820 that two parallel wires carrying currents in one sense pull together and in opposite senses push apart. A current is charge in motion, and a force on a wire is the sum of the forces on its moving charges. Does a single proton moving beside a wire feel the pull and the push?

**The calculator's answer.** A long wire carrying I = 1000 A makes at 0.1 m the field B = μ₀ I/(2π d) = 2.00000 × 10⁻³ T, round the wire (A11.9). A proton moving along z at v = 1000 m/s feels q v × B (A11.6): of size q v B = 3.20435 × 10⁻¹⁹ N. The sense follows the right-hand rule. With the current (+z), at x = +0.1 m, v × B points toward −x, toward the wire: attraction. Against it, at x = −0.1 m, v and B both reverse sense at that side of the wire, and the force is again along −x, away from the wire: repulsion. A stream of n protons a metre moving at v is a current I₂ = n q v, and the force on a metre of it is n q v B = I₂ B: for two long wires F/L = μ₀ I₁ I₂/(2π d), 2.00000000109 × 10⁻⁷ N/m for 1 A each at 1 m with CODATA 2018's μ₀ (the ampere before 2019 was defined to make it exactly 2 × 10⁻⁷, so that this was a measurement turned into a definition). For two parallel segments of 1 m, 1 m apart, 1 A each, side by side, the pull is μ₀ I₁ I₂ (√(L² + d²) − d)/(2π d) = 82.8427 nN (closed_form.parallel_wires_force), less than the long wires' 200 nN per metre by the ends coming into view.

**In the scene.** A scene in space. A **Wire, 1000 A** along z from −100 m to 100 m, 1 mm thick. **Proton along the current** at (0.1, 0, 0) moving at +1000 m/s along z, and **Proton against the current** at (−0.1, 0, 0) moving at −1000 m/s along z. Their Coulomb push is off (they are 0.2 m apart, and the scene is about the magnetic force). The step is 1 ns and the run stops after 50 steps, 50 ns, in which each proton moves 0.24 μm: the force changes by 5 × 10⁻⁵ of itself.

**Look.**

*t = 0.* Each proton's magnetic force reads (−3.20435 × 10⁻¹⁹ ± 1.5 × 10⁻²⁸, 0, 0) N, the same for both: the first, at +0.1 m, is pushed toward the wire, the second, at −0.1 m, away from it. The magnetic power reads 0 W for each (A11.6).

*t = 5e-8.* Each has v_x = −9.5787 m/s (a = 1.9158 × 10⁸ m/s², over 50 ns), both toward −x, and has moved −0.24 μm: the first nearer the wire, the second farther. The force reads −3.20421 × 10⁻¹⁹ N and −3.2042 × 10⁻¹⁹ N: a part along z has appeared (∓3.07 × 10⁻²¹ N), because v has turned toward −x and the force stays at right angles to it. The speeds read 1000 m/s, within 2 × 10⁻⁷ of it.

**What it shows.** The force between two wires is the Lorentz force on the moving charges of one in the field of the other. Ampère, who had no electron to point to, found it from null experiments (equilibrium of one circuit in the field of another) and wrote the force between two elements; the pull of parallel currents follows, and the register records it without a figure (D11a.9). The force is not along the line between the two wires' elements as Coulomb's was, and for the two protons of THIRD_LAW_FAILS it is not equal and opposite either.

**Try.** Reverse both velocities (set_velocity): each force reverses, and the first proton, now against the current, is pushed away. Double v: the force doubles and so does the acceleration. Switch the Coulomb push on (set_electrostatics): the two protons repel each other with 5.77 × 10⁻²⁷ N, 1.8 × 10⁻⁸ of the magnetic force at these speeds, and the scene shows it as a small extra.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("1e-9", SECOND))
scene.set_electrostatics(False)  # the two protons are 0.2 m apart: their push is left out
scene.add_wire("Wire, 1000 A", _place("0", "0", "-100"), _place("0", "0", "100"),
               decimal("1000", AMPERE), decimal("0.001", M))  # fmt: skip
along = scene.add_body("Proton along the current", _place("0.1", "0", "0"),
                       _speed("0", "0", "1000"), PROTON_MASS)  # fmt: skip
against = scene.add_body("Proton against the current", _place("-0.1", "0", "0"),
                         _speed("0", "0", "-1000"), PROTON_MASS)  # fmt: skip
scene.set_charge(along.id, ELEMENTARY_CHARGE)
scene.set_charge(against.id, ELEMENTARY_CHARGE)
scene.stop_at_time(decimal("5e-8", SECOND))  # 50 steps
```

**Sources.** A.-M. Ampère, *Mémoire sur la théorie mathématique des phénomènes électrodynamiques, uniquement déduite de l'expérience* (1826); the finding is in the register as D11a.9, unverified against the memoir. MIT 8.02, Walter Lewin, Spring 2002: Lecture 15 (Ampère's law). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 13. E. M. Purcell and D. J. Morin, *Electricity and Magnetism*, 3rd ed., ch. 6.
