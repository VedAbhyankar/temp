### The question

In our universe every mass is surely positive (A2.2). This universe bends that rule. Two blocks hang on identical springs of 100 N/m and rest length 1 m, each held at its far end by a fixed anchor, and each block is pulled 1 mm past the spring's rest length and let go. One block has a mass of +1 kg, the other −1 kg. The spring pulls each back toward its rest length with the same force. What does each block do?

### The calculator's answer

Let x be a block's stretch past the rest length. Hooke's law gives the spring's force on it, F = −k x, toward the rest length (A9.1), and Newton's second law gives its acceleration (A2.3):

m ẍ = −k x,  so  ẍ = −(k / m) x.

For m = +1 kg, k / m = 100 s⁻², and the block swings: x = 1 mm × cos 10t, its period 2π / 10 = 0.628 s.

For m = −1 kg, k / m = −100 s⁻², and the equation reads ẍ = +100 x. The pull is toward the rest length; the acceleration, the pull over a negative mass, points away from it. The solution that starts at 1 mm and at rest is

x = 1 mm × cosh 10t,  ẋ = 10 mm/s × sinh 10t.

At 0.1 s, x = 1 mm × cosh 1 = 1.54308 mm and ẋ = 11.7520 mm/s; at 0.25 s, x = 1 mm × cosh 2.5 = 6.13229 mm; at 0.5 s, x = 1 mm × cosh 5 = 74.2099 mm and ẋ = 0.742032 m/s. Its twin is then at 1 mm × cos 5 = 0.283662 mm.

The energy E = ½ m ẋ² + ½ k x² is kept for both, 5 × 10⁻⁵ J each. For the negative block the spring's energy grows and the kinetic energy falls below zero to match: at 0.5 s, ½ k x² = ½ × 100 × 0.0742099² = 0.275356 J and ½ m ẋ² = ½ × (−1) × 0.742032² = −0.275306 J, which sum to 5.0 × 10⁻⁵ J.

The motion depends on k and m only through k / m. A positive mass on a spring of −100 N/m (the preset [Springs that push away](preset:NEGATIVE_STIFFNESS)) runs away along the same curve, its kinetic energy positive and its spring's energy negative. The two universes move alike and keep different accounts.

There is no period, since ω₀ = √(k / m) has no real value for k / m < 0. The scene's closed form for a block alone on a spring, the calculator, needs ω₀, so the negative block runs with no calculator; the positive block keeps its own.

### In the scene

Two bodies with a mass and no radius, each on a spring to a fixed anchor 1 m away along x, the positive block on the line y = 0.5 m and the negative one on y = −0.5 m, both starting at x = 1.001 m and at rest. Velocity verlet, steps of 0.0001 s, h ω = 0.001, so the integrator's error in the energy is below 10⁻⁷ J by 0.5 s. The scene bends A2.2 to masses of either sign before the run and stops at 0.5 s.

### Look

At t = 0. Each spring is stretched 0.001 m, its tension 0.1 N and its energy 5 × 10⁻⁵ J; the system's energy is 1 × 10⁻⁴ J.

At t = 0.1 s. The positive block is at 1.00054 m moving at −0.00841471 m/s, back toward the rest length; the negative block at 1.00154 m moving at +0.011752 m/s, away from it, its spring's tension 0.154308 N.

At t = 0.25 s. The positive block has swung through the rest length to a stretch of −0.000801144 m. The negative block is at a stretch of 0.00613229 m.

At t = 0.5 s. The negative block's spring is stretched 0.0742099 ± 5.4 × 10⁻⁸ m, its tension 7.42099 N and its energy 0.275356 J, and the block moves at 0.742032 ± 1.1 × 10⁻⁷ m/s. The positive block is at a stretch of 0.000283662 m. The system's energy is 9.99312 × 10⁻⁵ ± 4.8 × 10⁻⁷ J, kept. The momentum changes, as the Laws table says, since the anchors push from outside the bodies.

### What it shows

A spring holds a body near its rest length because the body's inertia is positive: a pull back produces an acceleration back. Give the body a negative mass and the same pull drives it outward, so every spring becomes unstable, and every bound state of our universe, an atom, a crystal, a planet in its orbit, would come apart the same way wherever a negative mass sat in it. Its energy stays finite at every moment, and the spring's energy and the body's kinetic energy grow without limit in opposite signs.

### Try

Set the negative block's mass to −4 kg: k / m = −25 s⁻², and it runs away as 1 mm × cosh 5t, 6.13 mm by 0.5 s, the run of the negative block above slowed by half. Give the negative block a stiffness of −100 N/m as well, bending A9.1: k / m = +100 s⁻² again, and it swings like its twin, every energy in it of the opposite sign.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_integrator("velocity verlet")
scene.bend("A2.2", "either")
for name, height, mass in (("Positive block", "0.5", "1"), ("Negative block", "-0.5", "-1")):
    block = scene.add_body(
        name,
        x=Vector2(decimal("1.001", METRE), decimal(height, METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal(mass, KILOGRAM),
    )
    scene.add_spring(
        f"{name}'s spring",
        block.id,
        decimal("100", STIFFNESS),
        anchor=Vector2(0.0 * METRE, decimal(height, METRE)),
        rest_length=decimal("1", METRE),
    )
scene.stop_at_time(decimal("0.5", SECOND))
```

### Sources

H. Bondi, "Negative Mass in General Relativity", Reviews of Modern Physics 29, 423 (1957), one mass of either sign; MIT 8.03 Fall 2004 (Lewin), Lecture 1 (simple harmonic motion); docs/notes/tier_notes/tier9.md for Hooke's law and the calculator; docs/notes/UNIVERSES.md for the bend.
