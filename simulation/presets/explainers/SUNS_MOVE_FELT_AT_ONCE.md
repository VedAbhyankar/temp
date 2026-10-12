### The question

The same Sun, pushed 2.5 × 10⁷ m sideways in 100 s, and the same Earth at rest one astronomical unit away, with Newton's pull acting at once (A5.1). When does the Earth learn of the move?

### The calculator's answer

At once. The pull's sideways part grows with the Sun's sideways place, y_s(t)/d times g = 5.93008 × 10⁻³ m/s²: during the push y_s = ½ 10⁴ t² for 50 s, then it closes at 2.5 × 10⁷ m. Over the first 100 s the sideways velocity gained is (g/d) ∫ y_s dt = 3.9640 × 10⁻¹⁴ s⁻² × 1.25 × 10⁹ m s = 4.955 × 10⁻⁵ m/s. From 100 s on the sideways pull is the constant 9.910 × 10⁻⁷ m/s², and by 1500 s the Earth moves sideways at 4.955 × 10⁻⁵ + 1400 × 9.910 × 10⁻⁷ = 1.437 × 10⁻³ m/s.

### In the scene

A Newtonian scene in a plane with gravitation on, stepped every 5 s by the World. The Sun's push is a named force, "hand", a what if. The scene stops at 1500 s. Its twin, [The Sun moved: the Earth hears it 499 s later](preset:SUNS_MOVE_REACHES_THE_EARTH), carries the pull's change at c.

### Look

At t = 100 s. The Earth already moves sideways at 4.46 × 10⁻⁵ m/s: the push began 100 s ago, and light from the Sun would need 399 s more to arrive. The exact 4.955 × 10⁻⁵ m/s is 10% higher: the World's velocity Verlet step averages the Sun's acceleration over each step that ends at a switch of the push, so at 50 s the Sun stands at 1.125 × 10⁷ m, not 1.25 × 10⁷ m (the run reads 1.125 × 10⁷ ± 1.3 × 10⁶ m there, and the relativistic scene's closed-form Sun 1.25 × 10⁷ m). The step's share stays a constant 5 × 10⁻⁶ m/s after the push, a third of a percent of the readings below; the comparison with the twin does not depend on it.

At t = 495 s. 4.36 × 10⁻⁴ m/s sideways, where the twin's Earth reads exactly 0.

At t = 1500 s. 1.432 × 10⁻³ m/s sideways, the exact 1.437 × 10⁻³ less the step's share, and 1.031 m off the x axis; the twin's Earth reads 9.400 × 10⁻⁴ m/s and 0.446 m.

### What it shows

Newton's pull carries the Sun's move to the Earth in the step it happens: a signal at infinite speed. Seen from a frame moving fast enough, such a signal arrives before it is sent, and so a relativistic scene refuses gravitation at once (A13.16). The difference the 499 s make here is 4.9 × 10⁻⁴ m/s on a sideways speed of 1.4 × 10⁻³ m/s: large beside the ranges, small beside the Earth's 29.8 km/s in orbit, which is why Newton's pull at once describes the solar system so well.

### Try

Remove the push and the sideways speed stays 0, as in the twin: with no move of the Sun there is no sideways pull to integrate.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("5", SECOND))
scene.set_gravitation(True)
sun = scene.add_body("Sun", Vector2(ZERO, ZERO), STILL, GM_SUN / G)
scene.add_body("Earth", Vector2(ASTRONOMICAL_UNIT, ZERO), STILL, EARTH_GM / G)
push = Vector2(0.0 * NEWTON, sun.mass * decimal("1e4", METRE_PER_SECOND_SQUARED))
scene.set_force(sun.id, "hand", push)
scene.schedule_force(sun.id, decimal("50", SECOND), "hand", -1.0 * push)
scene.schedule_force(sun.id, decimal("100", SECOND), "hand", None)
scene.stop_at_time(decimal("1500", SECOND))
```

### Sources

As its twin: IAU 2012 resolution B2; JPL DE440; S. Carlip, Phys. Lett. A 267, 81 (2000); B. P. Abbott et al., Astrophys. J. Lett. 848, L13 (2017); P.-S. Laplace, Traité de mécanique céleste IV (1805), Livre X, no. 22.
