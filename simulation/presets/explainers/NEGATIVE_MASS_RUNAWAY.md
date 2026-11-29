### The question

In our universe every mass is surely positive (A2.2). This universe bends that one rule. A body's mass may be negative, and it is one mass: the same number resists a push (F = m a), feels gravitation's pull and makes it (F = G m₁ m₂ / r²). Hermann Bondi worked out this case in general relativity in 1957. Two bodies, one of −10¹⁰ kg and one of +10¹⁰ kg, start at rest 1 m apart in empty space. What do they do, and what happens to their momentum and energy?

### The calculator's answer

Put the negative mass m₋ = −10¹⁰ kg at the origin and the positive mass m₊ = +10¹⁰ kg at x = 1 m. Newton's law gives the force on each body from the other, toward the other, times the product of the masses:

F on m₊ = −G m₊ m₋ / r² along +x = +6.6743 × 10⁻¹¹ × 10²⁰ / 1² = +6.6743 × 10⁹ N along +x,
F on m₋ = −(F on m₊) = −6.6743 × 10⁹ N along +x.

The forces are a pair, equal and opposite (A2.18), and they push the two apart. Each body's acceleration is its force over its own mass:

a₊ = F₊ / m₊ = +0.66743 m/s², a₋ = F₋ / m₋ = (−6.6743 × 10⁹ N) / (−10¹⁰ kg) = +0.66743 m/s².

Both accelerate along +x at G |m| / r² = 0.66743 m/s². The positive mass is pushed away from the negative one, and the negative mass, its inertia negative, moves against the push on it, toward the positive one. Their gap stays 1 m, so the force never changes, and both move as x = ½ a t²: 0.333715 m and 0.66743 m/s at 1 s, 33.3715 m and 6.6743 m/s at 10 s.

Nothing conserved is broken. The momentum is m₋ v + m₊ v = (−10¹⁰ + 10¹⁰) kg × v = 0 at every moment. The kinetic energy is ½ m₋ v² + ½ m₊ v² = 0 at every moment, though each body's own is ±2.227 × 10¹¹ J at 10 s. The potential energy, −G m₋ m₊ / r = +6.6743 × 10⁹ J, stays fixed with r.

The pair can only speed up. In Newton's mechanics it passes the speed of light, 2.998 × 10⁸ m/s, after 4.49 × 10⁸ s, about 14 years. Bondi showed that in general relativity the same pair keeps a steady acceleration in its own frame and approaches the speed of light without reaching it: the hyperbolic motion of a uniformly accelerated body.

### In the scene

Two bodies with a mass, points with no radius, under mutual gravitation by velocity verlet at steps of 0.01 s. The negative mass starts at the origin and the positive one at (1, 0) m, both at rest. The scene bends A2.2 to masses of either sign before the run, and stops at 10 s. Velocity verlet is exact for a steady acceleration. The ranges carry G's own uncertainty, CODATA 2018's G = 6.67430(15) × 10⁻¹¹ m³ kg⁻¹ s⁻², 2.2 parts in 10⁵, with the integrator's declared error beside it.

### Look

At t = 0. The Universe panel shows A2.2 in purple: a mass may be negative. The Laws table still promises energy, momentum and angular momentum, since every pull is a pair along the line between the two: the bend withdraws no law. The momentum is 0 and the energy 6.6743 × 10⁹ ± 4.5 × 10⁵ J, all potential.

At t = 1 s. The negative mass is at (0.333715 ± 2.3 × 10⁻⁵, 0) m and the positive mass at (1.33372 ± 2.3 × 10⁻⁵, 0) m, both moving at 0.66743 ± 4.5 × 10⁻⁵ m/s along +x, the hand's values within each range.

At t = 5 s. The two are at 8.34287 m and 9.34288 m, each ± 0.00056 m, both at 3.33715 ± 0.00023 m/s.

At t = 10 s. The negative mass is at (33.3715 ± 0.0023, 0) m and the positive mass at (34.3715 ± 0.0023, 0) m, both at 6.6743 ± 0.00045 m/s, still 1 m apart. The momentum is (0 ± 9 × 10⁶, 0) kg m/s and the energy 6.6743 × 10⁹ ± 1.2 × 10⁸ J, kept. The Laws table reads kept for all three laws. The ranges grow with G's: each body carries 6.67 × 10¹⁰ kg m/s of momentum, and the two cancel to within 9 × 10⁶ kg m/s, 1.3 parts in 10⁴.

The Evidence table sets the run beside ALPHA-g's antihydrogen at CERN (2023), which fell at (0.75 ± 0.21) g. Read from the run at 10 s, the negative mass falls toward the positive one at 1.000 ± 0.023 times the pull G m₊ / r² there, the range grown with the places' ranges (± 0.00036 at 1 s): 1.21σ from ALPHA-g, agrees. Antigravity, a negative gravitational mass with a positive inertia, would fall at −1 g: 8.49σ from ALPHA-g, disagrees.

### What it shows

A pair of a positive and a negative mass pushes itself along forever, with no fuel, no exhaust, and every conservation law kept. Momentum is kept because the negative mass's momentum points backward: m₋ v is opposite to v. Energy is kept because its kinetic energy is negative. The pair's total mass is zero, so its zero momentum puts no limit on its speed. The book's Chapter 6 proves that a pair of positive masses cannot move its centre of mass by any push between them; here the centre of mass, Σ m x / Σ m, divides by zero.

The evidence table separates two kinds of negative mass. Antimatter could have been antigravitating, falling up. ALPHA-g's antihydrogen falls down, and excludes that kind at 8.5σ. Bondi's negative mass, one mass of either sign, falls down like everything else in a positive mass's pull, so a fall cannot tell it apart: on the Earth it falls at g, its weight m g pointing up and its inertia negative.

Why, then, are our universe's masses positive? A universe with Bondi's negative mass has no floor to its energy. A pair of +m and −m costs zero energy and zero momentum to make, so nothing would stop empty space from filling with pairs, each running away faster and faster. Matter would have no lowest state to settle into, and no state of ours would be stable. General relativity rules it out only through a condition on matter: the positive energy theorem (Richard Schoen and Shing-Tung Yau, 1979; Edward Witten, 1981) proves that an isolated system whose matter nowhere has a negative energy density, the dominant energy condition, has a total mass of zero or more, and zero only for empty, flat space. Bondi's negative mass breaks that condition, so the theorem does not refute it; it shows that a universe of matter like ours keeps every total mass positive. Every inertial mass measured, from the electron to the Sun, is positive.

### Try

Set both masses to −10¹⁰ kg in the Inspector: the two fly apart, each at 0.491 m/s along its own direction after 1 s, since each is pulled toward the other and moves against the pull. Set the positive mass to 2 × 10¹⁰ kg: after 1 s the negative mass moves at 1.83 m/s and the positive one at 0.913 m/s, both along +x, the gap closing from 1 m to 0.615 m, the momentum still 0. Add the Earth (`scene.set_planet("earth")`): a −1 kg body dropped from 10 m falls at g, 4.910 m/s after 0.5 s, the work-energy theorem checked. Give both a radius of 0.1 m and the elastic collisions of Tier 4: they never touch, since the gap stays 1 m; [A negative mass strikes a positive one](preset:NEGATIVE_MASS_COLLISION) has one that does. A negative mass with a shape is refused: a rigid body's contacts divide by an effective mass a negative one may bring to zero (A2.2). [Forward's negative-matter drive](preset:FORWARD_DRIVE) runs the pair with its masses unequal.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.bend("A2.2", "either")
scene.add_body(
    "Negative mass",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("-1e10", KILOGRAM),
)
scene.add_body(
    "Positive mass",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1e10", KILOGRAM),
)
scene.stop_at_time(decimal("10", SECOND))
```

### Sources

H. Bondi, "Negative Mass in General Relativity", Reviews of Modern Physics 29, 423 (1957), the runaway pair; E. K. Anderson et al. (ALPHA Collaboration), "Observation of the effect of gravity on the motion of antimatter", Nature 621, 716 (2023), a_g = (0.75 ± 0.13 ± 0.16) g, the two combined in quadrature here; R. Schoen and S.-T. Yau, "On the proof of the positive mass conjecture in general relativity", Communications in Mathematical Physics 65, 45 (1979); E. Witten, "A new proof of the positive energy theorem", Communications in Mathematical Physics 80, 381 (1981); CODATA 2018 for G; MIT 8.01 Fall 1999 (Lewin), Lecture 6 (Newton's laws); docs/notes/UNIVERSES.md for the bend.
