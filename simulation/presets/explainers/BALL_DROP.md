### The question

A ball is let go from rest 20 m above the ground. When does it land, how fast is it going then, and how far may the answer be off if the Earth pulls with its real force, which changes with height, or a constant one?

### The calculator's answer

Take up as +y, the ground as y = 0, and the Earth's pull at its surface as g_R = G M / R² = 9.82022 m/s² (the planet record: G M = 3.986004418 × 10¹⁴ m³/s², R = 6371008.8 m, the value's range ±3.5 × 10⁻⁶ m/s²). The calculator takes that pull as a uniform field, a = −g_R, the first approximation the Tier 0 closed form needs. The closed form y(t) = y₀ + v₀t + ½at² gives 0 = 20 − 4.91011 t², so t = √(2h/g_R) = √(40 / 9.8202234) = 2.0182237 s. The exact radial fall from R + h, which is Kepler's radial orbit with GM and R from the record, takes 2.0182290 s; the scene's own closed form for the planet's pull (A5.28, its error bounded) gives 2.01823 s, the exact fall to the figures. The uniform field's model error, 2 g₀ Δh / R = 6.17 × 10⁻⁵ m/s², carried to the time as t Δg / (4 g) = 3.2 × 10⁻⁶ s, accounts for part of the 5.3 × 10⁻⁶ s between the uniform field and the exact fall; the rest is the second order in h / R, and the check holds. The velocity then is v = −g t = −19.8194 m/s, which is √(2 g h), downward.

The uniform field is not the Earth's pull. Expanded about the surface, the pull is g(R + h) = g_R (1 − 2h/R + …), so over the 20 m the first omitted term is 2 g_R Δh / R = 6.17 × 10⁻⁵ m/s². That is the uniform field's model error, carried by the scene beside the calculator. It moves the landing by about 6 µs, far below anything a 1 ms step can show.

### In the scene

The Ball is a body of 1 kg in a two-axis scene, the Earth's pull on, at x = 0 m, y = 20 m, at rest. Nothing is set to −9.8 m/s²: the body feels G M / r² toward the Earth's centre, where r is its distance from the centre, so the pull weakens as the ball rises and strengthens as it falls. The scene steps every 1 ms by forward Euler. A watch asks when the ball reaches y = 0 m, and the scene stops there. After every step the scene checks the ball against the calculator.

### Look

At t = 0 s, y = 20 m, v = 0 m/s, each a range of radius zero. A range is the interval, value ± radius, that holds every value the number's inputs allow, rounding included. The simulation and the calculator agree exactly: two ranges agree when they overlap.

At t = 1 s, the ball is at 15.0948 m ± 0.005 m; the calculator's uniform field says 15.0899 m. The difference is the lag of Euler: each step moves the ball at the speed the step began with, a little slow for a ball that is speeding up. The lag is ½ × 9.82 m/s² × 1 s × 0.001 s = 0.0049 m, and the particle declares it in the range. The velocity, −9.82017 m/s, differs from the uniform field's −9.82022 m/s by 5.6 × 10⁻⁵ m/s. At 1 s the ball has fallen to about 15 m, where the pull averages g₀ (1 − 2 × 17.5 / R), so v ≈ −9.820167 m/s; the difference is inside the uniform field's model error carried to the velocity, 6.17 × 10⁻⁵ m/s² × 1 s. That is the right comparison; the velocity's own range (± 2.6 × 10⁻⁷ m/s) is its numerical range, and the model error is a separate quantity.

At t = 2 s, the ball is at 0.369477 m ± 0.0099 m, against the calculator's 0.359677 m. The lag has doubled with the time, as ½·|a|·t·dt says it must.

At t = 2.019 s, the step ending here takes the ball's nominal height below zero, so the scene notices the landing, an event, and stops. The event's window runs from 2.0179 s to 2.0201 s, from the last step at which the whole range of the height was above the ground to the first at which all of it was below, found by running a copy ahead. The calculator's 2.01823 s lies inside, so the landing is validated: an event is validated when its window holds the calculator's moment for it. The velocity printed, −19.8269 m/s, is the velocity at the noticed step, 2.019 s; at the landing itself the uniform field gives −19.8194 m/s.

The mechanical energy reads 196.404 J at the start and 196.501 ± 0.098 J at the landing. The rise of 0.097 J is Euler's energy error over 2 s, and the declared range holds it. The scene also reports the Earth's turning, which the body does not feel (the planet's turning is off): at most 0.0368 m/s² on this ball, larger than the uniform field's model error of 6.17 × 10⁻⁵ m/s², and the larger of the two effects.

### What it shows

Galileo's uniformly accelerated motion is the first approximation to the fall, and the Earth's real pull gives it corrections the calculator does not carry: the pull's variation over 20 m, which is 6 parts in a million of g, and the turning of the Earth, whose centrifugal term on a body at the equator, ω²R = 0.0339 m/s², is about 550 times the model error. The landing time grows as √h, so a ball dropped from four times as high takes twice as long. Forward Euler notices the landing late, because it lags behind the falling ball and because it only looks at the end of each step. Every reported number carries a range that holds the simulated motion: the landing window holds the calculator's moment, and the uniform field's model error sits beside the calculator's answer.

### Try

In the Time panel, set the step to 0.01 s and run again. The landing is noticed later, the window widens, and it still holds 2.01823 s. Then edit the ball's starting height to 80 m: it lands at 4.04 s, twice the time for four times the height. Turn the Earth's turning on, and the turning's bound on this ball appears in the readings beside the model error.

### Build it yourself

```python
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from simulation.uniform_field import uniform_field_model_error

scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")  # the planet's real pull, no uniform field (item 72)
ball = scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("20", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.carry_model_error(
    "the uniform field over the drop",
    uniform_field_model_error(decimal("20", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 1 (units, measurement, dimensional analysis) and Lec. 2 (one-dimensional kinematics); MIT 18.01 Fall 2006 (Jerison), Lec. 1 (velocity as the derivative of position). The Earth's G M and radius: engine/tier5_gravitation/units.py, from the sources in docs/tier_notes/tier5.md.
