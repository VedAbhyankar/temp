### The question

The same satellite, stepped every 60 s by forward Euler, Tier 0's integrator, kept as the known-bad baseline. What happens to its orbit?

### The calculator's answer

The true orbit is the circle of the Verlet preset, with an energy of −27.926 GJ. Forward Euler moves the satellite each step along its velocity at the step's start, a straight line tangent to the circle, which always ends outside it; the next velocity is then too large for the circle there. Each step adds energy, and the orbit spirals outward. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from runs at half and a quarter of the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

### In the scene

As *A satellite under velocity Verlet*, under *Forward Euler*: stepped every 60 s, stopping at 18 000 s.

### Look

At t = 6000 s, one period of the true orbit. The satellite is 12 251 km from the Earth, its orbit an ellipse grown far beyond the circle. The system's energy, read from the run's own values, has climbed from −27.93 GJ to −18.20 GJ.

At t = 8820 s, step 147, the Assumptions panel flags A5.6: the ranges are no longer trustworthy from here. A run at an eighth of the step takes the World's table of runs to a third column, and on the satellite's velocity the remainder it estimates has passed half the margin the range carries to cover it (0.501 of it; 1.26 by the stop). The step's turn h κ, read beside it, has reached 0.079 at most against its limit of 0.379 (A5.32): the satellite's steps stay well inside the radius of its motion's series, and the share alone raises the flag. The satellite is at (9.387 ± 42, −8.091 ± 39) × 10⁶ m, moving at (3269, 4395) ± 2.8 × 10⁴ m/s. This is a false flag on a run whose ranges hold: the true circle lies inside both ranges at every one of the 300 steps, since by now they are tens of thousands of kilometres wide. The flag says the premise of the estimate has failed, the run having left the orbit; a range that still holds then holds by the width of its margin.

At t = 12 000 s, −15.57 GJ. t = 18 000. −13.31 GJ, and the satellite 15 806 km out.

Throughout, the estimated error on each position, from the runs at half and a quarter of the step, grows with the spiral until the ranges cannot decide the energy: the Readings say the energy is undecided and give the run's own nominal energy beside its start. The engine refuses to state what it cannot know.

### What it shows

Forward Euler's error in an orbit compounds: each step's excess energy carries into the next, and in three turns the energy has gone from −27.9 GJ to −13.3 GJ. Tier 3's ball gained energy in proportion to the time; in an orbit the gain feeds on itself. This is why the spec keeps Euler only as the known-bad baseline.

### Try

Set the step to 1 s before running (18 000 steps): the spiral slows, and after three turns the energy reads −26.90 GJ, a gain of 1.02 GJ in place of 14.6 GJ.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("60", SECOND))
scene.set_integrator("explicit euler")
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
scene.stop_at_time(decimal("18000", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation); MIT 18.03 Spring 2010 (Mattuck), Lecture 2 (Euler's method and its error); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
