### The question

A ball leaves the ground at v = (15, 20) m/s with a = (0, −9.820223) m/s². The path in the plane is a parabola, and the path says nothing of when the ball was where. What do the vectors v, a and Δr do along it, and what does each of their components do against time?

### The calculator's answer

Along x nothing accelerates the ball: x = 15t and v_x = 15 m/s. Up y it is Tier 0's thrown ball, under the Earth's pull g = 9.820223 m/s² (the record's value at the preset's place, ± 0.000004 m/s²): y = 20t − 4.910112t², v_y = 20 − 9.820223t. The ball tops out where v_y = 0, at t = 20/9.820223 = 2.03661 s, at height 20²/(2 × 9.820223) = 20.3661 m and 30.549 m along (15 × 2.03661 s). It is back at y = 0 at t = 4.07323 s, at 61.098 m.

A vector is the pair of its components: v = v_x x̂ + v_y ŷ, with x̂ and ŷ the unit vectors along the axes. At t = 1 s, v = 15 x̂ + 10.18 ŷ m/s, of length √(15² + 10.18²) = 18.13 m/s, at arctan(10.18/15) = 34.2° above level. The acceleration a = −9.820223 ŷ m/s² has no x component at any time, so the one arrow keeps its length and its direction while the velocity arrow turns.

The displacement from a start r₁ to a place r₂ is Δr = r₂ − r₁. It needs no origin: moving the origin adds the same vector to both places and cancels. From t = 1 s to t = 3 s, Δr = (45 − 15) x̂ + (15.809 − 15.090) ŷ = 30 x̂ + 0.719 ŷ m. The place r itself, the arrow from the origin, changes with the origin, and the displacement from the throw at t = 0 equals r only because the throw is the origin.

### In the scene

A flat scene of two axes, x along and y up. The Ball starts at (0, 0) m with v = (15, 20) m/s and a = (0, −9.820223) m/s², stepped every 1 ms. A watch asks when v_y reaches 0, and the scene stops when y returns to 0. The preset opens the views it teaches with: the velocity and the acceleration as arrows, the displacement from the start, the components of each arrow drawn along the axes, and x(t) above y(t) beside the path.

The vector bar over the scene has a button for each vector: r from the origin, Δr from a start (the box beside it sets the start time in seconds), v, a, and the forces where a body has a mass. Components draws each arrow resolved along x and y from its tail, with dotted lines to the arrow's tip and the selected body's components named. x-t, y-t puts the two graphs beside the path. Each arrow and each graph point is a figure the simulation read out.

### Look

At t = 1 s. The ball is at (15, 15.0948 ± 0.005) m, where ± 0.005 m is the range on y; the calculator says (15, 15.0899) m. v = (15, 10.1798) m/s. On the graphs, x(t) is a straight line and y(t) a curve still rising. The velocity arrow's components are 15 m/s along and 10.18 m/s up. The acceleration arrow points straight down.

At t = 2.04 s. v = (15, −0.0333) m/s: the velocity arrow lies along x, its up component gone, and the ball is at (30.6, 20.3761 ± 0.011) m against the calculator's (30.6, 20.3661) m. The slope of y(t) is zero here, the top of the curve. The slope of x(t) is still 15 m/s.

At t = 3 s. The ball is at (45, 15.8237 ± 0.015) m, against the calculator's (45, 15.809) m; v = (15, −9.46067) m/s, 17.7 m/s at 32.2° below level. Set the start to 1 s and show Δr: the arrow runs from the ball's place at 1 s to its place now, (30, 0.729 ± 0.020) m, against the calculator's (30, 0.719) m. Show r as well: the two arrows differ, the one from the origin to (45, 15.8) m and the other between two places on the path.

At the end, the run stops at t = 4.075 s, with the ball at 61.125 m along (the calculator's landing is 61.098 m). The event "v_y = 0" is validated with its window 2.0365 ± 0.00051 s, which holds the calculator's 2.03661 s, and the event "y = 0" is validated with its window 4.0745 ± 0.0016 s, which holds the calculator's 4.07323 s. The ball is at 61.125 m along and leaves the scene moving at (15, −20.0174) m/s.

### What it shows

The path gives the shape and hides the clock. The two graphs put the clock on an axis: x(t) says the ball covers equal distances in equal times along, and y(t) says it rises and falls symmetrically about 2.04 s. Read together at one moment they give the one point of the path. The components are two one-axis motions of Tier 0, and the vector is what binds them at each moment.

Three vectors, three behaviours. The velocity turns and changes length. The acceleration stays one arrow. The displacement from a start grows from nothing along the path, and the place from the origin keeps its tail fixed. The sum v_x² + v_y² is the square of the length of the velocity vector, the speed, which is smallest at the top, 15 m/s, where v_y vanishes.

### Try

Switch Components off and on: the arrows lose and regain their resolved parts, and the numbers on the graphs stay the same. Set the start of Δr to 2.04 s and watch the arrow shrink to nothing at that moment and grow again. Edit the throw to v = (30, 20) m/s: the y graph is unchanged, the x graph twice as steep, and the ball lands twice as far along, 122.197 m, at the same 4.07323 s.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("20.37", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("61.11", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("15", METRE_PER_SECOND), decimal("20", METRE_PER_SECOND)),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

The views are the sandbox's settings (Show menu or the vector bar), asked for by the preset: `readings.displacement(scene, ball.id, since)` reads Δr and `readings.track(scene, ball.id)` reads the graphs' points.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (vectors; projectile motion as two independent motions); Galileo, Two New Sciences, Fourth Day (the parabola as the sum of a uniform motion and a falling one).
