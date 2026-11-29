### The question

In our universe a collision's two impulses are a pair: the cue ball takes back exactly the impulse it gives (A4.3). This universe bends that rule. At every collision the first body takes back λ = 0.5 times the impulse it gives the second, and the closing speed still reverses whole, as in an elastic collision. A 0.17 kg cue ball at 2 m/s strikes an identical ball at rest head on. What do the two balls do, and what happens to the pair's momentum and energy?

### The calculator's answer

Let the object ball take the impulse J along the line of centres, and the cue ball −λJ. The closing speed u = 2 m/s reverses whole, so the two changes of velocity add up to 2u:

J / m₂ + λ J / m₁ = 2u, so J = 2u m₁ m₂ / (m₁ + λ m₂) = (2 × 2 × 0.17 × 0.17) / (0.17 × 1.5) = 0.453333 kg m/s.

The object ball leaves at J / m = 2.66667 m/s. The cue ball loses λJ / m = 1.33333 m/s and rolls on at 0.666667 m/s. With λ = 1 the same formula gives J = 0.34 kg m/s, the stop shot of our universe.

The momentum before is 0.17 × 2 = 0.34 kg m/s, and after 0.17 × (0.666667 + 2.66667) = 0.566667 kg m/s. The pair gained (1 − λ) J = 0.226667 kg m/s from nowhere. The kinetic energy before is ½ × 0.17 × 2² = 0.34 J, and after ½ × 0.17 × (0.666667² + 2.66667²) = 0.642222 J: a gain of 0.302222 J.

The same collision, watched from a frame that rides with the cue ball at w = 2 m/s, starts with the cue ball at rest and the object ball coming at −2 m/s. Every velocity is the table's less w, so the cue ball leaves at −1.33333 m/s and the object ball at 0.666667 m/s. Its kinetic energy goes from 0.34 J to ½ × 0.17 × (1.33333² + 0.666667²) = 0.188889 J: a loss of 0.151111 J. The two frames disagree on the energy, by exactly w times the momentum gained:

ΔK′ = ΔK − w · ΔP = 0.302222 J − 2 m/s × 0.226667 kg m/s = −0.151111 J.

### In the scene

Two pairs of billiard balls, 0.0285 m in radius, on a table with no field. The pair on the line y = 0 is the collision as the table sees it. The pair on y = 0.5 m is the same collision as the riding frame sees it: each velocity is the first pair's less 2 m/s, and the gaps are the same, so both pairs meet at the same moment. The scene bends A4.3 to λ = 0.5 before the run, and stops at 0.5 s.

### Look

At t = 0. The Universe panel shows A4.3 in purple: the first body of a colliding pair takes 0.5 times the impulse it gives. The Laws table no longer promises momentum, angular momentum or energy, and names A4.3 beside each. The system's momentum is 0 kg m/s, the two pairs' 0.34 and −0.34 kg m/s, and its energy 0.68 J.

At t = 0.2216 s. Both pairs collide at the end of the step in which their centres come within 0.057 m, 0.2215 s by hand. The table's cue ball leaves at 0.666667 m/s and its object ball at 2.66667 m/s, each within 2.2 × 10⁻¹⁵ m/s. The riding cue ball leaves at −1.33333 m/s and its object ball at 0.666667 m/s. Each collision's check passes on the bent rule: the cue ball's impulse is −0.5 times the object ball's within its ranges, and the closing speed reversed whole. The Laws table now reads changes, as the environment allows, from t = 0.2216 s, for all three laws.

At t = 0.5 s. The system's momentum is 0.453333 kg m/s, twice 0.226667: each pair gained the same momentum. Its energy is 0.831111 J, up 0.151111 J: the table's pair gained 0.302222 J and the riding pair lost 0.151111 J. Its angular momentum about the origin fell from 0.17 to 0.0566667 kg m²/s.

### What it shows

When the impulses are no pair, momentum is made at each collision, and the energy budget of a collision depends on who watches it. One observer sees 0.302 J created, another 0.151 J destroyed, and an observer riding at ΔK / ΔP = 1.33333 m/s sees the energy kept. There is no frame-free answer to whether energy is conserved.

That is why our universe keeps momentum. A collision seen from the table and from a boat gliding past at a steady speed obeys the same laws: that is Galilean relativity. If a collision keeps energy in one frame, ΔK′ = ΔK − w · ΔP says it keeps energy in every frame only if ΔP = 0. Energy conservation and relativity together force momentum conservation. Christiaan Huygens ran this argument in the 1650s: he derived the laws of elastic collision by watching each collision from a boat moving along a canal, a man in the boat holding the two balls. Emmy Noether's theorem of 1918 gives the deeper form: laws that are the same at every place keep momentum, and laws that are the same at every moment keep energy.

### Try

Bend A4.3 to λ = 0 before running: the cue ball rolls on at 2 m/s untouched, and the object ball leaves at 4 m/s, gaining the whole impulse 0.68 kg m/s. Bend it to λ = 1: the stop shot of our universe, every law kept.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("elastic")
scene.bend("A4.3", decimal("0.5", DIMENSIONLESS))
scene.add_body(
    "Cue ball, table",
    x=Vector2(decimal("-0.5", METRE), 0.0 * METRE),
    v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
    radius=decimal("0.0285", METRE),
)
scene.add_body(
    "Object ball, table",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
    radius=decimal("0.0285", METRE),
)
scene.add_body(
    "Cue ball, riding",
    x=Vector2(decimal("-0.5", METRE), decimal("0.5", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
    radius=decimal("0.0285", METRE),
)
scene.add_body(
    "Object ball, riding",
    x=Vector2(0.0 * METRE, decimal("0.5", METRE)),
    v=Vector2(decimal("-2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
    radius=decimal("0.0285", METRE),
)
scene.stop_at_time(decimal("0.5", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions); Christiaan Huygens, De Motu Corporum ex Percussione (written 1656, published 1703), the boat on the canal; Emmy Noether, "Invariante Variationsprobleme" (1918); docs/notes/UNIVERSES.md for the bend.
