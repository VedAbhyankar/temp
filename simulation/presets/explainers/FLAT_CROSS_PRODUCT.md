### The question

In a plane, the vector at right angles to two vectors points out of the plane. What does the flat cross product $r × v$ of a thrown ball measure, and how is its single number related to that vector?

### The calculator's answer

In a plane the cross product has one component, along the axis out of the plane:

$$ r × v = (0, 0, r_x v_y − r_y v_x) $$

That component is the signed area of the parallelogram $r$ and $v$ span, positive when $v$ lies counterclockwise of $r$. Its rate of change, with $v × v = 0$ and $a = (0, −g)$:

$$
d(r × v)/dt = v × v + r × a
            = r_x a_y − r_y a_x
            = −g r_x
$$

so for a ball on the right of the origin gravity drives the number down from the first moment.

::: figure plot
xlabel: x, m (and m/s for v)
ylabel: y, m (and m/s for v)
path: r | 4*t | 3*t | 0 | 1
path: v, drawn from the origin | -2*t | 6*t | 0 | 1
path: the parallelogram, area r × v = 30 | 4 - 2*t | 3 + 6*t | 0 | 1 | 4 3
path: the parallelogram | -2 + 4*t | 6 + 3*t | 0 | 1 | 4 3
path: the ball's flight | 4 - 2*t | 3 + 6*t - 4.91*t*t | 0 | 1.604 | 2 3
caption: The throw's r and v drawn from the origin and the parallelogram they span, of signed area 30 m²/s: v lies counterclockwise of r. The dotted curve is the flight, landing at (0.79, 0) m.
:::

### In the scene

A Ball thrown from $(4, 3) m$ at $(−2, 6) m/s$ with the Earth's surface pull. The sandbox reads $r × v$ as a number and draws it as a vector out of the plane. A watch stops the run at the ground. The step is 1 ms.

### Look

At $t = 0 s$, $r = (4, 3) m$ and $v = (−2, 6) m/s$:

$$
r × v = 4 × 6 − 3 × (−2) m²/s = 30 m²/s
d(r × v)/dt = 4 × (−9.82) m²/s² = −39.3 m²/s²
$$

drawn out of the page toward the viewer, and starting to fall.

At $t = 1.604 s$, the ball lands at $(0.79, 0) m$ moving at $(−2, −9.75) m/s$, and the run stops:

$$ r × v = 0.79 × (−9.75) − 0 × (−2) m²/s = −7.7 m²/s $$

into the page. It changed sign in flight, when $r$ and $v$ lined up and their parallelogram collapsed.

### What it shows

A flat cross product is a number, and the vector it stands for is that number along the axis at right angles to the plane. The sign says which way v turns relative to r: counterclockwise at the throw, clockwise at the landing. Under a left-handed frame the vector, and the sign, reverse (A1.27).

### Try

Throw the ball from (0, 3) m at (6, 0) m/s: r × v starts at −18 m²/s, into the page, and stays negative to the landing at 0.78 s.

### Where the model stops

No air (A0.14); r × v per unit mass becomes angular momentum in Tier 6.

### Sources

Maxwell, A Treatise on Electricity and Magnetism (1873), vol. 1, art. 23, on right-handed and left-handed systems of axes. Gibbs, Elements of Vector Analysis (1881–84), on the product of two vectors in a plane. MIT 8.01 Fall 1999 (Lewin), Lecture 3, on projectile motion in two dimensions. The launch is chosen for the scene; the landing time and velocity are the run's.
