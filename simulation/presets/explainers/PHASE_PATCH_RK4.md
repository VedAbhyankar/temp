### The question

Classical Runge-Kutta of order 4 is far more accurate in one step than the leapfrog. Does it keep the area of a square of starting states?

### The calculator's answer

For F = −k x, RK4's step is the polynomial R(hA) = I + hA + (hA)²/2 + (hA)³/6 + (hA)⁴/24 of the matrix A = [[0, 1/m], [−k, 0]], and (hA)² = −θ² I. So R = α I + β hA with α = 1 − θ²/2 + θ⁴/24 and β = 1 − θ²/6, and det R = α² + β² θ² = 1 − θ⁶/72 + θ⁸/576. At θ = 0.25 that is 0.99999663565 a step; after 25 steps 0.99991589. The energy is multiplied by the same factor each step, so it decays slowly, step after step, with no bound on the loss.

### In the scene

A glider of 1 kg on a level air track, seen from above, tied to the origin by a spring of 100 N/m and zero rest length, starts 0.1 m out at rest; the Earth's pull is across the plane and the track's push balances it. The glider's own run is stepped by velocity Verlet every millisecond. Beside it, a square of starting states about the glider's start, x from 0.08 to 0.12 m and p from −0.2 to 0.2 kg m/s, area 0.016 J s, is carried by classical Runge-Kutta, RK4 at a step h = 0.025 s, 25 steps to 0.625 s, a period's length. The step is forty times the run's own so that one step's shears can be seen: h ω = 0.25. Show › Phase-space patch turns the view on and off; its chooser carries the same square by another map.

### Look

At t = 0, the stage panel draws the square and RK4's step, one shape: its area is 0.0159999462 J s, 3.36 parts in 10⁶ below the square's.

At t = 0.3 s, twelve steps, the area reads 0.999959629 of the start's, beside the derived 0.999959629.

At t = 0.625 s, after 25 steps, 0.999915895 of the start's, beside 0.999915895; the centre's energy is 0.499958 J.

### What it shows

Accuracy in a step and keeping area are different properties. RK4 is no product of shears, and its determinant falls short of 1 by θ⁶/72: invisible in the drawing, measured in the area, and over a hundred thousand steps a loss of 29% of the energy, where the leapfrog's error stays within 1.6%.

### Try

Choose *Leapfrog* in the view's chooser: the area is the start's to the rounding. Edit the build to h = 0.05 s, θ = 0.5: RK4's factor falls to 0.99978 a step.

### Build it yourself

```python
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.core.units_oscillation import CUBIC_STIFFNESS, STIFFNESS

scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_integrator("velocity verlet")
glider = scene.add_body(
    "Glider",
    x=Vector2(decimal("0.1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.add_spring(
    "Spring",
    glider.id,
    decimal("100", STIFFNESS),
    anchor=Vector2(0.0 * METRE, 0.0 * METRE),
    rest_length=0.0 * METRE,
    cubic=None,
)
scene.show_phase_patch(
    glider.id,
    decimal("0.02", METRE),
    decimal("0.2", KILOGRAM * METRE_PER_SECOND),
    method="rk4",
    step=decimal("0.025", SECOND),
    steps=25,
)
scene.stop_at_time(decimal("0.625", SECOND))
```

### Sources

Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (symplectic Euler and Störmer–Verlet as compositions), §VI.2 (area preservation), §IX.8 (the modified energy over long times); V. I. Arnold, *Mathematical Methods of Classical Mechanics* (2nd ed., Springer, 1989), §16 (Liouville's theorem); MIT 8.01 Fall 1999 (Lewin), Lecture 10 (simple harmonic motion).
