### The question

Velocity Verlet, the leapfrog, is K(½) D(1) K(½): half a kick, a whole drift, half a kick. What does each stage do to a square of starting states, and what does the whole step keep?

### The calculator's answer

Each stage is a shear of determinant 1, and so is their product: M = [[1 − θ²/2, h/m], [−h k (1 − θ²/4), 1 − θ²/2]], θ = h ω = 0.25, with det M = (1 − θ²/2)² + θ² (1 − θ²/4) = 1. The step keeps exactly the modified energy H̃ = p²/2m + ½ k x² (1 − θ²/4), so the true energy H = H̃ + (θ²/8) k x² stays between H̃ and H̃/(1 − θ²/4): for this start between 0.4922 J and 0.5 J, within 1.6%, at every step for ever.

### In the scene

A glider of 1 kg on a level air track, seen from above, tied to the origin by a spring of 100 N/m and zero rest length, starts 0.1 m out at rest; the Earth's pull is across the plane and the track's push balances it. The glider's own run is stepped by velocity Verlet every millisecond. Beside it, a square of starting states about the glider's start, x from 0.08 to 0.12 m and p from −0.2 to 0.2 kg m/s, area 0.016 J s, is carried by the leapfrog, velocity Verlet at a step h = 0.025 s, 25 steps to 0.625 s, a period's length. The step is forty times the run's own so that one step's shears can be seen: h ω = 0.25. Show › Phase-space patch turns the view on and off; its chooser carries the same square by another map.

### Look

At t = 0, the stage panel draws the square (grey), the half kick (blue, vertical sides), the drift (orange, horizontal sides) and the second half kick (green, vertical sides again), an arrow carrying the lower left corner through each stage: four shapes, each of area 0.016 J s.

At t = 0.125 s, the patch's area is the start's; its centre's energy is 0.4929 J.

At t = 0.3 s, the centre's energy is 0.4999 J, and the patch has turned half way round the ellipse, sheared but no larger.

At t = 0.625 s, after 25 steps, the area is the start's to 1.3 parts in 10¹⁵, the rounding, and the centre's energy is 0.499998 J.

### What it shows

A Jacobian determinant of 1 is a statement about areas: the step moves every region of phase space to one of the same area. Three shears, each sliding lines along themselves, make such a step. Keeping area forbids the spiral of forward Euler: the run stays on the closed curve H̃ = constant, and the energy's error stays bounded by θ²/4 of it however long the run.

### Try

Choose *RK4* in the view's chooser: fourth order, more accurate in a step, and yet the area shrinks a little every step. Choose *Symplectic Euler*: area kept as well, with the energy between 0.4444 J and 0.5714 J, a band 0.127 J wide, sixteen times the leapfrog's 0.0078 J.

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
    method="velocity verlet",
    step=decimal("0.025", SECOND),
    steps=25,
)
scene.stop_at_time(decimal("0.625", SECOND))
```

### Sources

Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (symplectic Euler and Störmer–Verlet as compositions), §VI.2 (area preservation), §IX.8 (the modified energy over long times); V. I. Arnold, *Mathematical Methods of Classical Mechanics* (2nd ed., Springer, 1989), §16 (Liouville's theorem); MIT 8.01 Fall 1999 (Lewin), Lecture 10 (simple harmonic motion).
