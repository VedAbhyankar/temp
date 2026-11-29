### The question

Hermann Bondi showed in 1957 that a positive and a negative mass of the same size, under their mutual gravitation, accelerate together without limit, their momentum and energy kept, both zero in total ([A negative mass chases a positive one](preset:NEGATIVE_MASS_RUNAWAY)). Robert Forward took the pair up in 1990 as a propulsion system for a spacecraft: a block of negative matter set beside the craft pushes it, and follows it, with no fuel spent. A drive and a craft are unlikely to be built of masses equal to the last kilogram. Here the drive is −2 × 10¹⁰ kg and the craft +1 × 10¹⁰ kg, 1 m apart and at rest. Does the drive still run?

### The calculator's answer

Put the drive m₋ = −2 × 10¹⁰ kg at the origin and the craft m₊ = +1 × 10¹⁰ kg at x = d = 1 m. Newton's law gives the force on the craft from the drive, and the force on the drive is its reaction (A2.18):

F₊ = −G m₊ m₋ / d² along +x = +1.33486 × 10¹⁰ N / d², F₋ = −F₊.

Each body's acceleration is its force over its own mass:

a₊ = F₊ / m₊ = −G m₋ / d² = +1.33486 m/s² / d², a₋ = F₋ / m₋ = +G m₊ / d² = +0.66743 m/s² / d².

Both move along +x, the craft pushed and the drive pulled after it, as in Bondi's pair. The craft now accelerates twice as fast as the drive, so the gap d = x₊ − x₋ grows:

d̈ = a₊ − a₋ = −G (m₊ + m₋) / d² = +G × 10¹⁰ kg / d² = 0.66743 m³/s² / d².

The gap moves as one body would under a mass of m₊ + m₋ = −10¹⁰ kg, which pushes. Multiplying by ḋ and integrating from rest at d = 1 m gives ḋ² = 2 × 0.66743 m³/s² × (1/(1 m) − 1/d). The gap's speed rises toward √1.33486 m/s = 1.15536 m/s, which it does not pass.

The momentum m₋ v₋ + m₊ v₊ is zero and stays zero, so the centre of mass, Σ m x / Σ m, stays where it started: (m₋ × 0 + m₊ × 1 m) / (−10¹⁰ kg) = −1 m, behind both bodies. Measured from it, x₋ = −1 m + d and x₊ = −1 m + 2 d, so the drive moves at ḋ and the craft at 2 ḋ. The craft's speed is limited to 2.31072 m/s, the drive's to 1.15536 m/s.

The time to reach a gap d follows from the integral of dd / ḋ:

t = [√(d (d − 1 m)) + (1 m) ln(√(d / 1 m) + √(d / 1 m − 1))] / 1.15536 m/s.

At d = 10.2358 m it gives t = (9.72297 m + 1.83073 m) / 1.15536 m/s = 10.0000 s, where ḋ = 1.15536 × √(1 − 1/10.2358) = 1.09747 m/s.

The energy, ½ m₋ v₋² + ½ m₊ v₊² − G m₊ m₋ / d, starts at +1.33486 × 10¹⁰ J, all potential. The kinetic part is ½ ḋ² (m₋ + 4 m₊) = 10¹⁰ kg × ḋ², positive, and it takes the potential energy over as the gap opens.

### In the scene

Two bodies with a mass and no radius, under mutual gravitation by velocity verlet at steps of 0.01 s. The drive starts at the origin and the craft at (1, 0) m, both at rest. The scene bends A2.2 to masses of either sign before the run and stops at 10 s. The ranges carry G's uncertainty, CODATA 2018's 2.2 parts in 10⁵, beside the integrator's declared error.

### Look

At t = 0. Momentum 0, energy 1.33486 × 10¹⁰ ± 9 × 10⁵ J. The Laws table promises all three laws.

At t = 1 s. The drive is at (0.303554 ± 2.1 × 10⁻⁵, 0) m moving at 0.557529 m/s, the craft at (1.60711 ± 4.2 × 10⁻⁵, 0) m moving at 1.11506 m/s, twice the drive's speed.

At t = 5 s. The drive is at 3.8759 m and 1.03009 m/s, the craft at 8.7518 m and 2.06018 m/s.

At t = 10 s. The drive is at (9.23573 ± 0.00038, 0) m moving at 1.09747 ± 4.1 × 10⁻⁵ m/s, the craft at (19.4715 ± 0.00076, 0) m moving at 2.19494 ± 8.2 × 10⁻⁵ m/s. The gap is 10.2358 m, the time the formula above gives for it, and the drive sits at −1 m + d, as the fixed centre of mass requires. The momentum is 0 ± 1.6 × 10⁶ kg m/s and the energy 1.33486 × 10¹⁰ ± 3.1 × 10⁶ J, kept.

### What it shows

Bondi's runaway needs the two masses to cancel exactly. With any surplus, the pair has a nonzero total mass and a centre of mass that its zero momentum holds still, and the energy it started with, a finite amount, limits its final speeds. A surplus of negative mass opens the gap and the craft coasts away from its drive at a final 2.31 m/s; a surplus of positive mass closes it, and the two fall into each other. Forward's drive in Newton's mechanics is a balance on a knife edge, m₊ + m₋ = 0, and the further the masses are from that balance, the slower the drive.

### Try

Set the drive to −1 × 10¹⁰ kg: Bondi's pair, both at 6.6743 m/s after 10 s, 1 m apart throughout. Set it to −1.1 × 10¹⁰ kg: the surplus is a tenth, the gap opens slowly, and the pair keeps accelerating for longer before it coasts. Set the craft to 2 × 10¹⁰ kg and the drive to −1 × 10¹⁰ kg: the gap closes, and in a scene with radii the two then collide, which [A negative mass strikes a positive one](preset:NEGATIVE_MASS_COLLISION) works out.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.bend("A2.2", "either")
scene.add_body(
    "Negative drive",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("-2e10", KILOGRAM),
)
scene.add_body(
    "Craft",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1e10", KILOGRAM),
)
scene.stop_at_time(decimal("10", SECOND))
```

### Sources

H. Bondi, "Negative Mass in General Relativity", Reviews of Modern Physics 29, 423 (1957), the runaway pair; R. L. Forward, "Negative matter propulsion", Journal of Propulsion and Power 6, 28 (1990), the pair as a drive; CODATA 2018 for G; MIT 8.01 Fall 1999 (Lewin), Lecture 6 (Newton's laws); docs/notes/UNIVERSES.md for the bend.
