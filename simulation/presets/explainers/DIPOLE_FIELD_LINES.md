**The question.** Where do the lines of an electric field begin and end?

**The calculator's answer.** Gauss's law makes the flux of E through a closed surface the charge inside over ε₀: lines begin on positive charge and end on negative charge, and in empty space their number is kept, div E = 0. Between charges of +1 nC at (−0.1, 0) m and −1 nC at (0.1, 0) m the field on the axis points from + to −. At the midpoint it is 2 k q/d², d = 0.1 m: **1797.51 V/m** along +x. The potential there is zero, the two charges' k q/d cancelling. The two bodies pull each other with k q²/(0.2 m)² = **2.24689 × 10⁻⁷ N**.

**In the scene.** A flat scene stepped every 0.01 s. The two charged bodies of 1 kg start at rest. The field layers draw E as arrows, the lines traced from the + charge by fixed steps along E, and the equipotentials by marching squares across φ (A11.16): drawing, from nominal samples. The run stops at 1 s.

**Look.**

*t = 0.* Each body reads an electric force of 2.24689 × 10⁻⁷ N toward the other; the system's energy, −k q²/r, reads −4.49378 × 10⁻⁸ J.

*t = 1.* Each body has moved 1.1 × 10⁻⁷ m toward the other and moves at 2.24689 × 10⁻⁷ m/s: the scene has barely changed, and the lines drawn at the start still hold.

**What it shows.** Every line that leaves the + charge ends on the − charge or runs off the region drawn; none ends in empty space. The equipotentials cross the lines at right angles, since E = −∇φ points across the surfaces of constant φ. The plane between the charges is the equipotential φ = 0.

**Try.** Make both charges +1 nC: the lines of each run away from the other and none joins them; the midpoint's field reads zero, a saddle of φ.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
plus = scene.add_body("+1 nC", _place("-0.1", "0"), _speed("0", "0"), decimal("1", KILOGRAM))
minus = scene.add_body("-1 nC", _place("0.1", "0"), _speed("0", "0"), decimal("1", KILOGRAM))
scene.set_charge(plus.id, decimal("1e-9", COULOMB))
scene.set_charge(minus.id, decimal("-1e-9", COULOMB))
scene.stop_at_time(decimal("1", SECOND))
```

**Sources.** MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
