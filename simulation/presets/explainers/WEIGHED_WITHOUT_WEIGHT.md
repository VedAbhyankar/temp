**The question.** An astronaut far from every planet is handed a lump of metal and asked its mass. A balance needs weight, and out here nothing weighs anything. She has a standard kilogram and a spring. Can she find the lump's mass, and will the answer depend on the spring she happens to use?

**The calculator's answer.** Clamp the standard kilogram and the lump on either side of the compressed spring and let go. Whatever the spring does, it pushes the two with forces equal and opposite at every instant (Newton's third law), so their accelerations stand in the inverse ratio of their masses, and so do the velocities they leave with:

m_lump / m_standard = −v_standard / v_lump.

That ratio is Mach's definition of mass. With a spring that pushes with 10 N for 0.5 s, the standard kilogram leaves at **5 m/s** and the lump, of 3.7 kg, at **−1.35135 m/s**: the ratio is **3.7**. A stiffer spring, 40 N for 0.25 s, sends them off at **10 m/s** and **−2.70270 m/s**, twice as fast, and the ratio is **3.7** again: the mass belongs to the lump, and the spring drops out. A second lump of 7.4 kg pushed against the first moves off at half its speed, a ratio of 2, and against the standard kilogram at 1/7.4 of its speed, a ratio of 7.4 = 3.7 × 2: mass ratios multiply along a chain, so one standard calibrates every body.

**In the scene.** A flat scene with no field, stepped every 0.01 s. Four pairs of bodies start at rest 1 m apart, one pair to a row. **Spring A** (row y = 3 m) pushes a standard kilogram and the 3.7 kg body with (10, 0) N for 0.5 s; **spring B** (y = 1 m) pushes the same two with 40 N for 0.25 s; **spring C** (y = −1 m) pushes the 3.7 kg body and a 7.4 kg body with 7.4 N for 1 s; **spring D** (y = −3 m) pushes a standard kilogram and the 7.4 kg body with 7.4 N for 1 s. Each push is set and ended as a pair, the force on one body and its opposite on the other (`set_force_pair`, A2.15). The scene stops at 2 s.

**Look.**

*t = 0.25.* Spring B has done its work: the standard kilogram moves at 10 m/s and the unknown body at −2.702702703 m/s. Spring A is halfway: 2.5 and −0.6756756757 m/s, already in the ratio 3.7.

*t = 0.5.* Spring A ends: 5 and −1.351351351 m/s. Each velocity carries a range of a few times 10⁻¹⁵ m/s, rounding alone, so their ratio, worked from them, is 3.7 to within 1.1 × 10⁻¹⁴.

*t = 1.* Springs C and D end. The 3.7 kg body moves at 2 m/s and the 7.4 kg body at −1 m/s, a ratio of 2; the standard kilogram of row D moves at 7.4 m/s against the 7.4 kg body's −1 m/s, a ratio of 7.4.

*t = 2.* Every body coasts. The standard kilogram of row A is at 9.225 ± 0.025 m (the calculator: 9.25 m, the range forward Euler's declared lag during the push) and the unknown body at −2.858108108 ± 0.0068 m (the calculator: −2.864864865 m).

**What it shows.** Mass is defined by motion alone. Two bodies that push only on each other change their velocities in a fixed ratio, whatever the push, and that ratio is the inverse ratio of their masses; with one body chosen as the kilogram, every other body's mass follows. Force is then defined with it: the push on a body is its mass times its acceleration, here 10 N on the standard kilogram's 10 m/s². The second law, F = m a, is the pair of definitions together, and its content is what nature adds to them: that the ratio does not depend on the spring (rows A and B), that ratios multiply (rows C and D), and that forces so defined obey simple laws, adding as vectors and depending on the bodies' places and speeds. No weight entered anywhere: this is inertial mass, the body's resistance to a change of velocity.

**Try.** Give spring A a force of (25, 0) N for its 0.5 s: the two leave at 12.5 and −3.378378378 m/s, a ratio of 3.7 still. Set the unknown body's mass to 3.71 kg (Inspector, at the start): spring A sends it off at −1.347708895 m/s, and the ratio reads 3.71, the third figure of the mass now visible in the speeds.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
pairs = (
    ("Standard kilogram, spring A", "1", "Unknown body, spring A", "3.7", "3", "10", "0.5"),
    ("Standard kilogram, spring B", "1", "Unknown body, spring B", "3.7", "1", "40", "0.25"),
    ("Unknown body, spring C", "3.7", "Second unknown, spring C", "7.4", "-1", "7.4", "1"),
    ("Standard kilogram, spring D", "1", "Second unknown, spring D", "7.4", "-3", "7.4", "1"),
)
for first, first_mass, second, second_mass, height, push, lasting in pairs:
    right = scene.add_body(
        first,
        x=Vector2(decimal("0.5", METRE), decimal(height, METRE)),
        v=at_rest,
        mass=decimal(first_mass, KILOGRAM),
    )
    left = scene.add_body(
        second,
        x=Vector2(decimal("-0.5", METRE), decimal(height, METRE)),
        v=at_rest,
        mass=decimal(second_mass, KILOGRAM),
    )
    spring = Vector2(decimal(push, NEWTON), 0.0 * NEWTON)
    scene.set_force_pair(right.id, left.id, "spring", spring)
    scene.schedule_force_pair(right.id, left.id, decimal(lasting, SECOND), "spring", None)
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** E. Mach, *Die Mechanik in ihrer Entwickelung historisch-kritisch dargestellt* (1883), translated as *The Science of Mechanics*, Chapter II: the mass ratio of two bodies as the negative inverse ratio of the accelerations they give each other, a definition Mach first published in the late 1860s; *Principia* (1687), Definition III (the *vis insita*, a body's power of resisting) and Law III; MIT 8.01 Fall 1999 (Lewin), Lecture 6 (the same pull of a stretched spring on a ten times larger mass gives a ten times lower acceleration).
