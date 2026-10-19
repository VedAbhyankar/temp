### The question

Does the answer a simulation gives depend on the size of its time step? Run the same 20 m drop at 0.1 s steps and at 0.05 s steps and compare.

### The calculator's answer

It does not step: the ball lands at 2.0182 s whatever step a simulation uses. Forward Euler's position after n steps under constant acceleration is x₀ + ½·a·t·(t − dt), lagging the closed form by ½·|a|·t·dt. Halving dt halves that lag, so the step changes the answer.

### In the scene

The same Ball as in the first preset, stepped every 0.1 s, its acceleration the Earth's pull at its surface, 9.820223 m/s² (one object, with the uniform field's model error carried): dt = 0.1 s is the length of one step. The Compare panel runs the scene again from its start at 0.1 s and at 0.05 s, side by side, and lists each run's landing.

### Look

At t = 1 s, at 0.1 s steps the ball is at 15.58 m ± 0.5 m, its range. The calculator says 15.09 m. The lag, ½ × 9.82 × 1 × 0.1 = 0.49 m, is a hundred times the 1 ms run's.

At t = 2 s, 1.34 m ± 0.99 m against the calculator's 0.36 m: the simulation's ball is still above the ground.

At t = 2.1 s, the landing is noticed: the ball is at most 1.7 m below the ground, and its velocity is −20.62 m/s. The landing is an event, and its window runs from 1.99 s to 2.21 s. The calculator's 2.0182 s lies inside it, so the event is validated, coarse as the run is: its window holds the calculator's moment for it. In the Compare panel, the 0.05 s run notices the landing at 2.05 s, with a window from 1.99 s to 2.11 s that also holds 2.0182 s.

### What it shows

Halving the step moved the noticed landing from 2.10 s to 2.05 s. Both runs land late, as forward Euler must for a body speeding up, and the error shrinks in proportion to the step: Euler is a first-order method. This is Tier 0's third acceptance scenario, demonstrated and logged. A better integrator belongs to a later tier. Whatever the step, each run's window holds the true landing, because the ranges carry the declared error, what Euler leaves out of each step.

### Try

In the Compare panel, add 0.025 s and 0.0125 s. The noticed landings close in on 2.0203 s from above, and each window narrows to about two steps. Then set the scene's own step to 0.5 s: the ball is noticed at 2.5 s, and the window is still validated.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, uniform_field_model_error

scene.set_step_size(decimal("0.1", SECOND))
fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.14, A0.20)
ball = scene.add_object(
    "Ball",
    x=decimal("20", METRE),
    v=0.0 * METRE_PER_SECOND,
    a=fall,
)
scene.carry_model_error(
    "the uniform field over the fall",
    uniform_field_model_error(decimal("20", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))
```

### Sources

MIT 18.03 Spring 2010 (Mattuck), Lec. 2 (Euler's numerical method and its error); MIT 8.01 Fall 1999 (Lewin), Lec. 2.
