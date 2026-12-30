### The question

Symplectic Euler makes forward Euler's two moves one after the other: a kick, p ← p + h F(x), then a drift, x ← x + h p/m with the new p. Does the order keep the area of a square of starting states?

### The calculator's answer

The kick is the matrix [[1, 0], [−h k, 1]], a vertical shear: each line x = constant slides along itself by −h k x. The drift is [[1, h/m], [0, 1]], a horizontal shear. Each has determinant 1 · 1 − 0 = 1, and the determinant of a product is the product of the determinants, so the step keeps area exactly: the product is [[1 − h² ω², h/m], [−h k, 1]], determinant (1 − h² ω²) + h² ω² = 1. The energy changes within a band: the step keeps the quadratic form p²/2m + ½ k x² − h k x p/2m exactly (the modified energy), so the orbit is a tilted ellipse that the run follows for good, and the energy stays between 0.5/(1 + h ω/2) = 0.4444 J and 0.5/(1 − h ω/2) = 0.5714 J.

### In the scene

A glider of 1 kg on a level air track, seen from above, tied to the origin by a spring of 100 N/m and zero rest length, starts 0.1 m out at rest; the Earth's pull is across the plane and the track's push balances it. The glider's own run is stepped by velocity Verlet every millisecond. Beside it, a square of starting states about the glider's start, x from 0.08 to 0.12 m and p from −0.2 to 0.2 kg m/s, area 0.016 J s, is carried by symplectic Euler at a step h = 0.025 s, 25 steps to 0.625 s, a period's length. The step is forty times the run's own so that one step's shears can be seen: h ω = 0.25. Show › Phase-space patch turns the view on and off; its chooser carries the same square by another map.

### Look

At t = 0, the stage panel shows the square (grey), then the kick, a parallelogram with vertical sides (blue), then the drift, with horizontal sides (orange): each of area 0.016 J s.

At t = 0.125 s, the patch's area is 1 of the start's; its centre's energy is 0.4770 J, below the glider's 0.5 J.

At t = 0.3 s, the area is 1 of the start's; the centre's energy is 0.5169 J.

At t = 0.625 s, the area is the start's to 1 part in 10¹⁵, the rounding; the centre's energy is 0.5021 J, back near its start.

### What it shows

Two shears in turn keep area where the same two moves added do not. The energy swings within a period, between 0.4444 J and 0.5714 J, and returns, as the satellite's did under the same integrator: an area-keeping map follows a nearby closed curve, p²/2m + ½ k x² − h k x p/2m = 0.5 J, and cannot spiral.

### Try

Choose *Forward Euler* in the view's chooser: the same two moves added, and the area grows by 1.0625 a step. Choose *Leapfrog*: the kick split in two halves round the drift, and the energy's band narrows from 0.4444 to 0.5714 J to 0.4922 to 0.5 J.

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
    method="symplectic euler",
    step=decimal("0.025", SECOND),
    steps=25,
)
scene.stop_at_time(decimal("0.625", SECOND))
```

### Sources

Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (symplectic Euler and Störmer–Verlet as compositions), §VI.2 (area preservation), §IX.8 (the modified energy over long times); V. I. Arnold, *Mathematical Methods of Classical Mechanics* (2nd ed., Springer, 1989), §16 (Liouville's theorem); MIT 8.01 Fall 1999 (Lewin), Lecture 10 (simple harmonic motion).
