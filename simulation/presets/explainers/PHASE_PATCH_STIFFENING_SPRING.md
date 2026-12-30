### The question

With a spring that stiffens, F = −k x − c x³, a kick moves each vertical line by an amount that depends on x nonlinearly, and the square's edges bend. Is the area still kept?

### The calculator's answer

Yes, for any F(x). A kick slides each line x = constant along itself by h F(x), the same amount for every point of the line, so each vertical slice of the patch keeps its length, and by Cavalieri's principle the area is kept; its Jacobian is [[1, 0], [h F′(x), 1]], determinant 1, whatever F′ is. The same for a drift. What changes is the measurement: the patch's edges curve, and the reading measures the polygon through 40 points an edge, whose chords cut off the curved edges' bulges; that shortfall falls as 1/N² in the points an edge.

### In the scene

A glider of 1 kg on a level air track, seen from above, tied to the origin by a spring of 100 N/m, 10⁴ N/m³ and zero rest length, its stiffness at the start 100 + 3 × 10⁴ × 0.01 = 400 N/m, starts 0.1 m out at rest; the Earth's pull is across the plane and the track's push balances it. The glider's own run is stepped by velocity Verlet every millisecond. Beside it, a square of starting states about the glider's start, x from 0.08 to 0.12 m and p from −0.2 to 0.2 kg m/s, area 0.016 J s, is carried by the leapfrog, velocity Verlet at a step h = 0.025 s, 25 steps to 0.625 s, a period's length. The step is forty times the run's own so that one step's shears can be seen: h ω = 0.25. Show › Phase-space patch turns the view on and off; its chooser carries the same square by another map.

### Look

At t = 0, the stage panel shows the two kicks bending the square's vertical edges into curves, the drift shifting each row; each stage's polygon has area 0.016 J s to 1 part in 10⁶.

At t = 0.3 s, twelve steps, the polygon's area reads 0.99988882 of the start's: the chords' shortfall, since with 160 points an edge it reads 0.99999305, sixteen times nearer 1, as 1/N² says.

At t = 0.625 s, after 25 steps, 0.99988217 of the start's at 40 points an edge, 0.99999264 at 160.

### What it shows

Area preservation is not a property of linear forces: every kick and every drift keeps area whatever the force law, because each slides lines along themselves. A drawing in phase space shows the leapfrog's shears bend the patch into a curved shape of the same area.

### Try

Choose *Forward Euler* in the view's chooser: the stiffened spring's patch swells and twists at once.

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
    cubic=decimal("10000", CUBIC_STIFFNESS),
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
