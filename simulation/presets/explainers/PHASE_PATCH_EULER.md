### The question

Forward Euler steps a spring's glider by x ← x + h p/m and p ← p + h F(x), both from the step's start. Draw a whole square of starting states and carry every one of them a step: what happens to the square's area?

### The calculator's answer

With F = −k x the step is the matrix [[1, h/m], [−h k, 1]], whose determinant is 1 + h² k/m = 1 + h² ω². A linear map multiplies every area by its determinant, so each step multiplies the square's area by 1 + (0.25)² = 1.0625, and n steps by 1.0625ⁿ: 1.354 after 5 steps, 2.070 after 12, 4.552 after 25. The same factor multiplies the energy: (x', p') gives p'² + m k x'² = (1 + h² ω²)(p² + m k x²), every cross term cancelling, so the orbit spirals outward as the area swells.

### In the scene

A glider of 1 kg on a level air track, seen from above, tied to the origin by a spring of 100 N/m and zero rest length, starts 0.1 m out at rest; the Earth's pull is across the plane and the track's push balances it. The glider's own run is stepped by velocity Verlet every millisecond. Beside it, a square of starting states about the glider's start, x from 0.08 to 0.12 m and p from −0.2 to 0.2 kg m/s, area 0.016 J s, is carried by forward Euler at a step h = 0.025 s, 25 steps to 0.625 s, a period's length. The step is forty times the run's own so that one step's shears can be seen: h ω = 0.25. Show › Phase-space patch turns the view on and off; its chooser carries the same square by another map.

### Look

At t = 0, the stage panel draws the step's drift alone (dashed, orange) and its kick alone (dashed, blue), each of area 0.016 J s: each is a shear. Euler adds the two moves made from the same start, and its parallelogram, red, has area 0.017 J s, 1.0625 times the square's.

At t = 0.125 s, five steps, the patch's area reads 1.35408115387 of the start's, beside 1.0625⁵ = 1.35408115387.

At t = 0.3 s, twelve steps, 2.06988999178 of the start's, and the patch's centre has left the ellipse of the true motion: its energy is 1.0349 J where the glider's is 0.5 J.

At t = 0.625 s, twenty-five steps, 4.5522223642 of the start's, beside 1.0625²⁵ = 4.5522223642; the centre's energy is 2.2761 J, 4.5522 times its start.

### What it shows

A map whose Jacobian determinant exceeds 1 swells every region of phase space by that factor at every step, and an oscillator's energy, the area its orbit encloses divided by 2π/ω, swells with it. Forward Euler is no composition of shears: it adds the two shears' moves, where symplectic Euler makes one after the other, and the term h² k/m that the order leaves out is the area gained.

### Try

Choose *Symplectic Euler: kick, drift* in the view's chooser: the same two moves made one after the other, and the area stays 0.016 J s at every step. Halve h by editing the build: the factor falls to 1 + 0.0156, and over the same time (50 steps) to 1.0156⁵⁰ = 2.17.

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
    method="explicit euler",
    step=decimal("0.025", SECOND),
    steps=25,
)
scene.stop_at_time(decimal("0.625", SECOND))
```

### Sources

Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (symplectic Euler and Störmer–Verlet as compositions), §VI.2 (area preservation), §IX.8 (the modified energy over long times); V. I. Arnold, *Mathematical Methods of Classical Mechanics* (2nd ed., Springer, 1989), §16 (Liouville's theorem); MIT 8.01 Fall 1999 (Lewin), Lecture 10 (simple harmonic motion).
