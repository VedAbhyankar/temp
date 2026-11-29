### The question

In our universe every mass is surely positive (A2.2). This universe bends that rule: a body's one mass may be negative, and the same number resists a push and carries momentum m v and kinetic energy ½ m v². A body of −1 kg moving at 1 m/s along +x strikes a body of +2 kg at rest, head on, and the two bounce elastically. Where do they go?

### The calculator's answer

Write u for the velocities before and v for those after, along x. An elastic collision keeps momentum and kinetic energy (A4.6):

m₁ u₁ + m₂ u₂ = m₁ v₁ + m₂ v₂,
½ m₁ u₁² + ½ m₂ u₂² = ½ m₁ v₁² + ½ m₂ v₂².

Gather each body's terms on one side: m₁ (u₁ − v₁) = m₂ (v₂ − u₂) and m₁ (u₁ − v₁)(u₁ + v₁) = m₂ (v₂ − u₂)(v₂ + u₂). Where the bodies do collide, u₁ ≠ v₁, and the second line divided by the first gives u₁ + v₁ = u₂ + v₂: the speed of approach comes back whole as the speed of parting. Nothing in that step uses the sign of a mass. Putting v₂ = u₁ + v₁ − u₂ into the momentum line and solving for v₁ divides by m₁ + m₂:

v₁ = ((m₁ − m₂) u₁ + 2 m₂ u₂) / (m₁ + m₂),  v₂ = (2 m₁ u₁ + (m₂ − m₁) u₂) / (m₁ + m₂).

With m₁ = −1 kg, u₁ = 1 m/s, m₂ = 2 kg, u₂ = 0, the total mass is 1 kg and

v₁ = (−3 kg × 1 m/s) / 1 kg = −3 m/s,  v₂ = (2 × (−1 kg) × 1 m/s) / 1 kg = −2 m/s.

Both bodies move along −x after the hit, the striker faster than the body it struck. Check: the momentum is −1 kg m/s before and (−1)(−3) + 2(−2) = −1 kg m/s after; the kinetic energy is −0.5 J before and −4.5 J + 4 J = −0.5 J after.

The impulses are a pair (A2.18). The positive body takes m₂ (v₂ − u₂) = −4 N s, toward the striker; the negative body takes m₁ (v₁ − u₁) = (−1 kg)(−4 m/s) = +4 N s, toward the body it struck. The contact pulls the two together, and they part all the same: the negative mass moves against its impulse.

The centre of mass, Σ m x / Σ m, moves at the total momentum over the total mass, −1 kg m/s / 1 kg = −1 m/s, before the hit and after. Before the hit the only moving body moves along +x, and its centre of mass along −x.

Where m₁ + m₂ = 0 no outcome exists. The momentum line then reads v₁ − v₂ = u₁ − u₂ and the energy line's quotient reads v₁ − v₂ = −(u₁ − u₂): both hold only if the bodies were not closing. The engine refuses such a pair with its reason, "the masses sum to … which may be zero" (A2.2), and refuses a pair whose total mass is a range holding zero.

### In the scene

Two bodies with a mass and a radius of 0.1 m, colliding elastically by Tier 4's closed form (A4.5, A4.6), on a line, with steps of 0.001 s and no force between them. The negative mass starts at (−0.5, 0) m moving at 1 m/s, the positive mass at the origin at rest. The scene bends A2.2 to masses of either sign before the run and stops at 1 s. The closed form `collisions.elastic(…, signs)` reads the bend on its mass check and checks m₁ + m₂ to be surely nonzero on the line of the division.

### Look

At t = 0. The momentum is −1 kg m/s and the energy −0.5 J, all kinetic and negative. The Laws table promises all three laws: the bend withdraws none.

At t = 0.25 s. The negative mass is at (−0.25, 0) m, still at 1 m/s; the positive one still at rest.

At t = 0.3 s the gap between the surfaces, 0.5 m − 0.2 m = 0.3 m, closes and the collision is logged, the momentum and the energy checked at it.

At t = 0.31 s. The negative mass is at (−0.23, 0) m moving at −3 ± 2.4 × 10⁻¹⁴ m/s, and the positive mass at (−0.02, 0) m moving at −2 ± 1.2 × 10⁻¹⁴ m/s.

At t = 1 s. The negative mass is at (−2.3, 0) m and the positive mass at (−1.4, 0) m. The momentum is −1 ± 4.8 × 10⁻¹⁴ kg m/s and the energy −0.5 ± 1.2 × 10⁻¹³ J, both kept.

### What it shows

The laws of an elastic collision hold for a negative mass unchanged, and its outcome follows from them: a struck body recoils toward the striker, and the contact between them pulls. A collision is the one place in Tier 4 where the total mass sits in a denominator, so a pair whose masses cancel has no outcome at all: it carries momentum and has no mass to carry it with. In our universe every sum of masses is positive, and every collision has its one answer.

### Try

Set the collisions to stick (`scene.set_collisions("stick")`): the two move off together at (m₁ u₁ + m₂ u₂) / (m₁ + m₂) = −1 m/s, and their kinetic energy rises from −0.5 J to +0.5 J, where a sticking collision in our universe only loses energy. Set the positive mass to 1 kg: the step at the collision is refused, the masses summing to zero (A2.2). Set the negative mass to −3 kg: the total is −1 kg, and the formulas above give v₁ = ((−3 − 2) × 1) / (−1) = 5 m/s and v₂ = (2 × (−3) × 1) / (−1) = 6 m/s, both along +x: the struck body runs ahead faster than the striker.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_collisions("elastic")
scene.bend("A2.2", "either")
scene.add_body(
    "Negative mass",
    x=Vector2(decimal("-0.5", METRE), 0.0 * METRE),
    v=Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("-1", KILOGRAM),
    radius=decimal("0.1", METRE),
)
scene.add_body(
    "Positive mass",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
    radius=decimal("0.1", METRE),
)
scene.stop_at_time(decimal("1", SECOND))
```

### Sources

H. Bondi, "Negative Mass in General Relativity", Reviews of Modern Physics 29, 423 (1957), one mass of either sign; MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic and inelastic collisions); docs/notes/tier_notes/tier4.md, "When two bodies collide", for the derivation in our universe; docs/notes/UNIVERSES.md for the bend.
