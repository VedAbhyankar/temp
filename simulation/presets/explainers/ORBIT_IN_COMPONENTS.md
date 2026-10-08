### The question

A 1000 kg satellite circles the Earth 765 km up at 7473.4 m/s. Its place r, its velocity v and its acceleration a are three arrows that turn as it goes round. What does each component do against time, and how do the three arrows stand to one another?

### The calculator's answer

On a circle of radius r = 7 136 570 m about the origin at the Earth's centre, at the constant speed v = 7473.4 m/s, the angular speed is ω = v/r = 1.04720 × 10⁻³ rad/s and the period T = 2π/ω = 6000.0 s. The place is r = r (cos ωt x̂ + sin ωt ŷ), a vector of fixed length r whose components oscillate between −r and r. Differentiating once gives the velocity, v = r ω (−sin ωt x̂ + cos ωt ŷ): of fixed length v, always at right angles to r, so v · r = 0. Differentiating again gives the acceleration, a = −ω² r: a vector along −r, toward the centre, of fixed length ω² r = v²/r = 7.8261 m/s².

Each component obeys x'' = −ω² x. Newton's law of gravitation gives the same acceleration with no reference to the circle: a = −G M r̂ / r² = 7.8261 m/s² toward the Earth, since G M / r² = 3.9859 × 10¹⁴ / 5.0931 × 10¹³ = 7.826 m/s². The two agree because the speed was chosen as √(G M / r) = 7473.4 m/s.

### In the scene

A flat scene of two axes with gravitation on (A5.1). The Earth, 5.972 × 10²⁴ kg, sits at the origin. The Satellite starts at (7 136 570, 0) m moving at (0, 7473.4) m/s and is stepped every 10 s by velocity Verlet; the scene stops at 6000 s, one turn. The preset draws the place r from the origin, the velocity, the acceleration, each arrow's components along the axes, and x(t) above y(t) beside the path. The origin is the Earth's centre, so r is the arrow from the Earth to the satellite.

### Look

At t = 0. r = (7.13657 × 10⁶, 0) m, v = (0, 7473.4) m/s, a = (−7.8261 ± 0.0006, 0) m/s², the range carried from G's. The velocity arrow is at right angles to r and the acceleration arrow points back along it. On the graphs x(t) starts at its maximum and y(t) at zero, rising.

At t = 750 s, an eighth of a turn. r = (5.04631, 5.04641) × 10⁶ m, each ± 170 m, v = (−5284.4 ± 0.6, 5284.5 ± 0.3) m/s, a = (−5.5338, −5.5339) m/s², each ± 0.0004. The three arrows turned by 45° together. The ratio a_x / x = −1.0966 × 10⁻⁶ s⁻² is −ω², and a_y / y has the same value: each component is a copy of the other, a quarter turn apart.

At t = 1500 s, a quarter turn. r = (25 ± 570, 7.13677 × 10⁶ ± 690) m, v = (−7473.19 ± 0.72, 0.2 ± 1.4) m/s, a = (0, −7.8257 ± 0.0006) m/s². x(t) crosses zero going down as y(t) reaches its maximum. The component v_x is at its extreme as x is at zero: the velocity component leads the place by a quarter turn, and the acceleration component is the place reversed.

At t = 3000 s, half a turn. r = (−7.13698 × 10⁶ ± 1400, 900 ± 3900) m, v = (−0.9 ± 4.1, −7472.97 ± 1.5) m/s, a = (7.8252 ± 0.0006, 0) m/s². The speed reads 7472.97 ± 1.5 m/s against 7473.4 m/s at the start: the range, which carries the integrator's error, holds the starting speed, so no change of speed is shown. The length of a is 7.8252 m/s² against 7.8261 at the start, each ± 0.0011 m/s²: the two agree within their ranges.

At t = 6000 s the satellite is back at (7 136 570 ± 6, −1700 ± 7800) m with v = (1.8 ± 8.1, 7473.400 ± 0.006) m/s: one period, closed to within the range, 7.8 km along y in 44 840 km of path.

### What it shows

Two numbers, ω and r, fix every component. The arrow lengths hold still while their components trace sinusoids a quarter turn apart, and the relation a = −ω² r says the acceleration is the place reversed and scaled. The graphs of x(t) and y(t) are the same curve displaced in time, and the path in the plane is the circle that results from walking both at once. The acceleration of a body on a circle at constant speed points at the centre, with no component along the velocity, so the speed stays fixed while the direction turns.

The equation x'' = −ω² x is the one a mass on a spring obeys (Tier 9), which is why a circle seen edge on is a back-and-forth motion, as Galileo saw Jupiter's moons.

### Try

With Components on, read the three arrows' components against the graphs: the velocity's components are the place's, advanced by a quarter turn. Edit the satellite's speed to 5000 m/s: the acceleration stays 7.8261 m/s² at the start since r is unchanged, while the path leaves the circle, the arrows change length and the components stop being sinusoids of fixed amplitude.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("10", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Earth",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("5.972e24", KILOGRAM),
    radius=decimal("6371000", METRE),
)
scene.add_body(
    "Satellite",
    x=Vector2(decimal("7136570", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("7473.4", METRE_PER_SECOND)),
    mass=decimal("1000", KILOGRAM),
)
scene.stop_at_time(decimal("6000", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 5 (uniform circular motion, a = v²/r); Huygens, De vi centrifuga (1659), the acceleration of a body on a circle; Newton, Principia, Book I, Prop. 4.
