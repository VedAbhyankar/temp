### The question

A circle is the set of places at one distance from a centre. In a universe whose distance and speed are read by the taxicab norm (A1.3, A1.26 bent), what is the circle, and what is the acceleration of a body that goes round it?

### The calculator's answer

The taxicab circle of radius 10 m about the origin is

$$ |x| + |y| = 10 m $$

the diamond with corners $(±10, 0)$ and $(0, ±10) m$. Each side, from $(10, 0)$ to $(0, 10)$, has taxicab length

$$ |0 − 10| + |10 − 0| = 20 m $$

so the circumference is 80 m and its ratio to the diameter is $80/20 = 4$, where Euclid's circle gives $π$. A body going round in 8 s runs each side in 2 s:

$$
v = (−5, 5), (−5, −5), (5, −5), (5, 5) m/s
|v_x| + |v_y| = 10 m/s
$$

Along a side its acceleration is zero; at each corner the velocity turns 90° at once, a kick of taxicab size

$$ |(−5, −5) − (−5, 5)|₁ = 0 + 10 = 10 m/s $$

::: figure plot
xlabel: x, m
ylabel: y, m
path: the taxicab circle of radius 10 m | 10*math.cos(t)/(math.fabs(math.cos(t)) + math.fabs(math.sin(t))) | 10*math.sin(t)/(math.fabs(math.cos(t)) + math.fabs(math.sin(t))) | 0 | 6.2832
path: Euclid's circle of radius 10 m | 10*math.cos(t) | 10*math.sin(t) | 0 | 6.2832 | 4 3
point: the body at 1, 2 and 3 s | 5 | 5
point: the body at 1, 2 and 3 s | 0 | 10
point: the body at 1, 2 and 3 s | -5 | 5
caption: The taxicab circle, a diamond, inside Euclid's circle of the same radius, touching it at the four corners. The body runs the sides straight and turns at the corners.
:::

### In the scene

A plane with A1.3 and A1.26 bent to the taxicab norm. A path of kind `polygon` takes four kicks about the origin in one period of 8 s, its corners 10 m from the origin by the taxicab distance. The run stops at 8 s. The step is 1 ms.

### Look

At $t = 1 s$, the body is mid-side at $(5, 5) m$, moving at $(−5, 5) m/s$ with no acceleration; its speed reads 10 m/s, $|v_x| + |v_y|$, where Euclid's length would give $√(5² + 5²) m/s = 7.07 m/s$.

At $t = 2 s$, the body reaches the corner $(0, 10) m$, and its velocity jumps from $(−5, 5)$ to $(−5, −5) m/s$ in one step: the acceleration is absent along the sides and a spike at the corners.

At $t = 3 s$, it is mid-side at $(−5, 5) m$ on the next side; it passes the corners $(−10, 0)$ and $(0, −10) m$ at 4 s and 6 s, and is back at $(10, 0) m$ at 8 s.

### What it shows

The shape of a circle comes from the distance: with the taxicab metric it is a diamond with π = 4. A body round it has curvature zero along the sides and kicks at the corners, so a = v²/r has no radius to use. Newton's polygon of kicks (NEWTONS_POLYGON) is the same construction in Euclid's metric, closing on the circle as the kicks multiply.

### Try

Set A1.3 and A1.26 back to Euclid's: the same path is NEWTONS_POLYGON's inscribed square, at 7.07 m/s a side. Set the period to 16 s: the taxicab speed falls to 5 m/s.

### Where the model stops

An alternate universe (A1.3, A1.26 bent): the dot and cross products stay Euclid's, so the scene's angles and energies keep their usual meaning.

### Sources

The construction is Newton's polygon, Principia (1687), Book I, Proposition 1, the polygon of kicks that the project's `polygon_path` takes as its path (Tier 1, `physics/kinematics/polygon.py`). The two bends are A1.3 and A1.26, registered in `docs/notes/tier_notes/tier1.md`. The taxicab circumference and speed are worked by hand from the norm (`[hand]`); the Euclid comparison is `[hand]` from v = 2 pi R / T.
