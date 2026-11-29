### The question

Every pool player knows the 90 degree rule. When a cue ball strikes an object ball of the same mass off centre, and the balls do not spin, the two leave at right angles to each other. The rule follows from two conservation laws, of momentum and of kinetic energy. In our universe the impulses at a contact point are a pair: the cue ball takes back exactly the impulse it gives (A4.3). This universe bends that rule at Tier 7's contact points. The cue ball takes back λ = 0.5 times the impulse it gives, and the closing speed along the normal still reverses whole (e = 1). A 0.17 kg cue ball at 2 m/s strikes a resting ball half a ball off centre. At what angle do the two balls part, and what happens to the pair's momentum and energy?

### The calculator's answer

The centres are offset sideways by b = 0.0285 m, one radius, and meet when they are d = 0.057 m apart. The normal n from the cue ball to the object ball then makes the angle θ with the cue ball's path, where sin θ = b / d = 0.5, so θ = 30°. The closing speed along n is u = 2 m/s × cos 30° = 1.73205 m/s.

Let the object ball take the impulse j along n and the cue ball −λ j. The closing speed reverses whole, so the two changes of velocity along n add up to 2u:

j / m + λ j / m = 2u, so j = 2u m / (1 + λ) = 2 × 1.73205 × 0.17 / 1.5 = 0.392598 kg m/s.

The object ball leaves along n at j / m = 2.30940 m/s, the velocity (2, −1.15470) m/s. The cue ball loses λ j / m = 1.15470 m/s along n and leaves at (1, 0.577350) m/s, 30° above its path. The two paths part at 60°.

With λ = 1, our universe, j = 0.294449 kg m/s. The object ball leaves at (1.5, −0.866025) m/s and the cue ball at (0.5, 0.866025) m/s, 60° above its path: 90° apart, the pool player's rule.

The momentum grows by (1 − λ) j = 0.196299 kg m/s along n, the part of the impulse the cue ball does not take back. The kinetic energy grows from ½ × 0.17 × 2² = 0.34 J to ½ × 0.17 × (2.30940² + 1.15470²) = 0.566667 J, a gain of 0.226667 J. Watched from a frame that rides at w = 2 m/s along the cue ball's first path, the same hit changes the energy by

ΔK′ = ΔK − w · ΔP = 0.226667 J − 2 m/s × 0.196299 kg m/s × cos 30° = −0.113333 J,

a loss. The frames disagree on the energy, as at Tier 4's head-on collision ([MOMENTUM_FROM_NOWHERE](preset:MOMENTUM_FROM_NOWHERE)).

### In the scene

Two billiard balls, 0.0285 m in radius and 0.17 kg, rigid discs on a table seen from above, with no field in the plane of the table. The cue ball starts at (−0.5, 0) m at 2 m/s along x; the object ball rests at (0, −0.0285) m. The scene uses Tier 7's contacts, and bends A4.3 to λ = 0.5 before the run. It stops at 0.5 s.

### Look

At t = 0. The Universe panel shows A4.3 in purple. The Laws table no longer promises momentum, angular momentum or energy, and names A4.3 beside each: a contact point's impulses are no pair. The momentum is (0.34, 0) kg m/s and the energy 0.34 J.

At t = 0.2254 s. The centres come within 0.057 m at 0.225318 s by hand, and the contact is logged at the end of that step, 0.000141 m deep. Its normal is (0.865306, −0.501244), 30.08° below the path: the depth tilts it 0.08° from the hand's 30°. The point's impulse is 0.392272 kg m/s, proven. The object ball leaves at (1.99668 ± 0.033, −1.15661 ± 0.026) m/s and the cue ball at (1.00166 ± 0.016, 0.578306 ± 0.013) m/s; the hand's values lie within each range. The contact's log says the island's momentum changed from (0.34, 0) to (0.509718 ± 0.0083, −0.098312 ± 0.0066) kg m/s. The check on the bent rule passes: that change agrees with (1 − λ) j n = (0.169718, −0.098312) kg m/s (A4.3). The Laws table reads changes, as the environment allows, from t = 0.2254 s, for all three laws.

At t = 0.5 s. The cue ball is at (0.225856 ± 0.0046, 0.158803 ± 0.0036) m and the object ball at (0.548288 ± 0.0092, −0.346106 ± 0.0072) m. The energy is 0.56629 ± 0.02 J, up 0.22629 J from 0.34 J, and the angular momentum about the origin 0.00483695 ± 0.011 kg m²/s, from 0.

### What it shows

The 90° rule is a fingerprint of the third law. Our universe's balls part at right angles because the momentum is kept, the vector triangle m v = m v₁ + m v₂ closes, and the kinetic energy kept makes v² = v₁² + v₂², Pythagoras's theorem on that triangle. Bend the pair at the contact and the triangle no longer closes: the balls part at 60°, the pair gains 0.196 kg m/s, and whether energy was made or lost depends on the frame it is watched from.

That is why our universe keeps the pair at every contact. A contact is the same push between two surfaces whether a table or a passing boat watches it (Galilean relativity), and energy kept in one frame is kept in every frame only where ΔP = 0. Christiaan Huygens built his laws of collision on that argument in the 1650s, and Emmy Noether's theorem of 1918 gives its general form: laws that are the same at every place keep momentum.

### Try

Bend A4.3 to λ = 0 before running: the cue ball goes on at (2, 0) m/s untouched, and the object ball leaves at (2.995 ± 0.049, −1.735 ± 0.039) m/s, the hand's (3, −1.73205) m/s; the balls part at 30°. Bend it back to λ = 1: the cue ball leaves at (0.502 ± 0.024, 0.867 ± 0.019) m/s and the object ball at (1.498 ± 0.024, −0.867 ± 0.019) m/s, 90° apart, every law kept and checked. A static floor takes no impulse, so a ball bouncing on it keeps λ = 1 in any universe.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("contact")
scene.bend("A4.3", decimal("0.5", DIMENSIONLESS))
scene.add_rigid_body(
    "Cue ball",
    x=Vector2(decimal("-0.5", METRE), 0.0 * METRE),
    v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
    shape=shapes.Disc(decimal("0.0285", METRE)),
)
scene.add_rigid_body(
    "Object ball",
    x=Vector2(0.0 * METRE, decimal("-0.0285", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
    shape=shapes.Disc(decimal("0.0285", METRE)),
)
scene.stop_at_time(decimal("0.5", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic and inelastic collisions); Erin Catto, box2d-lite (2006), the sequential impulses Tier 7 solves by; Christiaan Huygens, De Motu Corporum ex Percussione (written 1656, published 1703); Emmy Noether, "Invariante Variationsprobleme" (1918). The ball's mass and size are the World Pool-Billiard Association's specification, a diameter of 2.25 ± 0.005 in (57.15 ± 0.13 mm) and a mass of 5.5 to 6 oz (156 to 170 g); the scene takes 0.17 kg and 0.0285 m as exact, as [MOMENTUM_FROM_NOWHERE](preset:MOMENTUM_FROM_NOWHERE) does. docs/notes/UNIVERSES.md for the bend.
