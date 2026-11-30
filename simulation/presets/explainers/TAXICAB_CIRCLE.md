### The question

A circle is the set of places at one distance from its centre. In a universe whose distance is the taxicab one (A1.3) and whose speed is read by the taxicab norm (A1.26), what is the circle, and what is the acceleration of a body that goes round it? The circular-motion law a = v^2 / r needs a radius and a speed read in one norm; what happens when the two are read in another?

### The calculator's answer

The taxicab circle of radius R = 10 m about the origin is the diamond with corners (10, 0), (0, 10), (-10, 0) and (0, -10) m. Each side has taxicab length 20 m, so the circumference is 80 m and the ratio of circumference to diameter is 80 / 20 = 4, where a Euclidean circle gives pi = 3.14159. A body that goes round it in T = 8 s at constant speed moves along each side in 2 s, with velocity (-5, 5), (-5, -5), (5, -5) and (5, 5) m/s on the four sides. Its taxicab speed is |-5| + |-5| = 10 m/s on every side. Between the corners its acceleration is zero; at each corner the velocity turns through 90 degrees in a step, so the acceleration is a kick, and v^2 / r has no value on the sides (its normal part is zero) and none at the corners. Each kick is (0, -10) m/s, or its like, every 2 s.

In a Euclidean world the same period and radius for a true circle give v = 2 pi R / T = 7.854 m/s and a = v^2 / R = 6.169 m/s^2 `[hand]`.

### In the scene

A plane of two axes, stepped every millisecond. Before the run A1.3 (the distance) and A1.26 (the norm of a speed) are bent to the taxicab norm. A path of kind `polygon` (Newton's polygon, the same construction as the polygon of kicks of Principia Book I, Proposition 1) takes four kicks about the origin in one period of 8 s, with its vertices at the taxicab distance 10 m from the origin. The run stops at 8 s, one turn.

### Look

At t = 1 s the body is mid-side at (5, 5) m, with velocity (-5, 5) m/s and acceleration zero: the normal part v^2 / rho reads 0 m/s^2, and the curvature is zero on the side.

At t = 2 s the body is at the first corner, (0, 10) m. Just before, at 1.999 s, its velocity is (-5, 5) m/s; just after, at 2 s, it is (-5, -5) m/s. The velocity jumps by (0, -10) m/s in one step: the acceleration arrow is absent between the corners and a spike at them.

At t = 3 s the body is at (-5, 5) m, going (-5, -5) m/s along the next side. At t = 4 s and t = 6 s it is at the corners (-10, 0) m and (0, -10) m, each kicked as at t = 2 s, and at t = 8 s it is back at (10, 0) m. The path readout reads the speed by the scene's norm (A1.26): on each side the speed reads 10 m/s, the sum |v_x| + |v_y| = 5 + 5 m/s, where Euclid's length would give 7.07107 m/s. Before the fix the readout took Euclid's length in every scene, so it showed 7.07107 m/s here.

### What it shows

A circle is not a round thing in every universe: it is the set of places at one distance from a centre, and the distance decides its shape. With the taxicab metric the circle is a diamond, its circumference is four times its diameter, and a body round it has no acceleration along its sides, only kicks at the corners. The law a = v^2 / r holds for a circle because the normal part of the acceleration is the curvature times the squared speed; a diamond has curvature zero on its sides and a delta at its corners, so there is no radius to put in the law. The polygon of kicks is the statement that the circle is the limit of such a polygon as the kicks grow more numerous (Newton's construction in Principia Book I, Proposition 1).

### Try

Unbend A1.3 (the metric back to Euclid's): the same path is then the inscribed square of NEWTONS_POLYGON, with a Euclid speed of 7.07107 m/s on each side and a corner kick of 10 m/s. Bend A1.3 to the taxicab metric and A1.26 back to Euclid's norm: the sides still read a Euclid speed of 7.07 m/s, but the distance between the corners is the taxicab one. Set the period to 16 s: each side takes 4 s, and the taxicab speed is 20 m / 4 s = 5 m/s `[hand]`, while the Euclid speed of each side is 3.536 m/s.

### Build it yourself

```python
from physics.kinematics.polygon import polygon_path

scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.bend("A1.3", "manhattan")  # A1.3 bent: distances are the taxicab ones
scene.bend("A1.26", "manhattan")  # A1.26 bent: a speed is |v_x| + |v_y|
centre = Vector.zero(2, METRE)
stone = polygon_path(centre, decimal("10", METRE), decimal("8", SECOND), 4)
scene.add_path("Stone", stone, pole=centre)
scene.stop_at_time(decimal("8", SECOND))
```

### Sources

The construction is Newton's polygon, Principia (1687), Book I, Proposition 1, the polygon of kicks that the project's `polygon_path` takes as its path (Tier 1, `physics/kinematics/polygon.py`). The two bends are A1.3 and A1.26, registered in `docs/notes/tier_notes/tier1.md`. The taxicab circumference and speed are worked by hand from the norm (`[hand]`); the Euclid comparison is `[hand]` from v = 2 pi R / T.
